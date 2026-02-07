from rest_framework import serializers
from .models import DispositivoPush, ConfiguracionNotificacion, Notificacion, NotificacionUsuario


class DispositivoPushSerializer(serializers.ModelSerializer):
    class Meta:
        model = DispositivoPush
        fields = ['id', 'token', 'plataforma', 'nombre_dispositivo', 'activo', 'created_at']
        read_only_fields = ['id', 'created_at']


class ConfiguracionNotificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConfiguracionNotificacion
        fields = ['devocional_diario', 'en_vivos', 'promociones', 'hora_preferida']


class NotificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacion
        fields = ['id', 'titulo', 'mensaje', 'tipo', 'imagen', 'url_accion', 'created_at']


class NotificacionUsuarioSerializer(serializers.ModelSerializer):
    notificacion = NotificacionSerializer(read_only=True)

    class Meta:
        model = NotificacionUsuario
        fields = ['id', 'notificacion', 'leida', 'fecha_leida', 'created_at']
