from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from contenido.models import Devocional
from suscripciones.models import Plan, Suscripcion

Usuario = get_user_model()

class DevocionalTests(APITestCase):
    def setUp(self):
        self.user = Usuario.objects.create_user(
            email='test@example.com',
            password='password123',
            nombre='Test',
            apellido='User',
            numero_documento='123456789'
        )
        self.client.force_authenticate(user=self.user)
        
        # Crear Plan y Suscripción activa
        self.plan = Plan.objects.create(
            nombre='Plan Mensual',
            precio=10.00,
            duracion_dias=30
        )
        Suscripcion.objects.create(
            usuario=self.user,
            plan=self.plan,
            estado='activa',
            fecha_inicio=timezone.now(),
            fecha_fin=timezone.now() + timedelta(days=30)
        )
        
        # Crear devocional
        self.devocional = Devocional.objects.create(
            titulo='Devocional de Prueba',
            fecha_publicacion=timezone.now().date(),
            publicado=True,
            cita_biblica='Juan 3:16',
            texto_biblico='Porque tanto amó Dios al mundo...',
            desarrollo_meditacion='Contenido de prueba',
            meditacion_ignaciana='Preguntas...',
            pautas_oracion='Orar por...'
        )
        
        self.list_url = reverse('devocionales-list')
        self.hoy_url = reverse('devocional-hoy')

    def test_listar_devocionales(self):
        """Prueba listar devocionales con autenticación"""
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Dependiendo de la paginación, puede ser response.data['results'] o response.data
        if 'results' in response.data:
            self.assertEqual(len(response.data['results']), 1)
        else:
            self.assertEqual(len(response.data), 1)

    def test_devocional_hoy(self):
        """Prueba obtener devocional de hoy"""
        response = self.client.get(self.hoy_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['titulo'], 'Devocional de Prueba')

    def test_sin_autenticacion(self):
        """Prueba acceso denegado sin token"""
        self.client.force_authenticate(user=None)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
