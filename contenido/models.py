from django.db import models
from django.conf import settings


class Devocional(models.Model):
    """Modelo actualizado para devocionales con estructura de 4 secciones"""
    
    DIA_SEMANA_CHOICES = [
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miercoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sabado', 'Sábado'),
        ('domingo', 'Domingo'),
    ]

    # Identificación
    semana = models.PositiveIntegerField(default=1, help_text='Número de semana (1, 2, 3...)')
    dia_semana = models.CharField(max_length=10, choices=DIA_SEMANA_CHOICES, default='lunes')
    fecha_publicacion = models.DateField(unique=True)
    
    # Tema del día
    personaje = models.CharField(max_length=100, blank=True, help_text='Ej: Samuel, David, María')
    titulo = models.CharField(max_length=200)
    subtitulo = models.CharField(max_length=300, blank=True)
    cita_biblica = models.CharField(max_length=100, help_text='Ej: 1 Samuel 3,1-21')
    imagen = models.ImageField(upload_to='devocionales/imagenes/', blank=True, null=True, help_text='Imagen alusiva al tema')
    
    # Sección 1: Recomendaciones del día
    recomendaciones_dia = models.TextField(
        help_text='Tiempos sugeridos y preparación para el día. Ej: 20 min lectura, 20 min meditación...'
    )
    
    # Sección 2: Texto bíblico y desarrollo
    texto_biblico = models.TextField(help_text='Versículo o pasaje bíblico completo')
    desarrollo_meditacion = models.TextField(help_text='Desarrollo principal del texto bíblico y meditación')
    
    # Sección 3: Meditación Ignaciana
    meditacion_ignaciana = models.TextField(help_text='Taller ignaciano con preguntas de reflexión personal')
    
    # Sección 4: Oración espontánea
    pautas_oracion = models.TextField(help_text='Pautas y guía para la oración espontánea')
    
    # Metadata
    tiempo_lectura = models.PositiveIntegerField(default=60, help_text='Tiempo estimado en minutos')
    audio = models.FileField(upload_to='devocionales/audios/', blank=True, null=True)
    publicado = models.BooleanField(default=False)
    destacado = models.BooleanField(default=False)
    autor = models.CharField(max_length=100, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Devocional'
        verbose_name_plural = 'Devocionales'
        ordering = ['-fecha_publicacion']

    def __str__(self):
        return f"Semana {self.semana} - {self.get_dia_semana_display()} | {self.titulo}"


class Video(models.Model):
    """Modelo para videos embebidos (YouTube, Vimeo, etc)"""
    
    PLATAFORMA_CHOICES = [
        ('youtube', 'YouTube'),
        ('vimeo', 'Vimeo'),
        ('facebook', 'Facebook'),
        ('otro', 'Otro'),
    ]

    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    url_video = models.URLField(help_text='URL del video (YouTube, Vimeo, etc)')
    url_embed = models.URLField(blank=True, help_text='URL para embed (se genera automáticamente)')
    plataforma = models.CharField(max_length=20, choices=PLATAFORMA_CHOICES, default='youtube')
    thumbnail = models.ImageField(upload_to='videos/thumbnails/', blank=True, null=True)
    duracion = models.CharField(max_length=10, blank=True, help_text='Ej: 12:34')
    
    fecha_publicacion = models.DateField()
    destacado = models.BooleanField(default=False, help_text='Marcar como Video de la Semana')
    activo = models.BooleanField(default=True)
    vistas = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Video'
        verbose_name_plural = 'Videos'
        ordering = ['-fecha_publicacion']

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        # Generar URL de embed automáticamente para YouTube
        if 'youtube.com/watch?v=' in self.url_video:
            video_id = self.url_video.split('watch?v=')[1].split('&')[0]
            self.url_embed = f'https://www.youtube.com/embed/{video_id}'
        elif 'youtu.be/' in self.url_video:
            video_id = self.url_video.split('youtu.be/')[1].split('?')[0]
            self.url_embed = f'https://www.youtube.com/embed/{video_id}'
        elif 'vimeo.com/' in self.url_video:
            video_id = self.url_video.split('vimeo.com/')[1].split('?')[0]
            self.url_embed = f'https://player.vimeo.com/video/{video_id}'
        super().save(*args, **kwargs)


class ProgresoLectura(models.Model):
    """Progreso de lectura del usuario por devocional"""
    
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='progresos')
    devocional = models.ForeignKey(Devocional, on_delete=models.CASCADE, related_name='progresos')
    
    seccion_actual = models.PositiveIntegerField(default=1, help_text='Sección actual (1-4)')
    porcentaje = models.PositiveIntegerField(default=0)
    completado = models.BooleanField(default=False)
    tiempo_lectura = models.PositiveIntegerField(default=0, help_text='Tiempo de lectura en segundos')
    
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_completado = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Progreso de Lectura'
        verbose_name_plural = 'Progresos de Lectura'
        unique_together = ['usuario', 'devocional']

    def __str__(self):
        return f"{self.usuario.email} - {self.devocional.titulo} ({self.porcentaje}%)"


class Favorito(models.Model):
    """Devocionales marcados como favoritos"""
    
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favoritos')
    devocional = models.ForeignKey(Devocional, on_delete=models.CASCADE, related_name='favoritos')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Favorito'
        verbose_name_plural = 'Favoritos'
        unique_together = ['usuario', 'devocional']

    def __str__(self):
        return f"{self.usuario.email} - {self.devocional.titulo}"


class EnVivo(models.Model):
    """Transmisiones en vivo"""
    
    PLATAFORMA_CHOICES = [
        ('youtube', 'YouTube'),
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('zoom', 'Zoom'),
        ('otro', 'Otro'),
    ]

    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    url = models.URLField()
    plataforma = models.CharField(max_length=20, choices=PLATAFORMA_CHOICES, default='youtube')
    imagen_miniatura = models.ImageField(upload_to='envivos/', blank=True, null=True)
    
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField(null=True, blank=True)
    activo = models.BooleanField(default=True)
    destacado = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'En Vivo'
        verbose_name_plural = 'En Vivos'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.titulo} - {self.fecha_inicio}"
