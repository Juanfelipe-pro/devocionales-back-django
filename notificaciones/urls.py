from django.urls import path
from .views import (
    RegistrarDispositivoView, EliminarDispositivoView,
    ConfiguracionNotificacionView, MisNotificacionesView,
    NotificacionesNoLeidasView, MarcarLeidaView, MarcarTodasLeidasView,
    EnviarNotificacionMasivaView
)

urlpatterns = [
    # Dispositivos
    path('dispositivos/registrar/', RegistrarDispositivoView.as_view(), name='registrar_dispositivo'),
    path('dispositivos/eliminar/<str:token>/', EliminarDispositivoView.as_view(), name='eliminar_dispositivo'),
    
    # Configuración
    path('configuracion/', ConfiguracionNotificacionView.as_view(), name='config_notificaciones'),
    
    # Notificaciones
    path('mis-notificaciones/', MisNotificacionesView.as_view(), name='mis_notificaciones'),
    path('no-leidas/', NotificacionesNoLeidasView.as_view(), name='no_leidas'),
    path('marcar-leida/', MarcarLeidaView.as_view(), name='marcar_leida'),
    path('marcar-todas-leidas/', MarcarTodasLeidasView.as_view(), name='marcar_todas_leidas'),
    
    # Admin
    path('admin/enviar-masiva/', EnviarNotificacionMasivaView.as_view(), name='enviar_masiva'),
]
