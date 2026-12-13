"""Contrato de la API como esquemas JSON y un validador con la biblioteca estándar.

Es la técnica del **módulo 6** de la guía de la Sesión 10 (contratos y esquemas):
en lugar de revisar a mano algunos campos de cada respuesta, se describe la forma
completa de la respuesta y se valida de forma automática. Detecta cambios
incompatibles: un campo renombrado, un tipo que pasa de número a texto o un campo
obligatorio que desaparece.

El validador entiende solo las reglas que usa este contrato: ``type`` (uno o
varios), ``required``, ``properties``, ``additionalProperties``, ``items``,
``minItems``, ``maxItems``, ``minLength``, ``maxLength``, ``minimum``,
``maximum``, ``pattern`` y ``const``.

Un esquema no puede ver que el dato sea *correcto* (``{"romano": "X"}`` cumple el
esquema aunque el número fuera 1990): por eso complementa a las comprobaciones de
valores de ``test_api.py`` y no las reemplaza.
"""

import re

TIPOS = {
    "object": dict, "array": list, "string": str, "integer": int,
    "number": (int, float), "boolean": bool,
}


def _tipo_correcto(dato, tipo):
    if tipo in ("integer", "number") and isinstance(dato, bool):
        return False  # True no debe contar como número
    return isinstance(dato, TIPOS[tipo])


def validar(dato, esquema, ruta="respuesta"):
    """Devuelve la lista de errores. Si está vacía, el dato cumple el esquema."""
    tipos = esquema.get("type")
    if tipos:
        tipos = [tipos] if isinstance(tipos, str) else list(tipos)
        if not any(_tipo_correcto(dato, t) for t in tipos):
            return [f"{ruta}: se esperaba {'/'.join(tipos)} y llegó {type(dato).__name__} ({dato!r})"]
    errores = []

    if "const" in esquema and (type(dato) is not type(esquema["const"]) or dato != esquema["const"]):
        errores.append(f"{ruta}: debía valer {esquema['const']!r} y llegó {dato!r}")

    if isinstance(dato, dict):
        propiedades = esquema.get("properties", {})
        for campo in esquema.get("required", []):
            if campo not in dato:
                errores.append(f"{ruta}: falta el campo obligatorio '{campo}'")
        for campo, valor in dato.items():
            if campo in propiedades:
                errores += validar(valor, propiedades[campo], f"{ruta}.{campo}")
            elif esquema.get("additionalProperties") is False:
                errores.append(f"{ruta}: campo no permitido '{campo}'")
    elif isinstance(dato, list):
        if "minItems" in esquema and len(dato) < esquema["minItems"]:
            errores.append(f"{ruta}: tiene {len(dato)} elementos y se esperaban al menos {esquema['minItems']}")
        if "maxItems" in esquema and len(dato) > esquema["maxItems"]:
            errores.append(f"{ruta}: tiene {len(dato)} elementos y se esperaban como máximo {esquema['maxItems']}")
        for i, elemento in enumerate(dato):
            if "items" in esquema:
                errores += validar(elemento, esquema["items"], f"{ruta}[{i}]")
    elif isinstance(dato, str):
        if len(dato) < esquema.get("minLength", 0):
            errores.append(f"{ruta}: texto más corto que {esquema['minLength']}")
        if "maxLength" in esquema and len(dato) > esquema["maxLength"]:
            errores.append(f"{ruta}: texto más largo que {esquema['maxLength']}")
        if "pattern" in esquema and not re.search(esquema["pattern"], dato):
            errores.append(f"{ruta}: {dato!r} no cumple el patrón {esquema['pattern']}")
    elif isinstance(dato, (int, float)) and not isinstance(dato, bool):
        if "minimum" in esquema and dato < esquema["minimum"]:
            errores.append(f"{ruta}: {dato} es menor que {esquema['minimum']}")
        if "maximum" in esquema and dato > esquema["maximum"]:
            errores.append(f"{ruta}: {dato} es mayor que {esquema['maximum']}")
    return errores


# --------------------------------------------------------------------------- #
# El contrato de la API
# --------------------------------------------------------------------------- #

ROMANO = {"type": "string", "minLength": 1, "maxLength": 15, "pattern": r"^[IVXLCDM]+$"}
ENTERO = {"type": "integer", "minimum": 1, "maximum": 3999}
CONTADOR = {"type": "integer", "minimum": 0}

