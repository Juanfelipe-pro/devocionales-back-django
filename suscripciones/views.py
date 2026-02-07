import hashlib
import hmac
import json
import requests
from datetime import timedelta
from django.conf import settings
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Plan, Suscripcion, Pago, WebhookLog
from .serializers import PlanSerializer, SuscripcionSerializer, PagoSerializer, CrearSuscripcionSerializer


class EfipayService:
    """Servicio para integración con Efipay"""
    
    def __init__(self):
        self.base_url = settings.EFIPAY_BASE_URL
        self.public_key = settings.EFIPAY_PUBLIC_KEY
        self.private_key = settings.EFIPAY_PRIVATE_KEY
    
    def _get_headers(self):
        return {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.private_key}'
        }
    
    def crear_pago(self, monto, descripcion, referencia, email, redirect_url=None):
        """Crear un pago único"""
        payload = {
            'amount': int(monto * 100),
            'currency': 'COP',
            'description': descripcion,
            'reference': referencia,
            'customer_email': email,
            'redirect_url': redirect_url or '',
        }
        
        try:
            response = requests.post(
                f'{self.base_url}/payments',
                headers=self._get_headers(),
                json=payload,
                timeout=30
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def crear_suscripcion(self, plan_id, email, redirect_url=None):
        """Crear una suscripción recurrente"""
        payload = {
            'plan_id': plan_id,
            'customer_email': email,
            'redirect_url': redirect_url or '',
        }
        
        try:
            response = requests.post(
                f'{self.base_url}/subscriptions',
                headers=self._get_headers(),
                json=payload,
                timeout=30
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def cancelar_suscripcion(self, subscription_id):
        """Cancelar una suscripción"""
        try:
            response = requests.delete(
                f'{self.base_url}/subscriptions/{subscription_id}',
                headers=self._get_headers(),
                timeout=30
            )
            return response.json() if response.content else {'success': True}
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def verificar_firma(payload, signature, secret):
        """Verificar firma HMAC del webhook"""
        expected = hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected, signature)


class PlanesListView(generics.ListAPIView):
    """Lista de planes disponibles (público)"""
    permission_classes = [AllowAny]
    queryset = Plan.objects.filter(activo=True).order_by('precio')
    serializer_class = PlanSerializer


class MisSuscripcionesView(generics.ListAPIView):
    """Lista de suscripciones del usuario"""
    permission_classes = [IsAuthenticated]
    serializer_class = SuscripcionSerializer

    def get_queryset(self):
        return Suscripcion.objects.filter(usuario=self.request.user)


class SuscripcionActivaView(APIView):
    """Obtener suscripción activa del usuario"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        suscripcion = Suscripcion.objects.filter(
            usuario=request.user,
            estado='activa'
        ).first()
        
        if not suscripcion:
            return Response(
                {'detail': 'No tienes suscripción activa'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        return Response(SuscripcionSerializer(suscripcion).data)


class CrearSuscripcionView(APIView):
    """Crear nueva suscripción"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CrearSuscripcionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        plan = Plan.objects.get(pk=serializer.validated_data['plan_id'])
        
        # Verificar si ya tiene suscripción activa
        suscripcion_activa = Suscripcion.objects.filter(
            usuario=request.user,
            estado='activa'
        ).exists()
        
        if suscripcion_activa:
            return Response(
                {'detail': 'Ya tienes una suscripción activa'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear suscripción pendiente
        suscripcion = Suscripcion.objects.create(
            usuario=request.user,
            plan=plan,
            estado='pendiente'
        )
        
        # Integrar con Efipay
        efipay = EfipayService()
        resultado = efipay.crear_pago(
            monto=float(plan.precio),
            descripcion=f'Suscripción {plan.nombre}',
            referencia=f'SUB-{suscripcion.id}',
            email=request.user.email,
            redirect_url=request.data.get('redirect_url', '')
        )
        
        if 'error' not in resultado:
            suscripcion.efipay_subscription_id = resultado.get('id', '')
            suscripcion.save()
        elif settings.DEBUG:
            # Fallback para desarrollo/simulación si falla Efipay (o no hay credenciales)
            suscripcion.estado = 'activa'
            suscripcion.fecha_inicio = timezone.now()
            suscripcion.fecha_fin = timezone.now() + timedelta(days=plan.duracion_dias)
            suscripcion.efipay_subscription_id = f"SIMULADO-{timezone.now().timestamp()}"
            suscripcion.save()
            
            # Limpiamos el error para que el frontend lo tome como éxito inmediato
            resultado = {'simulado': True}
        
        return Response({
            'suscripcion': SuscripcionSerializer(suscripcion).data,
            'efipay': resultado
        }, status=status.HTTP_201_CREATED)


class CancelarSuscripcionView(APIView):
    """Cancelar suscripción"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            suscripcion = Suscripcion.objects.get(pk=pk, usuario=request.user)
        except Suscripcion.DoesNotExist:
            return Response(
                {'detail': 'Suscripción no encontrada'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if suscripcion.estado == 'cancelada':
            return Response(
                {'detail': 'La suscripción ya está cancelada'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Cancelar en Efipay si tiene ID
        if suscripcion.efipay_subscription_id:
            efipay = EfipayService()
            efipay.cancelar_suscripcion(suscripcion.efipay_subscription_id)
        
        suscripcion.estado = 'cancelada'
        suscripcion.auto_renovar = False
        suscripcion.save()
        
        return Response({'mensaje': 'Suscripción cancelada exitosamente'})


class MisPagosView(generics.ListAPIView):
    """Lista de pagos del usuario"""
    permission_classes = [IsAuthenticated]
    serializer_class = PagoSerializer

    def get_queryset(self):
        return Pago.objects.filter(usuario=self.request.user)


class PagoUnicoView(APIView):
    """Realizar un pago único (donación, etc)"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        monto = request.data.get('monto')
        descripcion = request.data.get('descripcion', 'Pago único')
        
        if not monto or float(monto) <= 0:
            return Response(
                {'detail': 'Monto inválido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pago = Pago.objects.create(
            usuario=request.user,
            monto=monto,
            descripcion=descripcion,
            estado='pendiente'
        )
        
        efipay = EfipayService()
        resultado = efipay.crear_pago(
            monto=float(monto),
            descripcion=descripcion,
            referencia=f'PAY-{pago.id}',
            email=request.user.email,
            redirect_url=request.data.get('redirect_url', '')
        )
        
        if 'error' not in resultado:
            pago.efipay_payment_id = resultado.get('id', '')
            pago.save()
        
        return Response({
            'pago': PagoSerializer(pago).data,
            'efipay': resultado
        }, status=status.HTTP_201_CREATED)


@method_decorator(csrf_exempt, name='dispatch')
class WebhookEfipayView(APIView):
    """Webhook para recibir eventos de Efipay"""
    permission_classes = [AllowAny]

    def post(self, request):
        # Verificar firma
        signature = request.headers.get('X-Efipay-Signature', '')
        payload = request.body.decode('utf-8')
        
        if settings.EFIPAY_WEBHOOK_SECRET:
            if not EfipayService.verificar_firma(payload, signature, settings.EFIPAY_WEBHOOK_SECRET):
                return Response({'error': 'Firma inválida'}, status=status.HTTP_401_UNAUTHORIZED)
        
        data = request.data
        evento = data.get('event', '')
        
        # Guardar log
        log = WebhookLog.objects.create(
            evento=evento,
            payload=data
        )
        
        try:
            if evento == 'payment.approved':
                self._procesar_pago_aprobado(data)
            elif evento == 'payment.declined':
                self._procesar_pago_rechazado(data)
            elif evento == 'subscription.activated':
                self._procesar_suscripcion_activada(data)
            elif evento == 'subscription.cancelled':
                self._procesar_suscripcion_cancelada(data)
            elif evento == 'subscription.renewed':
                self._procesar_suscripcion_renovada(data)
            
            log.procesado = True
            log.save()
            
        except Exception as e:
            log.error = str(e)
            log.save()
        
        return Response({'received': True})
    
    def _procesar_pago_aprobado(self, data):
        reference = data.get('data', {}).get('reference', '')
        
        if reference.startswith('SUB-'):
            suscripcion_id = int(reference.replace('SUB-', ''))
            try:
                suscripcion = Suscripcion.objects.get(pk=suscripcion_id)
                suscripcion.estado = 'activa'
                suscripcion.fecha_inicio = timezone.now()
                suscripcion.fecha_fin = timezone.now() + timedelta(days=suscripcion.plan.duracion_dias)
                suscripcion.save()
                
                Pago.objects.create(
                    usuario=suscripcion.usuario,
                    suscripcion=suscripcion,
                    monto=suscripcion.plan.precio,
                    estado='aprobado',
                    efipay_payment_id=data.get('data', {}).get('id', ''),
                    descripcion=f'Pago suscripción {suscripcion.plan.nombre}'
                )
            except Suscripcion.DoesNotExist:
                pass
        
        elif reference.startswith('PAY-'):
            pago_id = int(reference.replace('PAY-', ''))
            try:
                pago = Pago.objects.get(pk=pago_id)
                pago.estado = 'aprobado'
                pago.save()
            except Pago.DoesNotExist:
                pass
    
    def _procesar_pago_rechazado(self, data):
        reference = data.get('data', {}).get('reference', '')
        
        if reference.startswith('PAY-'):
            pago_id = int(reference.replace('PAY-', ''))
            try:
                pago = Pago.objects.get(pk=pago_id)
                pago.estado = 'rechazado'
                pago.save()
            except Pago.DoesNotExist:
                pass
    
    def _procesar_suscripcion_activada(self, data):
        subscription_id = data.get('data', {}).get('id', '')
        try:
            suscripcion = Suscripcion.objects.get(efipay_subscription_id=subscription_id)
            suscripcion.estado = 'activa'
            suscripcion.fecha_inicio = timezone.now()
            suscripcion.fecha_fin = timezone.now() + timedelta(days=suscripcion.plan.duracion_dias)
            suscripcion.save()
        except Suscripcion.DoesNotExist:
            pass
    
    def _procesar_suscripcion_cancelada(self, data):
        subscription_id = data.get('data', {}).get('id', '')
        try:
            suscripcion = Suscripcion.objects.get(efipay_subscription_id=subscription_id)
            suscripcion.estado = 'cancelada'
            suscripcion.save()
        except Suscripcion.DoesNotExist:
            pass
    
    def _procesar_suscripcion_renovada(self, data):
        subscription_id = data.get('data', {}).get('id', '')
        try:
            suscripcion = Suscripcion.objects.get(efipay_subscription_id=subscription_id)
            suscripcion.fecha_fin = timezone.now() + timedelta(days=suscripcion.plan.duracion_dias)
            suscripcion.save()
            
            Pago.objects.create(
                usuario=suscripcion.usuario,
                suscripcion=suscripcion,
                monto=suscripcion.plan.precio,
                estado='aprobado',
                descripcion=f'Renovación {suscripcion.plan.nombre}'
            )
        except Suscripcion.DoesNotExist:
            pass


class SimularWebhookEfipayView(APIView):
    """
    Vista SOLO PARA DESARROLLO para simular pagos aprobados.
    Permite activar una suscripción inmediatamente para pruebas.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not settings.DEBUG:
            return Response(
                {'detail': 'Esta vista solo está disponible en modo DEBUG'},
                status=status.HTTP_403_FORBIDDEN
            )
            
        plan_id = request.data.get('plan_id')
        if not plan_id:
            return Response(
                {'detail': 'plan_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        try:
            plan = Plan.objects.get(pk=plan_id)
        except Plan.DoesNotExist:
            return Response(
                {'detail': 'Plan no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
            
        # Crear o actualizar suscripción
        suscripcion, created = Suscripcion.objects.get_or_create(
            usuario=request.user,
            defaults={
                'plan': plan,
                'estado': 'activa'
            }
        )
        
        # Forzar estado activo y fechas
        suscripcion.plan = plan
        suscripcion.estado = 'activa'
        suscripcion.fecha_inicio = timezone.now()
        suscripcion.fecha_fin = timezone.now() + timedelta(days=plan.duracion_dias)
        suscripcion.efipay_subscription_id = f"SIMULADO-{timezone.now().timestamp()}"
        suscripcion.save()
        
        # Crear registro de pago simulado
        Pago.objects.create(
            usuario=request.user,
            suscripcion=suscripcion,
            monto=plan.precio,
            estado='aprobado',
            efipay_payment_id=f"SIMULADO-{timezone.now().timestamp()}",
            descripcion=f'Pago SIMULADO suscripción {plan.nombre}',
            metadata={'simulado': True}
        )
        
        return Response({
            'mensaje': 'Suscripción activada exitosamente (Modo Simulación)',
            'suscripcion': SuscripcionSerializer(suscripcion).data
        })

