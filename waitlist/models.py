from django.db import models

class WaitlistEntry(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('CC', 'Cédula de Ciudadanía'),
        ('CE', 'Cédula de Extranjería'),
        ('TI', 'Tarjeta de Identidad'),
        ('PA', 'Pasaporte'),
    ]

    REFERRAL_CHOICES = [
        ('redes_sociales', 'Redes Sociales'),
        ('amigo', 'Amigo'),
        ('parroquia', 'Parroquia'),
        ('comunidad', 'Comunidad'),
        ('otro', 'Otro'),
    ]

    tipo_documento = models.CharField(max_length=2, choices=DOCUMENT_TYPE_CHOICES)
    numero_documento = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    indicativo_pais = models.CharField(max_length=5, default="+57")
    telefono = models.CharField(max_length=15)
    ciudad = models.CharField(max_length=100, null=True, blank=True)
    referido = models.CharField(max_length=20, choices=REFERRAL_CHOICES, null=True, blank=True)
    acepta_terminos = models.BooleanField()
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    @property
    def telefono_completo(self):
        return f"{self.indicativo_pais}{self.telefono}"

    def __str__(self):
        return f"{self.nombre} {self.apellido} - {self.email}"
