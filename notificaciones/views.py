import requests
from django.conf import settings
from django.utils import timezone
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import DispositivoPush, ConfiguracionNotificacion, Notificacion, NotificacionUsuario
from .serializers import (
    DispositivoPushSerializer, ConfiguracionNotificacionSerializer,
    NotificacionSerializer, NotificacionUsuarioSerializer
)


class FCMService:
    """Servicio para enviar notificaciones push via Firebase Cloud Messaging"""
    
    FCM_URL = 'https://fcm.googleapis.com/fcm/send'
    
    @classmethod
    def _get_headers(cls):
        return {
            'Authorization': f'key={settings.FCM_SERVER_KEY}',
            'Content-Type': 'application/json'
        }
    
    @classmethod
    def enviar_a_dispositivo(cls, token, titulo, mensaje, data=None):
        """Enviar notificación a un dispositivo"""
        if not settings.FCM_SERVER_KEY:
            return {'error': 'FCM_SERVER_KEY no configurada'}
        
        payload = {
            'to': token,
            'notification': {
                'title': titulo,
                'body': mensaje,
                'sound': 'default',
                'badge': 1
            },
            'data': data or {}
        }
        
        try:
            response = requests.post(
                cls.FCM_URL,
                headers=cls._get_headers(),
                json=payload,
                timeout=10
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    @classmethod
    def enviar_a_multiples(cls, tokens, titulo, mensaje, data=None):
        """Enviar notificación a múltiples dispositivos"""
        if not settings.FCM_SERVER_KEY:
            return {'error': 'FCM_SERVER_KEY no configurada'}
        
        payload = {
            'registration_ids': tokens[:1000],  # FCM limit
            'notification': {
                'title': titulo,
                'body': mensaje,
                'sound': 'default',
                'badge': 1
            },
            'data': data or {}
        }
        
        try:
            response = requests.post(
                cls.FCM_URL,
                headers=cls._get_headers(),
                json=payload,
                timeout=30
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}


class RegistrarDispositivoView(APIView):
    """Registrar dispositivo para notificaciones push"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token = request.data.get('token')
        plataforma = request.data.get('plataforma', 'web')
        nombre = request.data.get('nombre_dispositivo', '')
        
        if not token:
            return Response(
                {'detail': 'Token es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear o actualizar dispositivo
        dispositivo, created = DispositivoPush.objects.update_or_create(
            token=token,
            defaults={
                'usuario': request.user,
                'plataforma': plataforma,
                'nombre_dispositivo': nombre[:200],
                'activo': True
            }
        )
        
        # Crear configuración de notificaciones si no existe
        ConfiguracionNotificacion.objects.get_or_create(usuario=request.user)
        
        return Response({
            'dispositivo': DispositivoPushSerializer(dispositivo).data,
            'mensaje': 'Dispositivo registrado' if created else 'Dispositivo actualizado'
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class EliminarDispositivoView(APIView):
    """Eliminar dispositivo de notificaciones"""
    permission_classes = [IsAuthenticated]

    def delete(self, request, token):
        try:
            dispositivo = DispositivoPush.objects.get(token=token, usuario=request.user)
            dispositivo.delete()
            return Response({'mensaje': 'Dispositivo eliminado'})
        except DispositivoPush.DoesNotExist:
            return Response(
                {'detail': 'Dispositivo no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


class ConfiguracionNotificacionView(APIView):
    """Obtener y actualizar configuración de notificaciones"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        config, _ = ConfiguracionNotificacion.objects.get_or_create(usuario=request.user)
        return Response(ConfiguracionNotificacionSerializer(config).data)

    def put(self, request):
        config, _ = ConfiguracionNotificacion.objects.get_or_create(usuario=request.user)
        serializer = ConfiguracionNotificacionSerializer(config, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MisNotificacionesView(generics.ListAPIView):
    """Lista de notificaciones del usuario"""
    permission_classes = [IsAuthenticated]
    serializer_class = NotificacionUsuarioSerializer

    def get_queryset(self):
        return NotificacionUsuario.objects.filter(
            usuario=self.request.user
        ).select_related('notificacion').order_by('-created_at')


class NotificacionesNoLeidasView(APIView):
    """Obtener cantidad de notificaciones no leídas"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        count = NotificacionUsuario.objects.filter(
            usuario=request.user,
            leida=False
        ).count()
        return Response({'no_leidas': count})


class MarcarLeidaView(APIView):
    """Marcar notificación como leída"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        notificacion_id = request.data.get('notificacion_id')
        
        try:
            notif_usuario = NotificacionUsuario.objects.get(
                id=notificacion_id,
                usuario=request.user
            )
            notif_usuario.leida = True
            notif_usuario.fecha_leida = timezone.now()
            notif_usuario.save()
            return Response({'mensaje': 'Marcada como leída'})
        except NotificacionUsuario.DoesNotExist:
            return Response(
                {'detail': 'Notificación no encontrada'},
                status=status.HTTP_404_NOT_FOUND
            )


class MarcarTodasLeidasView(APIView):
    """Marcar todas las notificaciones como leídas"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        NotificacionUsuario.objects.filter(
            usuario=request.user,
            leida=False
        ).update(leida=True, fecha_leida=timezone.now())
        return Response({'mensaje': 'Todas marcadas como leídas'})


class EnviarNotificacionMasivaView(APIView):
    """Enviar notificación masiva (solo admin)"""
    permission_classes = [IsAdminUser]

    def post(self, request):
        titulo = request.data.get('titulo')
        mensaje = request.data.get('mensaje')
        tipo = request.data.get('tipo', 'sistema')
        imagen = request.data.get('imagen', '')
        url_accion = request.data.get('url_accion', '')
        
        if not titulo or not mensaje:
            return Response(
                {'detail': 'Título y mensaje son requeridos'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear notificación
        notificacion = Notificacion.objects.create(
            titulo=titulo,
            mensaje=mensaje,
            tipo=tipo,
            imagen=imagen,
            url_accion=url_accion
        )
        
        # Obtener dispositivos según tipo de notificación
        from usuarios.models import Usuario
        
        if tipo == 'devocional':
            usuarios = Usuario.objects.filter(
                config_notificaciones__devocional_diario=True
            )
        elif tipo == 'en_vivo':
            usuarios = Usuario.objects.filter(
                config_notificaciones__en_vivos=True
            )
        elif tipo == 'promocion':
            usuarios = Usuario.objects.filter(
                config_notificaciones__promociones=True
            )
        else:
            usuarios = Usuario.objects.filter(is_active=True)
        
        # Crear relación con usuarios
        for usuario in usuarios:
            NotificacionUsuario.objects.create(
                notificacion=notificacion,
                usuario=usuario
            )
        
        # Obtener tokens de dispositivos activos
        dispositivos = DispositivoPush.objects.filter(
            usuario__in=usuarios,
            activo=True
        )
        tokens = list(dispositivos.values_list('token', flat=True))
        
        # Enviar via FCM
        resultado_fcm = {}
        if tokens:
            resultado_fcm = FCMService.enviar_a_multiples(
                tokens=tokens,
                titulo=titulo,
                mensaje=mensaje,
                data={
                    'tipo': tipo,
                    'url': url_accion,
                    'notificacion_id': str(notificacion.id)
                }
            )
        
        notificacion.enviada = True
        notificacion.fecha_envio = timezone.now()
        notificacion.save()
        
        return Response({
            'notificacion': NotificacionSerializer(notificacion).data,
            'destinatarios': usuarios.count(),
            'dispositivos': len(tokens),
            'fcm_response': resultado_fcm
        })
