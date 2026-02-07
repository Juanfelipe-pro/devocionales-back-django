from django.apps import AppConfig


class ContenidoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'contenido'

    def ready(self):
        import contenido.signals
    verbose_name = 'Contenido'
