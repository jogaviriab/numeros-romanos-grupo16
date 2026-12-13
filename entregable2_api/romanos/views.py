"""Vistas HTTP de la API Números romanos.

Las vistas solo traducen entre HTTP y los casos de uso de :mod:`romanos.servicios`.
Toda respuesta usa el mismo contrato JSON:

* Éxito::

      {"ok": true, "datos": {...}}

* Error::

      {"ok": false, "error": {"codigo": "...", "mensaje": "...",
                              "regla": "RF-xx", "detalle": {...}}}

Códigos de estado usados:

===== ==========================================================
200   La petición se atendió.
400   La entrada no cumple una regla del dominio o el JSON es inválido.
405   El método HTTP no está permitido en ese recurso.
415   El cuerpo no viene como ``application/json``.
===== ==========================================================
"""

from __future__ import annotations

import functools
import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from . import servicios
from .dominio import ErrorRomano

TIPO_JSON = "application/json"


# --------------------------------------------------------------------------- #
# Utilidades de respuesta
# --------------------------------------------------------------------------- #

def _ok(datos: dict, estado: int = 200) -> JsonResponse:
    return JsonResponse({"ok": True, "datos": datos}, status=estado, json_dumps_params={"ensure_ascii": False})


def _error(codigo: str, mensaje: str, regla: str, detalle: dict | None = None,
           estado: int = 400) -> JsonResponse:
    cuerpo = {
        "ok": False,
        "error": {
            "codigo": codigo,
            "mensaje": mensaje,
            "regla": regla,
            "detalle": detalle or {},
        },
    }
    return JsonResponse(cuerpo, status=estado, json_dumps_params={"ensure_ascii": False})


def _error_de_dominio(exc: ErrorRomano) -> JsonResponse:
    return _error(exc.codigo, exc.mensaje, exc.regla, exc.detalle)


def _leer_cuerpo(request):
    """Devuelve ``(cuerpo, respuesta_de_error)``. Solo uno de los dos es distinto de None."""
    tipo = (request.content_type or "").split(";")[0].strip().lower()
    if tipo != TIPO_JSON:
        return None, _error(
            "tipo_de_contenido_invalido",
            f"El cuerpo de la petición debe enviarse como {TIPO_JSON}.",
            "API",
            {"recibido": request.content_type or ""},
            estado=415,
        )
    if not request.body:
        return None, _error(
            "peticion_invalida",
            "El cuerpo de la petición está vacío.",
            "API",
            estado=400,
        )
    try:
        cuerpo = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return None, _error(
            "json_invalido",
            "El cuerpo de la petición no es un JSON válido.",
            "API",
            {"detalle": str(exc)},
            estado=400,
        )
    except ValueError:
        # JSON bien formado con un número de más de 4300 dígitos: Python se niega
        # a convertirlo. Es una entrada inválida, no un error del servidor.
        return None, _error(
            "peticion_invalida",
            "El cuerpo contiene un número con demasiados dígitos.",
            "API",
            estado=400,
        )
    if not isinstance(cuerpo, dict):
        return None, _error(
            "peticion_invalida",
            "El cuerpo de la petición debe ser un objeto JSON.",
            "API",
            {"recibido": type(cuerpo).__name__},
            estado=400,
        )
    return cuerpo, None


def metodos_permitidos(*metodos):
    """Como ``require_http_methods``, pero el 405 sigue el contrato JSON de la API.

    ``require_http_methods`` responde con un cuerpo vacío y ``text/html``, lo que
    rompe la promesa de que toda respuesta de la API es JSON. Aquí se devuelve el
    mismo sobre de error de las demás respuestas y la cabecera ``Allow`` que exige
    HTTP (RFC 9110) para un 405.
    """
    permitidos = [metodo.upper() for metodo in metodos]

    def decorador(vista):
        @functools.wraps(vista)
        def envoltura(request, *args, **kwargs):
            if request.method not in permitidos:
                respuesta = _error(
                    "metodo_no_permitido",
                    f"El método {request.method} no está permitido en este recurso. "
                    f"Use: {', '.join(permitidos)}.",
                    "API",
                    {"metodo": request.method, "permitidos": permitidos},
                    estado=405,
                )
                respuesta["Allow"] = ", ".join(permitidos)
                return respuesta
            return vista(request, *args, **kwargs)

        return envoltura

    return decorador


