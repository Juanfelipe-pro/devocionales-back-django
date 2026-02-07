from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from .models import Usuario, Rol
from .serializers import (
    UsuarioSerializer, RegistroSerializer, LoginSerializer,
    CambiarPasswordSerializer, PerfilSerializer, RolSerializer,
    SolicitarRecuperacionSerializer, RestablecerPasswordSerializer
)


class RegistroView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegistroSerializer(data=request.data)
        if serializer.is_valid():
            usuario = serializer.save()
            refresh = RefreshToken.for_user(usuario)
            return Response({
                'mensaje': 'Usuario registrado exitosamente',
                'usuario': UsuarioSerializer(usuario).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'usuario': UsuarioSerializer(user).data
            })
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'mensaje': 'Sesión cerrada exitosamente'})
        except Exception:
            return Response({'mensaje': 'Sesión cerrada'})


class PerfilView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = PerfilSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
        serializer = PerfilSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CambiarPasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CambiarPasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(serializer.validated_data['password_actual']):
                return Response(
                    {'password_actual': 'Contraseña actual incorrecta'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            user.set_password(serializer.validated_data['password_nuevo'])
            user.save()
            return Response({'mensaje': 'Contraseña actualizada exitosamente'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ListaUsuariosView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = Usuario.objects.all().order_by('-created_at')
    serializer_class = UsuarioSerializer


class DetalleUsuarioView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser]
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer


class AsignarRolView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            usuario = Usuario.objects.get(pk=pk)
            rol_id = request.data.get('rol_id')
            if rol_id:
                rol = Rol.objects.get(pk=rol_id)
                usuario.rol = rol
            else:
                usuario.rol = None
            usuario.save()
            return Response({'mensaje': 'Rol asignado exitosamente'})
        except Usuario.DoesNotExist:
            return Response({'error': 'Usuario no encontrado'}, status=status.HTTP_404_NOT_FOUND)
        except Rol.DoesNotExist:
            return Response({'error': 'Rol no encontrado'}, status=status.HTTP_404_NOT_FOUND)


class RolListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Rol.objects.all()
    serializer_class = RolSerializer



# Imports moved to top of file
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from .utils import BrevoService

class SolicitarRecuperacionView(APIView):
    """Solicitar enlace de recuperación de contraseña"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SolicitarRecuperacionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        try:
            usuario = Usuario.objects.get(email=email)
        except Usuario.DoesNotExist:
            # Por seguridad, no indicamos si el correo existe o no
            return Response({'mensaje': 'Si el correo existe, se han enviado las instrucciones.'})

        # Generar token
        token = default_token_generator.make_token(usuario)
        uid = urlsafe_base64_encode(force_bytes(usuario.pk))
        
        # Combinamos uid y token para el frontend: uid-token
        token_completo = f"{uid}-{token}"

        # Enviar correo
        enviado = BrevoService.enviar_recuperacion_password(
            email=usuario.email,
            token=token_completo,
            nombre=usuario.nombre
        )

        if enviado:
            return Response({'mensaje': 'Si el correo existe, se han enviado las instrucciones.'})
        else:
            return Response(
                {'error': 'Error enviando el correo. Intente más tarde.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RestablecerPasswordView(APIView):
    """Restablecer contraseña usando el token"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RestablecerPasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        token_completo = serializer.validated_data['token']
        password = serializer.validated_data['password']

        try:
            uid_b64, token = token_completo.split('-')
            uid = urlsafe_base64_decode(uid_b64).decode()
            usuario = Usuario.objects.get(pk=uid)
        except (ValueError, TypeError, OverflowError, Usuario.DoesNotExist):
            return Response(
                {'detail': 'Token inválido o expirado'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not default_token_generator.check_token(usuario, token):
            return Response(
                {'detail': 'Token inválido o expirado'},
                status=status.HTTP_400_BAD_REQUEST
            )

        usuario.set_password(password)
        usuario.save()

        return Response({'mensaje': 'Contraseña restablecida exitosamente'})

