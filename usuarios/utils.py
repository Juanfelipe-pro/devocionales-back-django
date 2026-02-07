import requests
import json
from django.conf import settings

class BrevoService:
    """Servicio para integración con Brevo (anteriormente Sendinblue)"""
    
    API_URL = "https://api.brevo.com/v3/smtp/email"
    
    @staticmethod
    def enviar_correo(destinatario, asunto, contenido_html, nombre_destinatario=None):
        """
        Envía un correo electrónico usando la API de Brevo.
        """
        if not settings.BREVO_API_KEY:
            print("ADVERTENCIA: BREVO_API_KEY no está configurada. No se envió el correo.")
            return False

        headers = {
            "accept": "application/json",
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json"
        }
        
        to_list = [{"email": destinatario}]
        if nombre_destinatario:
            to_list[0]["name"] = nombre_destinatario
            
        payload = {
            "sender": {"email": settings.BREVO_SENDER_EMAIL},
            "to": to_list,
            "subject": asunto,
            "htmlContent": contenido_html
        }
        
        try:
            response = requests.post(
                BrevoService.API_URL,
                data=json.dumps(payload),
                headers=headers,
                timeout=10
            )
            
            if response.status_code in [201, 200, 202]:
                return True
            else:
                print(f"Error enviando correo Brevo: {response.text}")
                return False
                
        except Exception as e:
            print(f"Excepción enviando correo Brevo: {str(e)}")
            return False

    @staticmethod
    def enviar_recuperacion_password(email, token, nombre=None):
        """
        Envía el correo de recuperación de contraseña.
        """
        # TODO: Ajustar la URL del frontend según corresponda
        # En producción cambiar por dominio real
        # Para pruebas locales con Live Server (puerto 5500 usualmente)
        base_url = "http://127.0.0.1:5500/frontend/pages/restablecer.html"
        link = f"{base_url}?token={token}"
        
        html_content = f"""
        <html>
        <body>
            <h1>Recuperación de Contraseña</h1>
            <p>Hola{f' {nombre}' if nombre else ''},</p>
            <p>Hemos recibido una solicitud para restablecer tu contraseña.</p>
            <p>Para continuar, haz clic en el siguiente enlace:</p>
            <p>
                <a href="{link}" style="padding: 10px 20px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px;">
                    Restablecer Contraseña
                </a>
            </p>
            <p>Si el botón no funciona, copia y pega este enlace en tu navegador:</p>
            <p>{link}</p>
            <p>Si no solicitaste este cambio, puedes ignorar este correo.</p>
            <p>Este enlace expirará en 24 horas.</p>
        </body>
        </html>
        """
        
        return BrevoService.enviar_correo(
            destinatario=email,
            asunto="Recuperación de Contraseña - Devocionales",
            contenido_html=html_content,
            nombre_destinatario=nombre
        )
