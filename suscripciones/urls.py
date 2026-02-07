from django.urls import path
from .views import (
    PlanesListView, MisSuscripcionesView, SuscripcionActivaView,
    CrearSuscripcionView, CancelarSuscripcionView, MisPagosView,
    PagoUnicoView, WebhookEfipayView, SimularWebhookEfipayView
)

urlpatterns = [
    # Planes
    path('planes/', PlanesListView.as_view(), name='planes'),
    
    # Suscripciones
    path('mis-suscripciones/', MisSuscripcionesView.as_view(), name='mis_suscripciones'),
    path('suscripcion-activa/', SuscripcionActivaView.as_view(), name='suscripcion_activa'),
    path('crear-suscripcion/', CrearSuscripcionView.as_view(), name='crear_suscripcion'),
    path('cancelar-suscripcion/<int:pk>/', CancelarSuscripcionView.as_view(), name='cancelar_suscripcion'),
    
    # Pagos
    path('mis-pagos/', MisPagosView.as_view(), name='mis_pagos'),
    path('pago-unico/', PagoUnicoView.as_view(), name='pago_unico'),
    
    # Webhook
    path('webhook/efipay/', WebhookEfipayView.as_view(), name='webhook_efipay'),
    
    # Simulación (Solo Desarrollo)
    path('simular-pago/', SimularWebhookEfipayView.as_view(), name='simular_pago'),
]
