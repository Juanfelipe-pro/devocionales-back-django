from django.core.management.base import BaseCommand
from django.utils import timezone
from notificaciones.models import Notificacion, NotificacionUsuario, DispositivoPush
from notificaciones.views import FCMService
from usuarios.models import Usuario

class Command(BaseCommand):
    help = 'Envía la notificación diaria de devocional a las 6 AM'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando proceso de notificación diaria...'))
        
        # 1. Definir el mensaje
        titulo = "Devocional del día"
        mensaje = "Tienes un nuevo devocional"
        tipo = "devocional"
        
        # 2. Obtener usuarios suscritos a devocional diario
        usuarios = Usuario.objects.filter(
            config_notificaciones__devocional_diario=True,
            is_active=True
        )
        
        if not usuarios.exists():
            self.stdout.write(self.style.WARNING('No hay usuarios suscritos para notificar.'))
            return

        # 3. Crear registro de notificación
        notificacion = Notificacion.objects.create(
            titulo=titulo,
            mensaje=mensaje,
            tipo=tipo,
            enviada=False
        )
        
        # 4. Asociar usuarios y obtener tokens activos
        for usuario in usuarios:
            NotificacionUsuario.objects.create(
                notificacion=notificacion,
                usuario=usuario
            )
            
        dispositivos = DispositivoPush.objects.filter(
            usuario__in=usuarios,
            activo=True
        )
        tokens = list(dispositivos.values_list('token', flat=True))
        
        count_usuarios = usuarios.count()
        count_tokens = len(tokens)
        
        self.stdout.write(f'Usuarios destinatarios: {count_usuarios}')
        self.stdout.write(f'Dispositivos activos: {count_tokens}')
        
        # 5. Enviar vía FCM
        resultado = {}
        if tokens:
            try:
                # Usamos el servicio existente
                resultado = FCMService.enviar_a_multiples(
                    tokens=tokens,
                    titulo=titulo,
                    mensaje=mensaje,
                    data={
                        'tipo': tipo,
                        'url': '/pages/app.html',
                        'notificacion_id': str(notificacion.id),
                        'titulo': titulo,
                        'mensaje': mensaje
                    }
                )
                self.stdout.write(str(resultado))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error al enviar FCM: {e}'))
        
        # 6. Marcar como enviada
        notificacion.enviada = True
        notificacion.fecha_envio = timezone.now()
        notificacion.save()
        
        self.stdout.write(self.style.SUCCESS(f'Notificación enviada exitosamente a {count_tokens} dispositivos.'))
