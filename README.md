# Backend - Despertando con el Espíritu Santo

Backend Django REST Framework para la plataforma de devocionales de Sembradores de Fe.

## 🏗️ Estructura

```
devocionales/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── devocionales/          # Proyecto principal
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── usuarios/              # App de usuarios
│   ├── models.py          # Usuario, Rol
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
├── suscripciones/         # App de suscripciones y pagos
│   ├── models.py          # Plan, Suscripcion, Pago, WebhookLog
│   ├── serializers.py
│   ├── views.py           # + EfipayService
│   ├── urls.py
│   └── admin.py
├── contenido/             # App de contenido
│   ├── models.py          # Devocional, Video, ProgresoLectura, Favorito, EnVivo
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
└── notificaciones/        # App de notificaciones
    ├── models.py          # DispositivoPush, ConfiguracionNotificacion, Notificacion
    ├── serializers.py
    ├── views.py           # + FCMService
    ├── urls.py
    └── admin.py
```

## 📦 Instalación

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Crear base de datos PostgreSQL
# CREATE DATABASE devocionales_db;

# Ejecutar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor
python manage.py runserver
```

## 🔗 Endpoints API

### Usuarios
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/usuarios/registro/` | Registrar usuario |
| POST | `/api/usuarios/login/` | Iniciar sesión |
| POST | `/api/usuarios/logout/` | Cerrar sesión |
| POST | `/api/usuarios/token/refresh/` | Renovar token |
| GET/PUT | `/api/usuarios/perfil/` | Ver/editar perfil |
| POST | `/api/usuarios/cambiar-password/` | Cambiar contraseña |

### Suscripciones
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/suscripciones/planes/` | Lista de planes |
| GET | `/api/suscripciones/suscripcion-activa/` | Suscripción actual |
| POST | `/api/suscripciones/crear-suscripcion/` | Crear suscripción |
| POST | `/api/suscripciones/cancelar-suscripcion/{id}/` | Cancelar |
| GET | `/api/suscripciones/mis-pagos/` | Historial de pagos |
| POST | `/api/suscripciones/webhook/efipay/` | Webhook Efipay |

### Contenido
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/contenido/devocionales/hoy/` | Devocional de hoy |
| GET | `/api/contenido/devocionales/` | Lista devocionales |
| GET | `/api/contenido/devocionales/{id}/` | Detalle devocional |
| GET | `/api/contenido/devocionales/calendario/{año}/{mes}/` | **NUEVO** Calendario |
| GET | `/api/contenido/devocionales/meses-disponibles/` | **NUEVO** Meses |
| GET | `/api/contenido/videos/` | Lista videos |
| GET | `/api/contenido/videos/destacado/` | **NUEVO** Video de la semana |
| POST | `/api/contenido/progreso/actualizar/` | Guardar progreso |
| GET | `/api/contenido/progreso/estadisticas/` | Estadísticas |
| GET | `/api/contenido/favoritos/` | Lista favoritos |
| POST | `/api/contenido/favoritos/toggle/` | Agregar/quitar favorito |
| GET | `/api/contenido/en-vivos/` | Transmisiones en vivo |

### Notificaciones
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/notificaciones/dispositivos/registrar/` | Registrar dispositivo |
| DELETE | `/api/notificaciones/dispositivos/eliminar/{token}/` | Eliminar dispositivo |
| GET/PUT | `/api/notificaciones/configuracion/` | Configuración |
| GET | `/api/notificaciones/mis-notificaciones/` | Mis notificaciones |
| POST | `/api/notificaciones/marcar-leida/` | Marcar como leída |

## 📖 Modelo Devocional (4 Secciones)

```
Devocional
├── Identificación
│   ├── semana (int)
│   ├── dia_semana (lunes-domingo)
│   └── fecha_publicacion (date, único)
│
├── Tema del Día
│   ├── personaje (ej: "Samuel")
│   ├── titulo
│   ├── subtitulo
│   ├── cita_biblica (ej: "1 Samuel 3,1-21")
│   └── imagen (imagen alusiva al tema)
│
├── Sección 1: Recomendaciones
│   └── recomendaciones_dia (tiempos sugeridos)
│
├── Sección 2: Texto Bíblico y Desarrollo
│   ├── texto_biblico
│   └── desarrollo_meditacion
│
├── Sección 3: Meditación Ignaciana
│   └── meditacion_ignaciana (taller con preguntas)
│
├── Sección 4: Oración Espontánea
│   └── pautas_oracion
│
└── Metadata
    ├── tiempo_lectura (minutos)
    ├── audio (opcional)
    ├── publicado
    └── destacado
```

## 🎬 Modelo Video

```
Video
├── titulo
├── descripcion
├── url_video (YouTube, Vimeo)
├── url_embed (generado automático)
├── plataforma
├── thumbnail
├── duracion ("12:34")
├── fecha_publicacion
├── destacado (Video de la Semana)
├── activo
└── vistas
```

## ⏰ Comandos Cron

```bash
# Enviar devocional diario a las 6:00 AM
0 6 * * * cd /path/to/project && python manage.py enviar_devocional_diario

# Verificar suscripciones expiradas (diario a medianoche)
0 0 * * * cd /path/to/project && python manage.py verificar_suscripciones
```

## 🔧 Configuración Producción

1. Copiar `.env.example` a `.env`
2. Configurar credenciales:
   - `SECRET_KEY` - Generar nueva
   - `DB_*` - PostgreSQL
   - `EFIPAY_*` - Credenciales Efipay
   - `FCM_SERVER_KEY` - Firebase Cloud Messaging
3. `DEBUG=False`
4. Configurar `ALLOWED_HOSTS`
5. Configurar `CORS_ALLOWED_ORIGINS`

## 📄 Licencia

Sembradores de Fe - Barranquilla, Colombia
