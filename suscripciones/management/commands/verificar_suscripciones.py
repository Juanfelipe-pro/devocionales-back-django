"""
Comando para verificar y expirar suscripciones vencidas.
Ejecutar diariamente con cron:
0 0 * * * cd /path/to/project && python manage.py verificar_suscripciones
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from suscripciones.models import Suscripcion


class Command(BaseCommand):
    help = 'Verifica y expira suscripciones vencidas'

    def handle(self, *args, **options):
        ahora = timezone.now()
        
        # Buscar suscripciones activas vencidas
        suscripciones_vencidas = Suscripcion.objects.filter(
            estado='activa',
            fecha_fin__lt=ahora,
            auto_renovar=False
        )
        
        count = suscripciones_vencidas.count()
        
        if count > 0:
            suscripciones_vencidas.update(estado='expirada')
            self.stdout.write(self.style.SUCCESS(f'{count} suscripciones marcadas como expiradas'))
        else:
            self.stdout.write('No hay suscripciones para expirar')
        
        # Mostrar suscripciones próximas a vencer (3 días)
        from datetime import timedelta
        proximas = Suscripcion.objects.filter(
            estado='activa',
            fecha_fin__lte=ahora + timedelta(days=3),
            fecha_fin__gt=ahora
        )
        
        if proximas.exists():
            self.stdout.write(self.style.WARNING(
                f'{proximas.count()} suscripciones vencerán en los próximos 3 días'
            ))
