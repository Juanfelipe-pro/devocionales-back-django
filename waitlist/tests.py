from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import WaitlistEntry
from .serializers import WaitlistCreateSerializer

class WaitlistModelTest(TestCase):
    def test_telefono_completo(self):
        entry = WaitlistEntry.objects.create(
            tipo_documento='CC',
            numero_documento='1234567890',
            nombre='Test',
            apellido='User',
            email='test@example.com',
            indicativo_pais='+57',
            telefono='3001234567',
            acepta_terminos=True
        )
        self.assertEqual(entry.telefono_completo, '+573001234567')

class WaitlistAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('waitlist-list')
        self.valid_payload = {
            'tipo_documento': 'CC',
            'numero_documento': '1234567890',
            'nombre': 'Test',
            'apellido': 'User',
            'email': 'test@example.com',
            'indicativo_pais': '+57',
            'telefono': '3001234567',
            'acepta_terminos': True
        }

    def test_create_valid_waitlist_entry(self):
        response = self.client.post(self.url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(WaitlistEntry.objects.count(), 1)
        self.assertEqual(WaitlistEntry.objects.get().email, 'test@example.com')

    def test_create_duplicate_waitlist_entry(self):
        self.client.post(self.url, self.valid_payload, format='json')
        response = self.client.post(self.url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)
        self.assertIn('Este correo electrónico ya está registrado', str(response.data['email'][0]))

    def test_invalid_document_format(self):
        payload = self.valid_payload.copy()
        payload['numero_documento'] = 'invalid'
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('numero_documento', response.data)

    def test_verify_document_exists(self):
        self.client.post(self.url, self.valid_payload, format='json')
        verify_url = reverse('waitlist-verificar-documento', args=['1234567890']) # Corrected URL pattern matching
        # Wait, the URL pattern is 'verificar-documento/(?P<numero>[^/.]+)'
        # reverse likely waitlist-verificar-documento
        # Let's check verify
        response = self.client.get(f'/api/waitlist/verificar-documento/{self.valid_payload["numero_documento"]}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['exists'])

    def test_verify_email_exists(self):
        self.client.post(self.url, self.valid_payload, format='json')
        response = self.client.get(f'/api/waitlist/verificar-email/{self.valid_payload["email"]}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['exists'])
