"""
Comando para enviar la notificación del devocional diario.
Ejecutar con cron a las 6:00 AM:
0 6 * * * cd /path/to/project && python manage.py enviar_devocional_diario
"""
from datetime import date
from django.core.management.base import BaseCommand
from django.utils import timezone
from contenido.models import Devocional
from notificaciones.models import DispositivoPush, ConfiguracionNotificacion, Notificacion, NotificacionUsuario
from notificaciones.views import FCMService
from usuarios.models import Usuario


class Command(BaseCommand):
    help = 'Envía la notificación del devocional diario'

    def handle(self, *args, **options):
        hoy = date.today()
        
        # Buscar devocional de hoy
        devocional = Devocional.objects.filter(
            fecha_publicacion=hoy,
            publicado=True
        ).first()
        
        if not devocional:
            self.stdout.write(self.style.WARNING(f'No hay devocional para {hoy}'))
            return
        
        # Crear notificación
        titulo = f'📖 {devocional.titulo}'
        mensaje = f'{devocional.personaje} - {devocional.cita_biblica}'
        
        notificacion = Notificacion.objects.create(
            titulo=titulo,
            mensaje=mensaje,
            tipo='devocional',
            url_accion=f'/pages/leer.html?id={devocional.id}'
        )
        
        # Obtener usuarios con notificaciones de devocional activadas
        usuarios = Usuario.objects.filter(
            is_active=True,
            config_notificaciones__devocional_diario=True
        )
        
        # Crear relación con usuarios
        for usuario in usuarios:
            NotificacionUsuario.objects.create(
                notificacion=notificacion,
                usuario=usuario
            )
        
        # Obtener tokens
        dispositivos = DispositivoPush.objects.filter(
            usuario__in=usuarios,
            activo=True
        )
        tokens = list(dispositivos.values_list('token', flat=True))
        
        # Enviar via FCM
        if tokens:
            resultado = FCMService.enviar_a_multiples(
                tokens=tokens,
                titulo=titulo,
                mensaje=mensaje,
                data={
                    'tipo': 'devocional',
                    'devocional_id': str(devocional.id),
                    'url': f'/pages/leer.html?id={devocional.id}'
                }
            )
            self.stdout.write(f'FCM Response: {resultado}')
        
        notificacion.enviada = True
        notificacion.fecha_envio = timezone.now()
        notificacion.save()
        
        self.stdout.write(self.style.SUCCESS(
            f'Notificación enviada: {titulo} a {len(tokens)} dispositivos'
        ))