def _campo_obligatorio(cuerpo: dict, nombre: str, regla: str):
    """Devuelve ``(valor, respuesta_de_error)``."""
    if nombre not in cuerpo:
        return None, _error(
            "campo_faltante",
            f"Falta el campo obligatorio «{nombre}».",
            regla,
            {"campo": nombre},
        )
    return cuerpo[nombre], None


# --------------------------------------------------------------------------- #
# Recursos
# --------------------------------------------------------------------------- #

@csrf_exempt
@metodos_permitidos("GET")
def salud(request):
    """Comprobación rápida de que el servicio responde."""
    return _ok({"servicio": "numeros-romanos", "version": "1.0", "estado": "activo"})


@csrf_exempt
@metodos_permitidos("GET")
def simbolos(request):
    """RF-14: los siete símbolos y las seis formas sustractivas."""
    return _ok(servicios.ver_simbolos())


@csrf_exempt
@metodos_permitidos("GET", "POST")
def menu(request):
    """RF-01 (GET: bienvenida y menú) y RF-02/RF-15 (POST: elegir una opción)."""
    if request.method == "GET":
        return _ok(servicios.ver_menu())

    cuerpo, fallo = _leer_cuerpo(request)
    if fallo is not None:
        return fallo
    opcion, fallo = _campo_obligatorio(cuerpo, "opcion", "RF-02")
    if fallo is not None:
        return fallo
    try:
        return _ok(servicios.elegir_opcion(opcion, request.session))
    except ErrorRomano as exc:
        return _error_de_dominio(exc)


@csrf_exempt
@metodos_permitidos("POST")
def entero_a_romano(request):
    """RF-03, RF-04, RF-05 y RF-13."""
    cuerpo, fallo = _leer_cuerpo(request)
    if fallo is not None:
        return fallo
    numero, fallo = _campo_obligatorio(cuerpo, "numero", "RF-03")
    if fallo is not None:
        return fallo
    try:
        return _ok(servicios.convertir_entero_a_romano(numero, request.session))
    except ErrorRomano as exc:
        return _error_de_dominio(exc)


@csrf_exempt
@metodos_permitidos("POST")
def romano_a_entero(request):
    """RF-06 a RF-13."""
    cuerpo, fallo = _leer_cuerpo(request)
    if fallo is not None:
        return fallo
    romano, fallo = _campo_obligatorio(cuerpo, "romano", "RF-06")
    if fallo is not None:
        return fallo
    try:
        return _ok(servicios.convertir_romano_a_entero(romano, request.session))
    except ErrorRomano as exc:
        return _error_de_dominio(exc)


@csrf_exempt
@metodos_permitidos("GET")
def sesion(request):
    """Cuántas conversiones lleva la sesión actual (apoyo a RF-16)."""
    return _ok({"conversiones": servicios.conversiones_realizadas(request.session)})


@csrf_exempt
@metodos_permitidos("POST")
def salir(request):
    """RF-16: informa el total de conversiones y reinicia el contador."""
    return _ok(servicios.salir(request.session))


# --------------------------------------------------------------------------- #
# Interfaz web (se usa en las pruebas con Selenium de la Sesión 07)
# --------------------------------------------------------------------------- #

@require_http_methods(["GET"])
def inicio(request):
    return render(request, "romanos/index.html")


def recurso_no_encontrado(request, exception=None):
    return _error(
        "recurso_no_encontrado",
        "El recurso solicitado no existe.",
        "API",
        {"ruta": request.path},
        estado=404,
    )
