# Imagen para desplegar la API en cualquier plataforma con contenedores
# (Fly.io, Railway, Cloud Run, un servidor propio...).
#
#   docker build -t numeros-romanos .
#   docker run --rm -p 8000:8000 -e DJANGO_DEBUG=1 numeros-romanos
#
# Para producción, en lugar de DJANGO_DEBUG=1:
#   -e DJANGO_DEBUG=0 -e DJANGO_SECRET_KEY=... -e DJANGO_ALLOWED_HOSTS=midominio.com

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Usuario sin privilegios
RUN useradd --create-home aplicacion && chown -R aplicacion:aplicacion /app
USER aplicacion

EXPOSE 8000

CMD ["sh", "-c", "gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --log-file -"]
