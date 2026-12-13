"""Lógica de dominio de la aplicación **Números romanos** (Grupo 16).

Este módulo es deliberadamente independiente de Django: no importa nada del
framework. Así la misma lógica se puede probar con pruebas unitarias puras,
usar desde la API HTTP o desde una aplicación de consola.

Reglas implementadas (ver enunciado):

* Siete símbolos: I, V, X, L, C, D, M.
* Seis formas sustractivas: IV, IX, XL, XC, CD, CM.
* Rango permitido: enteros de 1 a 3999 (no existe el cero).
* I, X, C y M se repiten como máximo tres veces seguidas; V, L y D nunca se repiten.
* Un número romano solo se acepta si está en su forma canónica: se calcula su
  valor, se vuelve a escribir en romano y el resultado debe ser idéntico.
"""

from __future__ import annotations

import re

# --------------------------------------------------------------------------- #
# Constantes del dominio
# --------------------------------------------------------------------------- #

MINIMO = 1
MAXIMO = 3999

#: Los siete símbolos del sistema romano, de menor a mayor valor (RF-14).
SIMBOLOS = (
    ("I", 1),
    ("V", 5),
    ("X", 10),
    ("L", 50),
    ("C", 100),
    ("D", 500),
    ("M", 1000),
)
VALOR_SIMBOLO = dict(SIMBOLOS)

#: Las seis formas sustractivas válidas, de menor a mayor valor (RF-14).
SUSTRACTIVAS = (
    ("IV", 4),
    ("IX", 9),
    ("XL", 40),
    ("XC", 90),
    ("CD", 400),
    ("CM", 900),
)
VALOR_SUSTRACTIVA = dict(SUSTRACTIVAS)

#: Tabla de conversión usada de mayor a menor valor (RF-05).
TABLA_CONVERSION = (
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
)

#: Cuántas veces seguidas puede aparecer cada símbolo (RF-09).
REPETICIONES_MAXIMAS = {"I": 3, "X": 3, "C": 3, "M": 3, "V": 1, "L": 1, "D": 1}

#: Opciones del menú principal (RF-01).
OPCIONES_MENU = (
    ("1", "entero_a_romano", "Convertir de entero a romano"),
    ("2", "romano_a_entero", "Convertir de romano a entero"),
    ("3", "ver_simbolos", "Ver los símbolos"),
    ("4", "salir", "Salir"),
)

_ENTERO_EN_TEXTO = re.compile(r"^[+-]?\d+$")


# --------------------------------------------------------------------------- #
# Error de dominio
# --------------------------------------------------------------------------- #

