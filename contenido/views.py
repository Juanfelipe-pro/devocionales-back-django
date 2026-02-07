from datetime import date
from django.utils import timezone
from django.db.models import Count, Q
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from suscripciones.permissions import HasActiveSubscription
from .models import Devocional, Video, ProgresoLectura, Favorito, EnVivo
from .serializers import (
    DevocionalListSerializer, DevocionalDetalleSerializer, DevocionalCalendarioSerializer,
    VideoSerializer, ProgresoLecturaSerializer, ActualizarProgresoSerializer,
    FavoritoSerializer, EnVivoSerializer
)


# ==================== DEVOCIONALES ====================

class DevocionalHoyView(APIView):
    """Obtener el devocional de hoy"""
    permission_classes = [HasActiveSubscription]

    def get(self, request):
        hoy = date.today()
        
        # Buscar devocional de hoy
        devocional = Devocional.objects.filter(
            fecha_publicacion=hoy,
            publicado=True
        ).first()
        
        # Si no hay de hoy, buscar el más reciente
        if not devocional:
            devocional = Devocional.objects.filter(
                fecha_publicacion__lte=hoy,
                publicado=True
            ).first()
        
        if not devocional:
            return Response(
                {'detail': 'No hay devocional disponible'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = DevocionalDetalleSerializer(devocional, context={'request': request})
        return Response(serializer.data)


class DevocionalListView(generics.ListAPIView):
    """Lista de devocionales con filtros"""
    permission_classes = [HasActiveSubscription]
    serializer_class = DevocionalListSerializer

    def get_queryset(self):
        queryset = Devocional.objects.filter(publicado=True)
        
        # Filtro por destacado
        destacado = self.request.query_params.get('destacado')
        if destacado:
            queryset = queryset.filter(destacado=True)
        
        # Filtro por búsqueda
        buscar = self.request.query_params.get('buscar')
        if buscar:
            queryset = queryset.filter(
                Q(titulo__icontains=buscar) |
                Q(personaje__icontains=buscar) |
                Q(cita_biblica__icontains=buscar)
            )
        
        return queryset


class DevocionalDetalleView(generics.RetrieveAPIView):
    """Detalle de un devocional"""
    permission_classes = [HasActiveSubscription]
    queryset = Devocional.objects.filter(publicado=True)
    serializer_class = DevocionalDetalleSerializer



class DevocionalCalendarioView(APIView):
    """Obtener devocionales por mes para el calendario"""
    permission_classes = [HasActiveSubscription]

    def get(self, request, anio, mes):
        # Validar año y mes
        try:
            anio = int(anio)
            mes = int(mes)
            if mes < 1 or mes > 12:
                raise ValueError()
        except ValueError:
            return Response(
                {'detail': 'Año o mes inválido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obtener devocionales del mes
        devocionales = Devocional.objects.filter(
            fecha_publicacion__year=anio,
            fecha_publicacion__month=mes,
            publicado=True
        ).order_by('fecha_publicacion')
        
        # Optimización: Obtener progresos en una sola consulta
        progresos_dict = {}
        if request.user.is_authenticated:
            progresos = ProgresoLectura.objects.filter(
                usuario=request.user,
                devocional__in=devocionales
            )
            progresos_dict = {p.devocional_id: p for p in progresos}

        # Asignar progreso a cada devocional para el serializador si es necesario, 
        # o calcular estadísticas directamente.
        
        serializer = DevocionalCalendarioSerializer(
            devocionales, 
            many=True, 
            context={'request': request}
        )
        
        # Calcular estadísticas del mes usando el diccionario
        total = devocionales.count()
        completados = 0
        en_progreso = 0
        
        if request.user.is_authenticated:
            for dev in devocionales:
                progreso = progresos_dict.get(dev.id)
                if progreso:
                    if progreso.completado:
                        completados += 1
                    elif progreso.porcentaje > 0:
                        en_progreso += 1
        
        return Response({
            'anio': anio,
            'mes': mes,
            'total_devocionales': total,
            'completados': completados,
            'en_progreso': en_progreso,
            'devocionales': serializer.data
        })


class MesesDisponiblesView(APIView):
    """Obtener lista de meses que tienen devocionales"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Obtener meses únicos con devocionales
        # Usamos trunc para agrupar por mes
        from django.db.models.functions import TruncMonth
        from django.db.models import Count, Q

        qs = Devocional.objects.filter(publicado=True).annotate(
            mes=TruncMonth('fecha_publicacion')
        ).values('mes').annotate(
            total_devocionales=Count('id'),
            total_completados=Count(
                'progresos',
                filter=Q(
                    progresos__usuario=request.user,
                    progresos__completado=True
                )
            )
        ).order_by('-mes')
        
        resultado = []
        for item in qs:
            fecha = item['mes']
            if fecha:
                resultado.append({
                    'anio': fecha.year,
                    'mes': fecha.month,
                    'total_devocionales': item['total_devocionales'],
                    'completados': item['total_completados']
                })
        
        return Response(resultado)


# ==================== VIDEOS ====================

class VideoListView(generics.ListAPIView):
    """Lista de videos"""
    permission_classes = [HasActiveSubscription]
    queryset = Video.objects.filter(activo=True)
    serializer_class = VideoSerializer


class VideoDetalleView(generics.RetrieveAPIView):
    """Detalle de un video"""
    permission_classes = [HasActiveSubscription]
    queryset = Video.objects.filter(activo=True)
    serializer_class = VideoSerializer

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Incrementar vistas
        instance.vistas += 1
        instance.save(update_fields=['vistas'])
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class VideoDestacadoView(APIView):
    """Obtener el video destacado (Video de la Semana)"""
    permission_classes = [HasActiveSubscription]

    def get(self, request):
        video = Video.objects.filter(
            activo=True,
            destacado=True
        ).first()
        
        if not video:
            # Si no hay destacado, retornar el más reciente
            video = Video.objects.filter(activo=True).first()
        
        if not video:
            return Response(
                {'detail': 'No hay video disponible'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = VideoSerializer(video)
        return Response(serializer.data)


# ==================== PROGRESO ====================

class ActualizarProgresoView(APIView):
    """Actualizar progreso de lectura"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ActualizarProgresoSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        try:
            devocional = Devocional.objects.get(pk=data['devocional_id'])
        except Devocional.DoesNotExist:
            return Response(
                {'detail': 'Devocional no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        progreso, created = ProgresoLectura.objects.get_or_create(
            usuario=request.user,
            devocional=devocional
        )
        
        if 'seccion_actual' in data:
            progreso.seccion_actual = data['seccion_actual']
        
        if 'porcentaje' in data:
            progreso.porcentaje = data['porcentaje']
        
        if 'completado' in data:
            progreso.completado = data['completado']
            if data['completado'] and not progreso.fecha_completado:
                progreso.fecha_completado = timezone.now()
        
        if 'tiempo_lectura' in data:
            progreso.tiempo_lectura += data['tiempo_lectura']
        
        progreso.save()
        
        return Response(ProgresoLecturaSerializer(progreso).data)


class EstadisticasProgresoView(APIView):
    """Estadísticas de progreso del usuario"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        total = Devocional.objects.filter(publicado=True).count()
        
        progresos = ProgresoLectura.objects.filter(usuario=request.user)
        completados = progresos.filter(completado=True).count()
        en_progreso = progresos.filter(completado=False, porcentaje__gt=0).count()
        
        tiempo_total = sum(p.tiempo_lectura for p in progresos)
        
        return Response({
            'total_devocionales': total,
            'completados': completados,
            'en_progreso': en_progreso,
            'sin_iniciar': total - completados - en_progreso,
            'porcentaje_completado': round((completados / total * 100) if total > 0 else 0),
            'tiempo_total_segundos': tiempo_total,
            'tiempo_total_minutos': round(tiempo_total / 60)
        })


# ==================== FAVORITOS ====================

class FavoritosListView(generics.ListAPIView):
    """Lista de favoritos del usuario"""
    permission_classes = [IsAuthenticated]
    serializer_class = FavoritoSerializer

    def get_queryset(self):
        return Favorito.objects.filter(usuario=self.request.user).select_related('devocional')


class ToggleFavoritoView(APIView):
    """Agregar o quitar de favoritos"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        devocional_id = request.data.get('devocional_id')
        
        if not devocional_id:
            return Response(
                {'detail': 'devocional_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            devocional = Devocional.objects.get(pk=devocional_id)
        except Devocional.DoesNotExist:
            return Response(
                {'detail': 'Devocional no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        favorito, created = Favorito.objects.get_or_create(
            usuario=request.user,
            devocional=devocional
        )
        
        if not created:
            favorito.delete()
            return Response({
                'es_favorito': False,
                'mensaje': 'Eliminado de favoritos'
            })
        
        return Response({
            'es_favorito': True,
            'mensaje': 'Agregado a favoritos'
        })


# ==================== EN VIVOS ====================

class EnVivosListView(generics.ListAPIView):
    """Lista de transmisiones en vivo"""
    permission_classes = [IsAuthenticated]
    serializer_class = EnVivoSerializer

    def get_queryset(self):
        queryset = EnVivo.objects.filter(activo=True)
        
        ahora = timezone.now()
        
        # Filtro por en curso
        en_curso = self.request.query_params.get('en_curso')
        if en_curso:
            queryset = queryset.filter(
                fecha_inicio__lte=ahora
            ).filter(
                Q(fecha_fin__gte=ahora) | Q(fecha_fin__isnull=True)
            )
        
        # Filtro por próximos
        proximos = self.request.query_params.get('proximos')
        if proximos:
            queryset = queryset.filter(fecha_inicio__gt=ahora)
        
        # Filtro por destacado
        destacado = self.request.query_params.get('destacado')
        if destacado:
            queryset = queryset.filter(destacado=True)
        
        return queryset


class EnVivoDetalleView(generics.RetrieveAPIView):
    """Detalle de una transmisión en vivo"""
    permission_classes = [IsAuthenticated]
    queryset = EnVivo.objects.filter(activo=True)
    serializer_class = EnVivoSerializer


class EnVivoActivoView(APIView):
    """Obtener transmisión en vivo activa actual"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        ahora = timezone.now()
        
        # Buscar el más relevante que esté activo ahora
        vivo = EnVivo.objects.filter(
            activo=True,
            fecha_inicio__lte=ahora
        ).filter(
            Q(fecha_fin__gte=ahora) | Q(fecha_fin__isnull=True)
        ).order_by('-destacado', '-fecha_inicio').first()
        
        if not vivo:
            return Response({'active': False})
            
        serializer = EnVivoSerializer(vivo)
        data = serializer.data
        data['active'] = True
        return Response(data)
