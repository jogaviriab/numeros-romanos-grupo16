"""Casos de uso de la aplicación Números romanos.

Esta capa junta la lógica de :mod:`romanos.dominio` con el contador de
conversiones de la sesión (RF-16). Tampoco depende de Django: recibe y devuelve
diccionarios simples, de modo que las vistas se limitan a traducir HTTP.
"""

from __future__ import annotations

from . import dominio

#: Clave con la que se guarda el contador dentro de la sesión.
CLAVE_CONVERSIONES = "conversiones"


def _contar(sesion: dict | None) -> int:
    """Suma una conversión realizada con éxito (RF-16).

    Las conversiones que terminan en error **no** se cuentan.
    """
    if sesion is None:
        return 0
    realizadas = int(sesion.get(CLAVE_CONVERSIONES, 0)) + 1
    sesion[CLAVE_CONVERSIONES] = realizadas
    return realizadas


def conversiones_realizadas(sesion: dict | None) -> int:
    if sesion is None:
        return 0
    return int(sesion.get(CLAVE_CONVERSIONES, 0))


def reiniciar_sesion(sesion: dict | None) -> None:
    if sesion is not None:
        sesion[CLAVE_CONVERSIONES] = 0


def convertir_entero_a_romano(valor, sesion: dict | None = None) -> dict:
    """RF-03, RF-04, RF-05 y RF-13."""
    numero = dominio.validar_entero(valor)
    romano = dominio.entero_a_romano(numero)
    partes = dominio.desglose_de_entero(numero)
    return {
        "entrada": valor,
        "entero": numero,
        "romano": romano,
        "desglose": partes,
        "desglose_texto": dominio.texto_desglose(partes),
        "conversiones": _contar(sesion),
    }


def convertir_romano_a_entero(texto, sesion: dict | None = None) -> dict:
    """RF-06 a RF-13."""
    normalizado = dominio.validar_romano(texto)
    numero = dominio.valor_bruto(normalizado)
    partes = dominio.desglose_de_romano(normalizado)
    return {
        "entrada": texto,
        "normalizado": normalizado,
        "entero": numero,
        "desglose": partes,
        "desglose_texto": dominio.texto_desglose(partes),
        "conversiones": _contar(sesion),
    }


def ver_simbolos() -> dict:
    """RF-14. Consultar los símbolos no es una conversión: no suma al contador."""
    return dominio.tabla_simbolos()


def ver_menu() -> dict:
    """RF-01."""
    return {
        "bienvenida": "Bienvenido a la aplicación Números romanos.",
        "opciones": dominio.menu(),
    }


def elegir_opcion(opcion, sesion: dict | None = None) -> dict:
    """RF-02 y RF-15: valida la opción y devuelve el menú para seguir usándolo."""
    elegida = dominio.validar_opcion(opcion)
    accion = next(a for c, a, _ in dominio.OPCIONES_MENU if c == elegida)
    return {
        "opcion": elegida,
        "accion": accion,
        "menu": dominio.menu(),
        "conversiones": conversiones_realizadas(sesion),
    }


def salir(sesion: dict | None = None) -> dict:
    """RF-16: informa cuántas conversiones se hicieron y cierra la sesión."""
    realizadas = conversiones_realizadas(sesion)
    reiniciar_sesion(sesion)
    return {
        "conversiones": realizadas,
        "despedida": f"Se realizaron {realizadas} conversiones en la sesión. ¡Hasta pronto!",
    }
