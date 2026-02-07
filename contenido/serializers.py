from rest_framework import serializers
from .models import Devocional, Video, ProgresoLectura, Favorito, EnVivo


class DevocionalListSerializer(serializers.ModelSerializer):
    """Serializer para listado de devocionales (resumen)"""
    es_favorito = serializers.SerializerMethodField()
    progreso = serializers.SerializerMethodField()
    dia_semana_display = serializers.CharField(source='get_dia_semana_display', read_only=True)

    class Meta:
        model = Devocional
        fields = [
            'id', 'semana', 'dia_semana', 'dia_semana_display', 'fecha_publicacion',
            'personaje', 'titulo', 'subtitulo', 'cita_biblica', 'imagen',
            'tiempo_lectura', 'destacado', 'es_favorito', 'progreso'
        ]

    def get_es_favorito(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorito.objects.filter(usuario=request.user, devocional=obj).exists()
        return False

    def get_progreso(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progreso = ProgresoLectura.objects.get(usuario=request.user, devocional=obj)
                return {
                    'seccion_actual': progreso.seccion_actual,
                    'porcentaje': progreso.porcentaje,
                    'completado': progreso.completado
                }
            except ProgresoLectura.DoesNotExist:
                pass
        return {'seccion_actual': 1, 'porcentaje': 0, 'completado': False}


class DevocionalDetalleSerializer(serializers.ModelSerializer):
    """Serializer para detalle completo del devocional"""
    es_favorito = serializers.SerializerMethodField()
    progreso = serializers.SerializerMethodField()
    dia_semana_display = serializers.CharField(source='get_dia_semana_display', read_only=True)

    class Meta:
        model = Devocional
        fields = [
            'id', 'semana', 'dia_semana', 'dia_semana_display', 'fecha_publicacion',
            'personaje', 'titulo', 'subtitulo', 'cita_biblica', 'imagen',
            'recomendaciones_dia', 'texto_biblico', 'desarrollo_meditacion',
            'meditacion_ignaciana', 'pautas_oracion',
            'tiempo_lectura', 'audio', 'autor', 'destacado',
            'es_favorito', 'progreso', 'created_at'
        ]

    def get_es_favorito(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorito.objects.filter(usuario=request.user, devocional=obj).exists()
        return False

    def get_progreso(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progreso = ProgresoLectura.objects.get(usuario=request.user, devocional=obj)
                return {
                    'seccion_actual': progreso.seccion_actual,
                    'porcentaje': progreso.porcentaje,
                    'completado': progreso.completado,
                    'tiempo_lectura': progreso.tiempo_lectura
                }
            except ProgresoLectura.DoesNotExist:
                pass
        return {'seccion_actual': 1, 'porcentaje': 0, 'completado': False, 'tiempo_lectura': 0}


class DevocionalCalendarioSerializer(serializers.ModelSerializer):
    """Serializer para vista de calendario (mínimo)"""
    progreso = serializers.SerializerMethodField()

    class Meta:
        model = Devocional
        fields = [
            'id', 'fecha_publicacion', 'titulo', 'personaje', 'cita_biblica', 'progreso'
        ]

    def get_progreso(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progreso = ProgresoLectura.objects.get(usuario=request.user, devocional=obj)
                return {
                    'porcentaje': progreso.porcentaje,
                    'completado': progreso.completado
                }
            except ProgresoLectura.DoesNotExist:
                pass
        return {'porcentaje': 0, 'completado': False}


class VideoSerializer(serializers.ModelSerializer):
    """Serializer para videos"""
    plataforma_display = serializers.CharField(source='get_plataforma_display', read_only=True)

    class Meta:
        model = Video
        fields = [
            'id', 'titulo', 'descripcion', 'url_video', 'url_embed',
            'plataforma', 'plataforma_display', 'thumbnail', 'duracion',
            'fecha_publicacion', 'destacado', 'vistas'
        ]


class ProgresoLecturaSerializer(serializers.ModelSerializer):
    devocional_titulo = serializers.CharField(source='devocional.titulo', read_only=True)

    class Meta:
        model = ProgresoLectura
        fields = [
            'id', 'devocional', 'devocional_titulo', 'seccion_actual',
            'porcentaje', 'completado', 'tiempo_lectura', 'fecha_inicio',
            'fecha_completado', 'updated_at'
        ]
        read_only_fields = ['id', 'fecha_inicio', 'updated_at']


class ActualizarProgresoSerializer(serializers.Serializer):
    devocional_id = serializers.IntegerField()
    seccion_actual = serializers.IntegerField(min_value=1, max_value=4, required=False)
    porcentaje = serializers.IntegerField(min_value=0, max_value=100, required=False)
    completado = serializers.BooleanField(required=False)
    tiempo_lectura = serializers.IntegerField(min_value=0, required=False)


class FavoritoSerializer(serializers.ModelSerializer):
    devocional_titulo = serializers.CharField(source='devocional.titulo', read_only=True)
    devocional_fecha = serializers.DateField(source='devocional.fecha_publicacion', read_only=True)
    devocional_personaje = serializers.CharField(source='devocional.personaje', read_only=True)
    devocional_imagen = serializers.ImageField(source='devocional.imagen', read_only=True)

    class Meta:
        model = Favorito
        fields = [
            'id', 'devocional', 'devocional_titulo', 'devocional_fecha',
            'devocional_personaje', 'devocional_imagen', 'created_at'
        ]


class EnVivoSerializer(serializers.ModelSerializer):
    plataforma_display = serializers.CharField(source='get_plataforma_display', read_only=True)

    class Meta:
        model = EnVivo
        fields = [
            'id', 'titulo', 'descripcion', 'url', 'plataforma',
            'plataforma_display', 'imagen_miniatura', 'fecha_inicio',
            'fecha_fin', 'activo', 'destacado'
        ]
