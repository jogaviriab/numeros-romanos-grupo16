"""Configuración de Django para la API Números romanos (Grupo 16).

La configuración es deliberadamente mínima:

* **Sin base de datos.** La aplicación no persiste nada; el contador de
  conversiones (RF-16) vive en una sesión firmada en cookie. Por eso
  ``DATABASES`` queda vacío y las pruebas corren sin crear una base de datos.
* **Sin apps de contrib innecesarias.** Solo se habilita la aplicación
  ``romanos`` y el middleware de sesión.
* **Lista para desplegar.** Todo lo que cambia entre el computador de
  desarrollo y el servidor se lee de variables de entorno. Sin ninguna
  variable definida, el proyecto arranca en modo desarrollo; ver DESPLIEGUE.md.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _booleano(nombre, por_defecto="0"):
    return os.environ.get(nombre, por_defecto).strip().lower() in ("1", "true", "si", "sí", "yes")


def _lista(nombre, por_defecto=""):
    return [v.strip() for v in os.environ.get(nombre, por_defecto).split(",") if v.strip()]


# --------------------------------------------------------------------------- #
# Entorno
# --------------------------------------------------------------------------- #

# En desarrollo, DEBUG=1 por omisión. En el servidor se define DJANGO_DEBUG=0.
DEBUG = _booleano("DJANGO_DEBUG", "1")

# Clave de desarrollo; en el servidor se define DJANGO_SECRET_KEY.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-grupo16-numeros-romanos-clave-de-desarrollo",
)
if not DEBUG and SECRET_KEY.startswith("django-insecure-"):
    raise RuntimeError(
        "Defina DJANGO_SECRET_KEY antes de desplegar con DJANGO_DEBUG=0. "
        "Genere una con: python -c \"import secrets; print(secrets.token_urlsafe(50))\""
    )

# Dominios permitidos. En desarrollo se aceptan todos; en el servidor se indica
# el dominio real, por ejemplo: DJANGO_ALLOWED_HOSTS=numeros-romanos.onrender.com
ALLOWED_HOSTS = _lista("DJANGO_ALLOWED_HOSTS") or (["*"] if DEBUG else [])

# Varias plataformas (Render, Railway…) publican el dominio en una variable.
for _variable in ("RENDER_EXTERNAL_HOSTNAME", "RAILWAY_PUBLIC_DOMAIN", "WEBSITE_HOSTNAME"):
    _dominio = os.environ.get(_variable)
    if _dominio and _dominio not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_dominio)

# Necesario para que el formulario de la página funcione tras un proxy HTTPS.
CSRF_TRUSTED_ORIGINS = _lista("DJANGO_CSRF_TRUSTED_ORIGINS") or [
    f"https://{host}" for host in ALLOWED_HOSTS if host != "*"
]

# --------------------------------------------------------------------------- #
# Aplicación
# --------------------------------------------------------------------------- #

INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "romanos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Sin base de datos: la sesión se guarda firmada dentro de una cookie.
DATABASES = {}
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"

LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --------------------------------------------------------------------------- #
# Seguridad en producción
# --------------------------------------------------------------------------- #

if not DEBUG:
    # La plataforma termina el TLS y reenvía por HTTP; este encabezado le dice
    # a Django que la petición original sí era segura.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = _booleano("DJANGO_SSL_REDIRECT", "1")
    SESSION_COOKIE_SECURE = _booleano("DJANGO_COOKIE_SECURE", "1")
    CSRF_COOKIE_SECURE = _booleano("DJANGO_COOKIE_SECURE", "1")
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"
    # HSTS: un año. Empiece en 0 si el dominio todavía sirve algo por HTTP.
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", 31536000))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
