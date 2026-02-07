from django.contrib import admin
from .models import Plan, Suscripcion, Pago, WebhookLog


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'precio', 'duracion_dias', 'es_recurrente', 'activo', 'destacado']
    list_filter = ['activo', 'es_recurrente', 'destacado']
    list_editable = ['activo', 'destacado']
    search_fields = ['nombre']


@admin.register(Suscripcion)
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'plan', 'estado', 'fecha_inicio', 'fecha_fin', 'auto_renovar', 'created_at']
    list_filter = ['estado', 'plan', 'auto_renovar', 'created_at']
    search_fields = ['usuario__email', 'usuario__nombre']
    raw_id_fields = ['usuario']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'monto', 'estado', 'descripcion', 'created_at']
    list_filter = ['estado', 'created_at']
    search_fields = ['usuario__email', 'efipay_payment_id']
    raw_id_fields = ['usuario', 'suscripcion']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(WebhookLog)
class WebhookLogAdmin(admin.ModelAdmin):
    list_display = ['evento', 'procesado', 'created_at']
    list_filter = ['evento', 'procesado', 'created_at']
    readonly_fields = ['evento', 'payload', 'procesado', 'error', 'created_at']
