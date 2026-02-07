"""
URL configuration for devocionales project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API endpoints (DRF)
    path('api/usuarios/', include('usuarios.urls')),
    path('api/suscripciones/', include('suscripciones.urls')),
    path('api/contenido/', include('contenido.urls')),
    path('api/notificaciones/', include('notificaciones.urls')),
    path('api/waitlist/', include('waitlist.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
