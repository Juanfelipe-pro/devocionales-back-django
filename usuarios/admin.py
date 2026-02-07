from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Usuario, Rol


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion', 'created_at']
    search_fields = ['nombre']


@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    list_display = ['email', 'nombre', 'apellido', 'tipo_documento', 'numero_documento', 'is_active', 'created_at']
    list_filter = ['is_active', 'is_staff', 'tipo_documento', 'rol', 'created_at']
    search_fields = ['email', 'nombre', 'apellido', 'numero_documento']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Información Personal', {'fields': ('nombre', 'apellido', 'tipo_documento', 'numero_documento')}),
        ('Contacto', {'fields': ('indicativo_pais', 'telefono', 'ciudad')}),
        ('Adicional', {'fields': ('referido', 'rol')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas', {'fields': ('last_login',)}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nombre', 'apellido', 'tipo_documento', 'numero_documento', 'password1', 'password2'),
        }),
    )

    readonly_fields = ['last_login']
