# Despliegue de la página Números romanos

Grupo 16 · Entregable #2

La aplicación es una página web (`/`) que consume su propia API (`/api/v1/`).
**No usa base de datos**, así que desplegarla es solo poner a correr un proceso
WSGI. No hay `migrate`, ni `collectstatic` indispensable (el CSS y el JavaScript
van dentro de la plantilla).

---

## 1. Variables de entorno

Todo lo que cambia entre el computador y el servidor se lee del entorno. Sin
ninguna variable, el proyecto arranca en modo desarrollo.

| Variable | Obligatoria en el servidor | Para qué sirve |
|---|---|---|
| `DJANGO_DEBUG` | Sí → `0` | Apaga el modo desarrollo y activa las protecciones |
| `DJANGO_SECRET_KEY` | Sí | Firma las cookies de sesión. Genérela y no la publique |
| `DJANGO_ALLOWED_HOSTS` | Según la plataforma | Dominios permitidos, separados por comas |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | No | Por omisión, `https://` + cada host permitido |
| `DJANGO_SSL_REDIRECT` | No (`1`) | Ponga `0` si la plataforma no ofrece HTTPS |
| `DJANGO_COOKIE_SECURE` | No (`1`) | Ponga `0` solo si sirve por HTTP |
| `DJANGO_HSTS_SECONDS` | No (`31536000`) | Ponga `0` mientras pruebe el dominio |

En Render, Railway y Azure el dominio se detecta solo
(`RENDER_EXTERNAL_HOSTNAME`, `RAILWAY_PUBLIC_DOMAIN`, `WEBSITE_HOSTNAME`), así
que `DJANGO_ALLOWED_HOSTS` sobra.

Generar una clave:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Antes de desplegar, confirme que la configuración de producción está sana:

```bash
DJANGO_DEBUG=0 DJANGO_SECRET_KEY=... DJANGO_ALLOWED_HOSTS=midominio.com \
  python manage.py check --deploy
# System check identified no issues (0 silenced).
```

---

## 2. Opción A — Render (plan gratuito, es la más corta)

1. Suba el proyecto a un repositorio de GitHub.
2. En <https://dashboard.render.com> elija **New → Web Service** y conecte el
   repositorio.
3. Configure:
   - **Root Directory:** `entregable2_api`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:**
     `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --log-file -`
4. En **Environment**, añada `DJANGO_DEBUG=0` y `DJANGO_SECRET_KEY=<la clave>`.
5. **Create Web Service**. En dos o tres minutos la página queda en
   `https://<nombre>.onrender.com/`.

El archivo [`render.yaml`](render.yaml) ya trae todo lo anterior: si crea el
servicio como **Blueprint**, Render lo lee y solo hay que confirmar.

> El plan gratuito duerme el servicio tras unos minutos sin visitas; la primera
> petición después tarda ~30 s. Para una sustentación, abra la página un minuto
> antes.

## 3. Opción B — PythonAnywhere (sin tarjeta, es la de la universidad)

Toda la configuración va en un solo archivo, del que hay una plantilla lista en
[`despliegue/pythonanywhere_wsgi.py`](despliegue/pythonanywhere_wsgi.py).

### 3.1 Subir el código

Cree una cuenta gratuita en <https://www.pythonanywhere.com> y abra una
**Bash console** (pestaña *Consoles* → *Bash*).

```bash
git clone https://github.com/jogaviriab/numeros-romanos-grupo16.git
cd numeros-romanos-grupo16/entregable2_api

mkvirtualenv --python=/usr/bin/python3.10 romanos
pip install -r requirements.txt
```

Elija **Python 3.10 u 3.11**: Django 4.2 no admite versiones más nuevas. La
consola le dejará el prompt con `(romanos)` delante; si lo pierde, vuelva con
`workon romanos`.

Anote las dos rutas que necesitará enseguida:

| Qué | Valor |
|---|---|
| Carpeta del proyecto | `/home/<usuario>/numeros-romanos-grupo16/entregable2_api` |
| Entorno virtual | `/home/<usuario>/.virtualenvs/romanos` |

> La carpeta del proyecto termina en **`entregable2_api`**, que es donde está
> `manage.py`. Apuntar a la raíz del repositorio es el error más común.

### 3.2 Generar la clave secreta

En la misma consola:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copie el resultado. No lo escriba en ningún archivo del repositorio.

### 3.3 Crear la web app

Pestaña **Web** → *Add a new web app* → *Next* → **Manual configuration**
(no «Django»: esa opción crea un proyecto nuevo y pisa el suyo) → **Python 3.10**.

Luego, en la misma pestaña:

- **Source code:** `/home/<usuario>/numeros-romanos-grupo16/entregable2_api`
- **Virtualenv:** `/home/<usuario>/.virtualenvs/romanos`
- **Force HTTPS:** actívelo.

### 3.4 Configurar el archivo WSGI