PARTE = {
    "type": "object", "required": ["simbolo", "valor"], "additionalProperties": False,
    "properties": {
        "simbolo": {"type": "string", "minLength": 1, "maxLength": 2, "pattern": r"^[IVXLCDM]+$"},
        "valor": {"type": "integer", "minimum": 1, "maximum": 1000},
    },
}
DESGLOSE = {"type": "array", "minItems": 1, "items": PARTE}
TEXTO = {"type": "string", "minLength": 1}

OPCION_DE_MENU = {
    "type": "object", "required": ["opcion", "accion", "texto"], "additionalProperties": False,
    "properties": {"opcion": {"type": "string", "pattern": r"^[1-4]$"}, "accion": TEXTO, "texto": TEXTO},
}
MENU_OPCIONES = {"type": "array", "minItems": 4, "maxItems": 4, "items": OPCION_DE_MENU}

SALUD = {
    "type": "object", "required": ["servicio", "version", "estado"], "additionalProperties": False,
    "properties": {"servicio": TEXTO, "version": TEXTO, "estado": TEXTO},
}
MENU = {
    "type": "object", "required": ["bienvenida", "opciones"], "additionalProperties": False,
    "properties": {"bienvenida": TEXTO, "opciones": MENU_OPCIONES},
}
OPCION_ELEGIDA = {
    "type": "object", "required": ["opcion", "accion", "menu", "conversiones"],
    "additionalProperties": False,
    "properties": {
        "opcion": {"type": "string", "pattern": r"^[1-4]$"}, "accion": TEXTO,
        "menu": MENU_OPCIONES, "conversiones": CONTADOR,
    },
}
SIMBOLOS = {
    "type": "object", "required": ["simbolos", "sustractivas", "rango"], "additionalProperties": False,
    "properties": {
        "simbolos": {"type": "array", "minItems": 7, "maxItems": 7, "items": PARTE},
        "sustractivas": {"type": "array", "minItems": 6, "maxItems": 6, "items": PARTE},
        "rango": {
            "type": "object", "required": ["minimo", "maximo"], "additionalProperties": False,
            "properties": {"minimo": {"type": "integer"}, "maximo": {"type": "integer"}},
        },
    },
}
ENTERO_A_ROMANO = {
    "type": "object", "additionalProperties": False,
    "required": ["entrada", "entero", "romano", "desglose", "desglose_texto", "conversiones"],
    "properties": {
        "entrada": {"type": ["integer", "string"]},   # se devuelve tal como la envió el cliente
        "entero": ENTERO, "romano": ROMANO, "desglose": DESGLOSE, "desglose_texto": TEXTO,
        "conversiones": {"type": "integer", "minimum": 1},
    },
}
ROMANO_A_ENTERO = {
    "type": "object", "additionalProperties": False,
    "required": ["entrada", "normalizado", "entero", "desglose", "desglose_texto", "conversiones"],
    "properties": {
        "entrada": {"type": "string"}, "normalizado": ROMANO, "entero": ENTERO,
        "desglose": DESGLOSE, "desglose_texto": TEXTO,
        "conversiones": {"type": "integer", "minimum": 1},
    },
}
SESION = {
    "type": "object", "required": ["conversiones"], "additionalProperties": False,
    "properties": {"conversiones": CONTADOR},
}
SALIDA = {
    "type": "object", "required": ["conversiones", "despedida"], "additionalProperties": False,
    "properties": {"conversiones": CONTADOR, "despedida": TEXTO},
}

#: Todo error de la API tiene la misma forma (ver README, «Contrato de la API»).
ERROR = {
    "type": "object", "required": ["ok", "error"], "additionalProperties": False,
    "properties": {
        "ok": {"type": "boolean", "const": False},
        "error": {
            "type": "object", "required": ["codigo", "mensaje", "regla", "detalle"],
            "additionalProperties": False,
            "properties": {
                "codigo": {"type": "string", "pattern": r"^[a-z_]+$"},
                "mensaje": TEXTO,
                "regla": {"type": "string", "pattern": r"^(RF-\d{2}|API)$"},
                "detalle": {"type": "object"},
            },
        },
    },
}


def exito(esquema_de_datos):
    """El sobre de toda respuesta correcta: ``{"ok": true, "datos": {...}}``."""
    return {
        "type": "object", "required": ["ok", "datos"], "additionalProperties": False,
        "properties": {"ok": {"type": "boolean", "const": True}, "datos": esquema_de_datos},
    }
