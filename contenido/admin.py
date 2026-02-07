from django.contrib import admin
from .models import Devocional, Video, ProgresoLectura, Favorito, EnVivo


@admin.register(Devocional)
class DevocionalAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'semana', 'dia_semana', 'fecha_publicacion', 'personaje', 'publicado', 'destacado']
    list_filter = ['publicado', 'destacado', 'semana', 'dia_semana', 'fecha_publicacion']
    list_editable = ['publicado', 'destacado']
    search_fields = ['titulo', 'personaje', 'cita_biblica', 'desarrollo_meditacion']
    date_hierarchy = 'fecha_publicacion'
    ordering = ['-fecha_publicacion']
    
    fieldsets = (
        ('Identificación', {
            'fields': ('semana', 'dia_semana', 'fecha_publicacion')
        }),
        ('Tema del Día', {
            'fields': ('personaje', 'titulo', 'subtitulo', 'cita_biblica', 'imagen')
        }),
        ('Sección 1: Recomendaciones', {
            'fields': ('recomendaciones_dia',),
            'classes': ('collapse',)
        }),
        ('Sección 2: Texto Bíblico y Desarrollo', {
            'fields': ('texto_biblico', 'desarrollo_meditacion'),
            'classes': ('collapse',)
        }),
        ('Sección 3: Meditación Ignaciana', {
            'fields': ('meditacion_ignaciana',),
            'classes': ('collapse',)
        }),
        ('Sección 4: Oración Espontánea', {
            'fields': ('pautas_oracion',),
            'classes': ('collapse',)
        }),
        ('Configuración', {
            'fields': ('tiempo_lectura', 'audio', 'autor', 'publicado', 'destacado')
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'plataforma', 'fecha_publicacion', 'destacado', 'activo', 'vistas']
    list_filter = ['plataforma', 'destacado', 'activo', 'fecha_publicacion']
    list_editable = ['destacado', 'activo']
    search_fields = ['titulo', 'descripcion']
    date_hierarchy = 'fecha_publicacion'
    ordering = ['-fecha_publicacion']
    
    fieldsets = (
        ('Información', {
            'fields': ('titulo', 'descripcion', 'duracion')
        }),
        ('Video', {
            'fields': ('url_video', 'url_embed', 'plataforma', 'thumbnail')
        }),
        ('Configuración', {
            'fields': ('fecha_publicacion', 'destacado', 'activo', 'vistas')
        }),
    )
    
    readonly_fields = ['url_embed', 'vistas']


@admin.register(ProgresoLectura)
class ProgresoLecturaAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'devocional', 'seccion_actual', 'porcentaje', 'completado', 'updated_at']
    list_filter = ['completado', 'seccion_actual', 'updated_at']
    search_fields = ['usuario__email', 'devocional__titulo']
    raw_id_fields = ['usuario', 'devocional']
    readonly_fields = ['fecha_inicio', 'updated_at']


@admin.register(Favorito)
class FavoritoAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'devocional', 'created_at']
    list_filter = ['created_at']
    search_fields = ['usuario__email', 'devocional__titulo']
    raw_id_fields = ['usuario', 'devocional']


@admin.register(EnVivo)
class EnVivoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'plataforma', 'fecha_inicio', 'activo', 'destacado']
    list_filter = ['plataforma', 'activo', 'destacado', 'fecha_inicio']
    list_editable = ['activo', 'destacado']
    search_fields = ['titulo', 'descripcion']
