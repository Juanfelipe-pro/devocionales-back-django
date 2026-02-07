from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAdminUser
from django.shortcuts import get_object_or_404
from .models import WaitlistEntry
from .serializers import WaitlistCreateSerializer, WaitlistResponseSerializer

class WaitlistViewSet(viewsets.ModelViewSet):
    queryset = WaitlistEntry.objects.all().order_by('-fecha_registro')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return WaitlistCreateSerializer
        return WaitlistResponseSerializer

    def get_permissions(self):
        if self.action == 'create' or self.action in ['verificar_documento', 'verificar_email']:
            return [AllowAny()]
        return [IsAdminUser()]

    @action(detail=False, methods=['get'], url_path='count')
    def count(self, request):
        count = self.get_queryset().count()
        return Response({'count': count})

    @action(detail=False, methods=['get'], url_path='verificar-documento/(?P<numero>[^/]+)')
    def verificar_documento(self, request, numero=None):
        exists = WaitlistEntry.objects.filter(numero_documento=numero).exists()
        return Response({'exists': exists})

    @action(detail=False, methods=['get'], url_path='verificar-email/(?P<email>[^/]+)')
    def verificar_email(self, request, email=None):
        exists = WaitlistEntry.objects.filter(email=email).exists()
        return Response({'exists': exists})
