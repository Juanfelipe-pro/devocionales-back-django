from django.contrib import admin
from .models import WaitlistEntry

@admin.register(WaitlistEntry)
class WaitlistEntryAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'apellido', 'email', 'tipo_documento', 'numero_documento', 'fecha_registro', 'activo')
    list_filter = ('tipo_documento', 'referido', 'activo', 'fecha_registro')
    search_fields = ('nombre', 'apellido', 'email', 'numero_documento')
    readonly_fields = ('fecha_registro',)