class ErrorRomano(ValueError):
    """Error de validación del dominio.

    Lleva un ``codigo`` estable (pensado para que las pruebas no dependan del
    texto del mensaje), el ``mensaje`` para la persona usuaria y la ``regla``
    (requisito funcional) que no se cumplió.
    """

    def __init__(self, codigo: str, mensaje: str, regla: str, detalle: dict | None = None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.regla = regla
        self.detalle = detalle or {}

    def como_diccionario(self) -> dict:
        return {
            "codigo": self.codigo,
            "mensaje": self.mensaje,
            "regla": self.regla,
            "detalle": self.detalle,
        }

    def __repr__(self) -> str:  # pragma: no cover - solo para depurar
        return f"ErrorRomano(codigo={self.codigo!r}, regla={self.regla!r})"


# --------------------------------------------------------------------------- #
# Conversión de entero a romano
# --------------------------------------------------------------------------- #

def validar_entero(valor) -> int:
    """Valida la entrada de la opción «entero a romano» (RF-04).

    Acepta un ``int`` o una cadena que represente un entero. Rechaza booleanos,
    decimales, letras y cualquier valor fuera del rango 1..3999.

    :raises ErrorRomano: con código ``tipo_invalido`` o ``fuera_de_rango``.
    """
    if isinstance(valor, bool):
        raise ErrorRomano(
            "tipo_invalido",
            "El valor debe ser un número entero, no un booleano.",
            "RF-04",
            {"recibido": repr(valor)},
        )

    if isinstance(valor, int):
        numero = valor
    elif isinstance(valor, float):
        raise ErrorRomano(
            "tipo_invalido",
            "El número no puede tener decimales.",
            "RF-04",
            {"recibido": repr(valor)},
        )
    elif isinstance(valor, str):
        texto = valor.strip()
        if not texto:
            raise ErrorRomano(
                "tipo_invalido",
                "Debe escribir un número entero entre 1 y 3999.",
                "RF-04",
                {"recibido": ""},
            )
        if not _ENTERO_EN_TEXTO.match(texto):
            raise ErrorRomano(
                "tipo_invalido",
                "El número no puede tener decimales ni letras.",
                "RF-04",
                {"recibido": texto},
            )
        try:
            numero = int(texto)
        except ValueError:
            # Python se niega a convertir cadenas de más de 4300 dígitos. Un entero
            # así de grande es, sin discusión, mayor que 3999.
            raise ErrorRomano(
                "fuera_de_rango",
                f"El número debe estar entre {MINIMO} y {MAXIMO}. "
                "El valor escrito tiene demasiados dígitos.",
                "RF-04",
                {"digitos": len(texto), "minimo": MINIMO, "maximo": MAXIMO},
            ) from None
    else:
        raise ErrorRomano(
            "tipo_invalido",
            "El valor debe ser un número entero entre 1 y 3999.",
            "RF-04",
            {"recibido": repr(valor)},
        )

    if numero < MINIMO or numero > MAXIMO:
        raise ErrorRomano(
            "fuera_de_rango",
            f"El número debe estar entre {MINIMO} y {MAXIMO}. "
            "Los romanos no tenían un símbolo para el cero.",
            "RF-04",
            {"recibido": numero, "minimo": MINIMO, "maximo": MAXIMO},
        )
    return numero


def entero_a_romano(numero: int) -> str:
    """Convierte un entero ya validado a número romano (RF-05)."""
    restante = numero
    salida = []
    for valor, simbolo in TABLA_CONVERSION:
        while restante >= valor:
            salida.append(simbolo)
            restante -= valor
    return "".join(salida)


def desglose_de_entero(numero: int) -> list[dict]:
    """Desglosa un entero en las piezas romanas que lo componen (RF-13)."""
    restante = numero
    partes = []
    for valor, simbolo in TABLA_CONVERSION:
        while restante >= valor:
            partes.append({"simbolo": simbolo, "valor": valor})
            restante -= valor
    return partes


# --------------------------------------------------------------------------- #
# Conversión de romano a entero
# --------------------------------------------------------------------------- #

def normalizar_romano(texto: str) -> str:
    """Pasa el número romano a mayúsculas y quita espacios sobrantes (RF-07).

    Solo se convierten a mayúscula las letras ASCII. ``str.upper()`` también
    transforma letras de otros alfabetos y una de ellas, la «ı» (i turca sin
    punto), pasaría a ser una «I» válida aunque el enunciado rechaza «cualquier
    otro carácter».
    """
    if not isinstance(texto, str):
        raise ErrorRomano(
            "tipo_invalido",
            "El número romano debe escribirse como texto.",
            "RF-06",
            {"recibido": repr(texto)},
        )
    return "".join(c.upper() if c.isascii() else c for c in texto.strip())


def _verificar_caracteres(texto: str) -> None:
    """RF-08: ningún carácter distinto de I, V, X, L, C, D y M."""
    for posicion, caracter in enumerate(texto, start=1):
        if caracter not in VALOR_SIMBOLO:
            raise ErrorRomano(
                "caracter_desconocido",
                f"El carácter «{caracter}» no es un símbolo romano. "
                "Solo se permiten I, V, X, L, C, D y M.",
                "RF-08",
                {"caracter": caracter, "posicion": posicion},
            )


def _verificar_repeticiones(texto: str) -> None:
    """RF-09: I, X, C y M hasta tres veces seguidas; V, L y D nunca se repiten."""
    anterior = ""
    seguidas = 0
    for caracter in texto:
        seguidas = seguidas + 1 if caracter == anterior else 1
        anterior = caracter
        maximo = REPETICIONES_MAXIMAS[caracter]
        if seguidas > maximo:
            if maximo == 1:
                mensaje = f"El símbolo «{caracter}» nunca se repite."
            else:
                mensaje = f"El símbolo «{caracter}» no puede repetirse más de {maximo} veces seguidas."
            raise ErrorRomano(
                "repeticion_excesiva",
                mensaje,
                "RF-09",
                {"caracter": caracter, "repeticiones": seguidas, "maximo": maximo},
            )


def valor_bruto(texto: str) -> int:
    """RF-10: suma el valor de cada símbolo y lo resta si le sigue uno mayor."""
    total = 0
    for indice, caracter in enumerate(texto):
        valor = VALOR_SIMBOLO[caracter]
        siguiente = texto[indice + 1] if indice + 1 < len(texto) else None
        if siguiente is not None and VALOR_SIMBOLO[siguiente] > valor:
            total -= valor
        else:
            total += valor
    return total


def validar_romano(texto: str) -> str:
    """Valida un número romano completo y devuelve su forma normalizada.

    Aplica, en orden, RF-07 (mayúsculas), RF-08 (carácter desconocido),
    RF-09 (repetición excesiva), RF-10 (valor) y RF-11/RF-12 (forma canónica).

    :raises ErrorRomano: con el código de la primera regla que no se cumple.
    """
    normalizado = normalizar_romano(texto)
    if not normalizado:
        raise ErrorRomano(
            "vacio",
            "Debe escribir un número romano.",
            "RF-06",
            {"recibido": ""},
        )

    _verificar_caracteres(normalizado)
    _verificar_repeticiones(normalizado)

    valor = valor_bruto(normalizado)
    if valor < MINIMO or valor > MAXIMO:
        raise ErrorRomano(
            "fuera_de_rango",
            f"El valor del número romano debe estar entre {MINIMO} y {MAXIMO}.",
            "RF-04",
            {"valor": valor, "minimo": MINIMO, "maximo": MAXIMO},
        )

    # RF-11: se vuelve a escribir en romano y se compara con lo que escribió
    # la persona usuaria. RF-12: si hay diferencia, no está en su forma correcta.
    reescrito = entero_a_romano(valor)
    if reescrito != normalizado:
        raise ErrorRomano(
            "forma_no_canonica",
            f"«{normalizado}» no está escrito en su forma correcta. "
            f"El valor {valor} se escribe «{reescrito}».",
            "RF-12",
            {"recibido": normalizado, "valor": valor, "forma_correcta": reescrito},
        )
    return normalizado


def romano_a_entero(texto: str) -> int:
    """Convierte un número romano a entero, validándolo antes."""
    return valor_bruto(validar_romano(texto))


def desglose_de_romano(texto: str) -> list[dict]:
    """Desglosa un número romano canónico en símbolos y formas sustractivas (RF-13)."""
    partes = []
    indice = 0
    while indice < len(texto):
        pareja = texto[indice:indice + 2]
        if len(pareja) == 2 and pareja in VALOR_SUSTRACTIVA:
            partes.append({"simbolo": pareja, "valor": VALOR_SUSTRACTIVA[pareja]})
            indice += 2
        else:
            caracter = texto[indice]
            partes.append({"simbolo": caracter, "valor": VALOR_SIMBOLO[caracter]})
            indice += 1
    return partes


# --------------------------------------------------------------------------- #
# Presentación
# --------------------------------------------------------------------------- #

def texto_desglose(partes: list[dict]) -> str:
    """Convierte un desglose en una suma legible: ``1000 + 900 + 90``."""
    return " + ".join(str(parte["valor"]) for parte in partes)


def tabla_simbolos() -> dict:
    """RF-14: los siete símbolos y las seis formas sustractivas con su valor."""
    return {
        "simbolos": [{"simbolo": s, "valor": v} for s, v in SIMBOLOS],
        "sustractivas": [{"simbolo": s, "valor": v} for s, v in SUSTRACTIVAS],
        "rango": {"minimo": MINIMO, "maximo": MAXIMO},
    }


def menu() -> list[dict]:
    """RF-01: las opciones del menú principal."""
    return [
        {"opcion": opcion, "accion": accion, "texto": texto}
        for opcion, accion, texto in OPCIONES_MENU
    ]


def validar_opcion(opcion) -> str:
    """RF-02: rechaza cualquier valor que no sea una opción del menú."""
    texto = str(opcion).strip() if opcion is not None else ""
    validas = [codigo for codigo, _, _ in OPCIONES_MENU]
    if texto not in validas:
        raise ErrorRomano(
            "opcion_invalida",
            f"«{texto}» no es una opción del menú. Elija una de: {', '.join(validas)}.",
            "RF-02",
            {"recibido": texto, "opciones": validas},
        )
    return texto
