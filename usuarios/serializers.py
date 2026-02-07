from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import Usuario, Rol


class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = ['id', 'nombre', 'descripcion']


class UsuarioSerializer(serializers.ModelSerializer):
    rol_nombre = serializers.CharField(source='rol.nombre', read_only=True)

    class Meta:
        model = Usuario
        fields = [
            'id', 'email', 'tipo_documento', 'numero_documento',
            'nombre', 'apellido', 'indicativo_pais', 'telefono',
            'ciudad', 'referido', 'rol', 'rol_nombre', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RegistroSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = Usuario
        fields = [
            'email', 'password', 'password_confirm', 'tipo_documento',
            'numero_documento', 'nombre', 'apellido', 'indicativo_pais',
            'telefono', 'ciudad', 'referido'
        ]

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Las contraseñas no coinciden'})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        usuario = Usuario.objects.create_user(**validated_data)
        return usuario


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if email and password:
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Credenciales inválidas')
            if not user.is_active:
                raise serializers.ValidationError('Usuario inactivo')
            data['user'] = user
        return data


class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField()
    password_nuevo = serializers.CharField(min_length=8)
    password_confirmar = serializers.CharField()

    def validate(self, data):
        if data['password_nuevo'] != data['password_confirmar']:
            raise serializers.ValidationError({'password_confirmar': 'Las contraseñas no coinciden'})
        return data


class PerfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = [
            'id', 'email', 'tipo_documento', 'numero_documento',
            'nombre', 'apellido', 'indicativo_pais', 'telefono',
            'ciudad', 'referido', 'created_at'
        ]
        read_only_fields = ['id', 'email', 'tipo_documento', 'numero_documento', 'created_at']


class SolicitarRecuperacionSerializer(serializers.Serializer):
    email = serializers.EmailField()


class RestablecerPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    password = serializers.CharField(min_length=8)
    password_confirm = serializers.CharField(min_length=8)

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Las contraseñas no coinciden'})
        return data

