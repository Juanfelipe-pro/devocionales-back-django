from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegistroView, LoginView, LogoutView, PerfilView,
    CambiarPasswordView, ListaUsuariosView, DetalleUsuarioView,
    AsignarRolView, RolListCreateView, SolicitarRecuperacionView,
    RestablecerPasswordView
)

urlpatterns = [
    # Autenticación
    path('registro/', RegistroView.as_view(), name='registro'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Perfil
    path('perfil/', PerfilView.as_view(), name='perfil'),
    path('cambiar-password/', CambiarPasswordView.as_view(), name='cambiar_password'),
    path('recuperar-password/', SolicitarRecuperacionView.as_view(), name='recuperar_password'),
    path('restablecer-password/', RestablecerPasswordView.as_view(), name='restablecer_password'),
    
    # Admin
    path('lista/', ListaUsuariosView.as_view(), name='lista_usuarios'),
    path('<int:pk>/', DetalleUsuarioView.as_view(), name='detalle_usuario'),
    path('<int:pk>/asignar-rol/', AsignarRolView.as_view(), name='asignar_rol'),
    path('roles/', RolListCreateView.as_view(), name='roles'),
]
