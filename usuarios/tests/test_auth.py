from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from usuarios.models import Rol

Usuario = get_user_model()

class AuthTests(APITestCase):
    def setUp(self):
        self.registro_url = reverse('registrarse')
        self.login_url = reverse('login')
        self.user_data = {
            'email': 'test@example.com',
            'password': 'password123',
            'nombre': 'Test',
            'apellido': 'User',
            'numero_documento': '123456789'
        }

    def test_registro_usuario(self):
        """Prueba que un usuario pueda registrarse correctamente"""
        response = self.client.post(self.registro_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Usuario.objects.count(), 1)
        self.assertEqual(Usuario.objects.get().email, 'test@example.com')

    def test_login_usuario(self):
        """Prueba que un usuario pueda iniciar sesión y obtener tokens"""
        # Primero registrar
        self.client.post(self.registro_url, self.user_data, format='json')
        
        # Intentar login
        login_data = {
            'email': 'test@example.com',
            'password': 'password123'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_credenciales_invalidas(self):
        """Prueba login con contraseña incorrecta"""
        self.client.post(self.registro_url, self.user_data, format='json')
        
        login_data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
