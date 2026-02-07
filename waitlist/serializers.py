from rest_framework import serializers
from .models import WaitlistEntry
import re

class WaitlistCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaitlistEntry
        fields = [
            'tipo_documento', 'numero_documento', 'nombre', 'apellido',
            'email', 'indicativo_pais', 'telefono', 'ciudad',
            'referido', 'acepta_terminos'
        ]
        extra_kwargs = {
            'email': {
                'error_messages': {
                    'unique': "Este correo electrónico ya está registrado en la lista de espera"
                }
            },
            'numero_documento': {
                'error_messages': {
                    'unique': "Este número de documento ya está registrado en la lista de espera"
                }
            }
        }

    def validate(self, data):
        # Validate Document Type format
        tipo_documento = data.get('tipo_documento')
        numero_documento = data.get('numero_documento')

        if tipo_documento == 'CC':
            if not re.match(r'^\d{6,10}$', numero_documento):
                raise serializers.ValidationError({"numero_documento": "CC debe tener entre 6 y 10 dígitos numéricos."})
        elif tipo_documento == 'CE':
            if not re.match(r'^[a-zA-Z0-9]{6,7}$', numero_documento):
                raise serializers.ValidationError({"numero_documento": "CE debe tener entre 6 y 7 caracteres alfanuméricos."})
        elif tipo_documento == 'TI':
            if not re.match(r'^\d{10,11}$', numero_documento):
                raise serializers.ValidationError({"numero_documento": "TI debe tener entre 10 y 11 dígitos numéricos."})
        elif tipo_documento == 'PA':
            if not re.match(r'^[a-zA-Z0-9]{5,15}$', numero_documento):
                raise serializers.ValidationError({"numero_documento": "PA debe tener entre 5 y 15 caracteres alfanuméricos."})

        # Validate Phone
        telefono = data.get('telefono')
        if telefono and not re.match(r'^\d{7,15}$', telefono):
            raise serializers.ValidationError({"telefono": "El teléfono debe tener entre 7 y 15 dígitos."})

        # Validate Indicativo
        indicativo_pais = data.get('indicativo_pais')
        if indicativo_pais and not re.match(r'^\+\d{1,4}$', indicativo_pais):
            raise serializers.ValidationError({"indicativo_pais": "El indicativo debe empezar con + seguido de 1 a 4 dígitos."})

        # Validate Name/Surname
        for field in ['nombre', 'apellido']:
            value = data.get(field)
            if value:
                if len(value) < 2:
                    raise serializers.ValidationError({field: f"El {field} debe tener al menos 2 caracteres."})
                if not re.match(r'^[a-zA-Z\s]+$', value):
                    raise serializers.ValidationError({field: f"El {field} solo puede contener letras y espacios."})

        return data

class WaitlistResponseSerializer(serializers.ModelSerializer):
    telefono_completo = serializers.ReadOnlyField()

    class Meta:
        model = WaitlistEntry
        fields = [
            'id', 'tipo_documento', 'numero_documento', 'nombre', 'apellido',
            'email', 'indicativo_pais', 'telefono', 'telefono_completo',
            'ciudad', 'referido', 'acepta_terminos', 'fecha_registro', 'activo'
        ]
