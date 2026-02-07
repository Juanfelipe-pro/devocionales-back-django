from django.contrib import admin
from .models import DispositivoPush, ConfiguracionNotificacion, Notificacion, NotificacionUsuario


@admin.register(DispositivoPush)
class DispositivoPushAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'plataforma', 'activo', 'created_at']
    list_filter = ['plataforma', 'activo', 'created_at']
    search_fields = ['usuario__email', 'nombre_dispositivo']
    raw_id_fields = ['usuario']


@admin.register(ConfiguracionNotificacion)
class ConfiguracionNotificacionAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'devocional_diario', 'en_vivos', 'promociones', 'hora_preferida']
    list_filter = ['devocional_diario', 'en_vivos', 'promociones']
    search_fields = ['usuario__email']
    raw_id_fields = ['usuario']


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'tipo', 'enviada', 'fecha_envio', 'created_at']
    list_filter = ['tipo', 'enviada', 'created_at']
    search_fields = ['titulo', 'mensaje']
    readonly_fields = ['enviada', 'fecha_envio', 'created_at']


@admin.register(NotificacionUsuario)
class NotificacionUsuarioAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'notificacion', 'leida', 'created_at']
    list_filter = ['leida', 'created_at']
    search_fields = ['usuario__email', 'notificacion__titulo']
    raw_id_fields = ['usuario', 'notificacion']
