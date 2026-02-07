from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Devocional, EnVivo
from notificaciones.models import Notificacion, NotificacionUsuario, DispositivoPush
from notificaciones.views import FCMService
from usuarios.models import Usuario

@receiver(post_save, sender=Devocional)
def notificar_nuevo_devocional(sender, instance, created, **kwargs):
    """
    Enviar notificación push cuando se publica un devocional.
    Se dispara solo cuando 'publicado' cambia a True.
    """
    if instance.publicado:
        # Verificar si acabamos de publicar (evitar spam en ediciones)
        # En un escenario real, deberíamos comparar con el estado anterior.
        # Por simplicidad, asumimos que si se guarda con publicado=True y es reciente, enviamos.
        
        # Verificar si ya existe notificación para este devocional para evitar duplicados
        existe = Notificacion.objects.filter(
            tipo='devocional',
            url_accion__contains=f'/pages/leer.html?id={instance.id}'
        ).exists()
        
        if not existe:
            # Crear Notificación
            titulo = f"Devocional: {instance.titulo}"
            mensaje = f"{instance.cita_biblica} - {instance.subtitulo or 'Comienza tu día con Dios'}"
            
            notificacion = Notificacion.objects.create(
                titulo=titulo,
                mensaje=mensaje,
                tipo='devocional',
                url_accion=f'/pages/leer.html?id={instance.id}',
                enviada=True,
                fecha_envio=instance.created_at # o now()
            )
            
            # Usuarios suscritos a devocionales
            usuarios = Usuario.objects.filter(
                config_notificaciones__devocional_diario=True,
                is_active=True
            )
            
            # Crear relaciones y obtener tokens
            NotificacionUsuario.objects.bulk_create([
                NotificacionUsuario(notificacion=notificacion, usuario=u) for u in usuarios
            ])
            
            tokens = DispositivoPush.objects.filter(
                usuario__in=usuarios,
                activo=True
            ).values_list('token', flat=True)
            
            # Enviar Push
            if tokens:
                FCMService.enviar_a_multiples(
                    tokens=list(tokens),
                    titulo=titulo,
                    mensaje=mensaje,
                    data={
                        'tipo': 'devocional',
                        'url': f'/pages/leer.html?id={instance.id}',
                        'id': str(instance.id)
                    }
                )

@receiver(post_save, sender=EnVivo)
def notificar_nuevo_envivo(sender, instance, created, **kwargs):
    if instance.activo and created:
        titulo = f"🔴 En Vivo: {instance.titulo}"
        mensaje = "Únete a la transmisión ahora"
        
        notificacion = Notificacion.objects.create(
            titulo=titulo,
            mensaje=mensaje,
            tipo='en_vivo',
            url_accion=instance.url,
            enviada=True
        )
        
        usuarios = Usuario.objects.filter(
            config_notificaciones__en_vivos=True, 
            is_active=True
        )
        
        NotificacionUsuario.objects.bulk_create([
            NotificacionUsuario(notificacion=notificacion, usuario=u) for u in usuarios
        ])
        
        tokens = list(DispositivoPush.objects.filter(
            usuario__in=usuarios, 
            activo=True
        ).values_list('token', flat=True))
        
        if tokens:
            FCMService.enviar_a_multiples(
                tokens=tokens,
                titulo=titulo,
                mensaje=mensaje,
                data={'url': instance.url}
            )
