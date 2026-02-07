from rest_framework import serializers
from .models import Plan, Suscripcion, Pago


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = [
            'id', 'nombre', 'descripcion', 'precio',
            'duracion_dias', 'es_recurrente', 'destacado'
        ]


class SuscripcionSerializer(serializers.ModelSerializer):
    plan_nombre = serializers.CharField(source='plan.nombre', read_only=True)
    plan_precio = serializers.DecimalField(source='plan.precio', max_digits=10, decimal_places=2, read_only=True)
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)

    class Meta:
        model = Suscripcion
        fields = [
            'id', 'usuario', 'usuario_email', 'plan', 'plan_nombre',
            'plan_precio', 'estado', 'fecha_inicio', 'fecha_fin',
            'auto_renovar', 'created_at'
        ]
        read_only_fields = ['id', 'usuario', 'fecha_inicio', 'fecha_fin', 'created_at']


class PagoSerializer(serializers.ModelSerializer):
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)

    class Meta:
        model = Pago
        fields = [
            'id', 'usuario', 'usuario_email', 'suscripcion',
            'monto', 'estado', 'descripcion', 'created_at'
        ]
        read_only_fields = ['id', 'usuario', 'created_at']


class CrearSuscripcionSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()

    def validate_plan_id(self, value):
        try:
            Plan.objects.get(pk=value, activo=True)
        except Plan.DoesNotExist:
            raise serializers.ValidationError('Plan no encontrado o inactivo')
        return value
