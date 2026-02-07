from django.urls import path
from .views import (
    # Devocionales
    DevocionalHoyView, DevocionalListView, DevocionalDetalleView,
    DevocionalCalendarioView, MesesDisponiblesView,
    # Videos
    VideoListView, VideoDetalleView, VideoDestacadoView,
    # Progreso
    ActualizarProgresoView, EstadisticasProgresoView,
    # Favoritos
    FavoritosListView, ToggleFavoritoView,
    # En Vivos
    EnVivosListView, EnVivoDetalleView, EnVivoActivoView,
)

urlpatterns = [
    # Devocionales
    path('devocionales/hoy/', DevocionalHoyView.as_view(), name='devocional_hoy'),
    path('devocionales/', DevocionalListView.as_view(), name='devocionales_lista'),
    path('devocionales/<int:pk>/', DevocionalDetalleView.as_view(), name='devocional_detalle'),
    path('devocionales/calendario/<int:anio>/<int:mes>/', DevocionalCalendarioView.as_view(), name='devocional_calendario'),
    path('devocionales/meses-disponibles/', MesesDisponiblesView.as_view(), name='meses_disponibles'),
    
    # Videos
    path('videos/', VideoListView.as_view(), name='videos_lista'),
    path('videos/destacado/', VideoDestacadoView.as_view(), name='video_destacado'),
    path('videos/<int:pk>/', VideoDetalleView.as_view(), name='video_detalle'),
    
    # Progreso
    path('progreso/actualizar/', ActualizarProgresoView.as_view(), name='actualizar_progreso'),
    path('progreso/estadisticas/', EstadisticasProgresoView.as_view(), name='estadisticas_progreso'),
    
    # Favoritos
    path('favoritos/', FavoritosListView.as_view(), name='favoritos_lista'),
    path('favoritos/toggle/', ToggleFavoritoView.as_view(), name='toggle_favorito'),
    
    # En Vivos
    path('en-vivos/', EnVivosListView.as_view(), name='envivos_lista'),
    path('en-vivos/activo/', EnVivoActivoView.as_view(), name='envivo_activo'),
    path('en-vivos/<int:pk>/', EnVivoDetalleView.as_view(), name='envivo_detalle'),
]
