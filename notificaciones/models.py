from django.db import models
from django.conf import settings


class DispositivoPush(models.Model):
    """Dispositivos registrados para notificaciones push"""
    
    PLATAFORMA_CHOICES = [
        ('android', 'Android'),
        ('ios', 'iOS'),
        ('web', 'Web'),
    ]

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dispositivos')
    token = models.TextField(unique=True)
    plataforma = models.CharField(max_length=10, choices=PLATAFORMA_CHOICES, default='web')
    nombre_dispositivo = models.CharField(max_length=200, blank=True)
    activo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Dispositivo Push'
        verbose_name_plural = 'Dispositivos Push'

    def __str__(self):
        return f"{self.usuario.email} - {self.plataforma}"


class ConfiguracionNotificacion(models.Model):
    """Preferencias de notificación por usuario"""
    
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='config_notificaciones'
    )
    devocional_diario = models.BooleanField(default=True, help_text='Notificación del devocional diario')
    en_vivos = models.BooleanField(default=True, help_text='Notificaciones de transmisiones en vivo')
    promociones = models.BooleanField(default=True, help_text='Promociones y novedades')
    hora_preferida = models.TimeField(default='06:00:00', help_text='Hora preferida para recibir el devocional')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuración de Notificación'
        verbose_name_plural = 'Configuraciones de Notificaciones'

    def __str__(self):
        return f"Config de {self.usuario.email}"


class Notificacion(models.Model):
    """Notificaciones enviadas"""
    
    TIPO_CHOICES = [
        ('devocional', 'Devocional'),
        ('en_vivo', 'En Vivo'),
        ('promocion', 'Promoción'),
        ('sistema', 'Sistema'),
    ]

    titulo = models.CharField(max_length=200)
    mensaje = models.TextField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, default='sistema')
    imagen = models.URLField(blank=True)
    url_accion = models.URLField(blank=True)
    enviada = models.BooleanField(default=False)
    fecha_envio = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notificación'
        verbose_name_plural = 'Notificaciones'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tipo}: {self.titulo}"


class NotificacionUsuario(models.Model):
    """Relación de notificaciones con usuarios"""
    
    notificacion = models.ForeignKey(Notificacion, on_delete=models.CASCADE, related_name='usuarios')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notificaciones')
    leida = models.BooleanField(default=False)
    fecha_leida = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notificación de Usuario'
        verbose_name_plural = 'Notificaciones de Usuarios'
        unique_together = ['notificacion', 'usuario']

    def __str__(self):
        return f"{self.usuario.email} - {self.notificacion.titulo}"
