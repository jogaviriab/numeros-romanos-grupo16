"""Archivo WSGI para PythonAnywhere — Números romanos (Grupo 16).

CÓMO SE USA
===========

Este archivo **no se ejecuta desde el repositorio**. Es una plantilla: hay que
copiar su contenido en el archivo WSGI que PythonAnywhere crea para su web app,
que vive fuera del proyecto, en:

    /var/www/<usuario>_pythonanywhere_com_wsgi.py

Lo abre desde la pestaña **Web** del panel, en el enlace «WSGI configuration
file». Borre todo lo que traiga y pegue esto, cambiando las tres líneas
marcadas con CAMBIAR.

Como ese archivo está fuera del repositorio y solo usted puede leerlo, es el
lugar correcto para la SECRET_KEY: no queda en Git.

Genere la clave en una consola Bash de PythonAnywhere:

    python3 -c "import secrets; print(secrets.token_urlsafe(50))"
"""

import os
import sys

# --------------------------------------------------------------------------- #
# CAMBIAR 1: su nombre de usuario de PythonAnywhere.
# La ruta debe terminar en «entregable2_api», que es donde está manage.py.
# --------------------------------------------------------------------------- #
USUARIO = "SU_USUARIO_DE_PYTHONANYWHERE"
REPOSITORIO = "numeros-romanos-grupo16"

RUTA_PROYECTO = f"/home/{USUARIO}/{REPOSITORIO}/entregable2_api"

if RUTA_PROYECTO not in sys.path:
    sys.path.insert(0, RUTA_PROYECTO)

# --------------------------------------------------------------------------- #
# Configuración de producción. settings.py lee todo esto del entorno.
# --------------------------------------------------------------------------- #
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

os.environ["DJANGO_DEBUG"] = "0"

# CAMBIAR 2: pegue aquí la clave que generó. No la suba al repositorio.
os.environ["DJANGO_SECRET_KEY"] = "PEGUE_AQUI_LA_CLAVE_GENERADA"

# CAMBIAR 3: su dominio de PythonAnywhere.
os.environ["DJANGO_ALLOWED_HOSTS"] = f"{USUARIO}.pythonanywhere.com"

# PythonAnywhere sirve el sitio por HTTPS y reenvía la petición por HTTP con el
# encabezado X-Forwarded-Proto, que settings.py ya reconoce. Si en la pestaña Web
# NO activó «Force HTTPS», ponga estas dos en "0" para evitar un bucle de
# redirecciones mientras lo prueba.
os.environ["DJANGO_SSL_REDIRECT"] = "1"
os.environ["DJANGO_COOKIE_SECURE"] = "1"

# HSTS obliga al navegador a usar HTTPS durante un año y es difícil de revertir.
# Déjelo en "0" mientras prueba; súbalo cuando el sitio esté estable.
os.environ["DJANGO_HSTS_SECONDS"] = "0"

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
