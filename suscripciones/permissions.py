from rest_framework import permissions
from django.utils import timezone

class HasActiveSubscription(permissions.BasePermission):
    """
    Permite el acceso solo si el usuario tiene una suscripción activa.
    """

    def has_permission(self, request, view):
        # El usuario debe estar autenticado primero
        if not request.user or not request.user.is_authenticated:
            return False

        # Verificar si tiene suscripción activa
        # Usamos filter().exists() para mayor eficiencia
        has_subscription = request.user.suscripciones.filter(
            estado='activa',
            fecha_fin__gte=timezone.now()
        ).exists()

        return has_subscription