En la pestaña Web, abra el enlace **WSGI configuration file**
(`/var/www/<usuario>_pythonanywhere_com_wsgi.py`). Borre todo su contenido y
pegue el de [`despliegue/pythonanywhere_wsgi.py`](despliegue/pythonanywhere_wsgi.py),
cambiando las tres líneas marcadas con `CAMBIAR`: su usuario, el nombre del
repositorio y la clave secreta.

Ese archivo vive **fuera del repositorio** y solo usted puede leerlo, así que es
el sitio correcto para la clave: no acaba en Git.

Guarde y pulse el botón verde **Reload**. El sitio queda en
`https://<usuario>.pythonanywhere.com/`.

### 3.5 Comprobar

Abra la página: debe mostrar la bienvenida, el menú con las cuatro opciones y el
contador de conversiones en el pie. Pruebe convertir `1990` → `MCMXC` y `IIII` →
mensaje de repetición excesiva.

Si algo falla, el **error log** de la pestaña Web dice exactamente qué. Los dos
fallos típicos:

| Síntoma en el log | Causa |
|---|---|
| `ModuleNotFoundError: No module named 'config'` | La ruta no termina en `entregable2_api` |
| `DisallowedHost ... <usuario>.pythonanywhere.com` | Falta o está mal `DJANGO_ALLOWED_HOSTS` en el WSGI |
| El navegador da vueltas redirigiendo | No activó *Force HTTPS*; ponga `DJANGO_SSL_REDIRECT` en `"0"` |

### 3.6 Actualizar después de un cambio

```bash
workon romanos
cd ~/numeros-romanos-grupo16
git pull
```

Y pulse **Reload** en la pestaña Web. No hace falta nada más: sin base de datos
no hay `migrate`, y sin estáticos propios no hay `collectstatic`.

> **Para un proyecto de semestre:** en el plan gratuito la web app **caduca cada
> tres meses** y hay que renovarla con un botón en la pestaña Web. Si la
> sustentación es más tarde, revise que siga activa el día anterior.

## 4. Opción C — Contenedor (Fly.io, Railway, Cloud Run, servidor propio)

```bash
docker build -t numeros-romanos .
docker run --rm -p 8000:8000 \
  -e DJANGO_DEBUG=0 \
  -e DJANGO_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(50))')" \
  -e DJANGO_ALLOWED_HOSTS=localhost \
  -e DJANGO_SSL_REDIRECT=0 -e DJANGO_COOKIE_SECURE=0 \
  numeros-romanos
```

`DJANGO_SSL_REDIRECT=0` y `DJANGO_COOKIE_SECURE=0` son necesarios al probar por
HTTP en local; en la plataforma, con HTTPS, se quitan.

## 5. Opción D — Solo en la red local (para mostrarlo en clase sin internet)

```bash
python manage.py runserver 0.0.0.0:8000
```

Los demás equipos entran a `http://<su-ip>:8000/`. En Windows, si prefiere un
servidor de producción:

```bash
pip install waitress
waitress-serve --port=8000 config.wsgi:application
```

---

## 6. Comprobación después de desplegar

```bash
curl https://<dominio>/api/v1/salud/
curl -X POST https://<dominio>/api/v1/conversiones/entero-a-romano/ \
     -H "Content-Type: application/json" -d "{\"numero\": 1990}"
```

Y la página en el navegador: debe mostrar la bienvenida, el menú con las cuatro
opciones y el contador de conversiones en el pie.

Para correr las pruebas de interfaz contra el sitio ya desplegado (en lugar del
servidor de pruebas de Django), ejecute:

```bash
pip install -r requirements-dev.txt
python manage.py test romanos.tests.test_interfaz_selenium
```

Esas pruebas levantan su propio servidor con `LiveServerTestCase`. Si quiere
apuntarlas al sitio público, reemplace `self.live_server_url` del `setUp` por la
URL desplegada; el Page Object no cambia.

## 7. Qué NO hace falta

- `python manage.py migrate` — no hay base de datos.
- `python manage.py collectstatic` — no hay archivos estáticos propios.
- Un servidor de archivos estáticos o un CDN.

## 8. Verificación previa hecha sobre esta configuración

La configuración de producción se comprobó sirviendo la aplicación **a través
del callable WSGI**, igual que hace PythonAnywhere, y no con `runserver`:

| Comprobación | Resultado |
|---|---|
| `GET /` devuelve la página con el menú | 200 |
| `GET` por HTTP redirige a HTTPS | 301 a `https://…` |
| Un `Host` ajeno a `ALLOWED_HOSTS` se rechaza | 400 |
| `POST` de conversión: 1990 → MCMXC con su desglose | correcto |
| La cookie de sesión viaja `Secure` y `HttpOnly` | sí |
| El contador de la sesión persiste entre peticiones (RF-16) | sí |
| Un número romano inválido devuelve JSON con su regla | 400, `RF-09` |
| Una ruta inexistente devuelve JSON, no HTML | 404 `application/json` |
| Con `DEBUG=0` no se filtran trazas de Django | sin `Traceback` |

También `python manage.py check --deploy` sale limpio con las variables de
producción definidas.
