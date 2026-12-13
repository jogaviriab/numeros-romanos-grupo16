"""Datos de prueba de la API Números romanos.

Se agrupan aquí para que las pruebas sean **dirigidas por datos** y para que el
plan de pruebas (Entregable #1) pueda citar exactamente los mismos valores.

Clasificación usada en el curso (Sesión 07, sección 9):

* **Normal:** valores típicos del uso diario.
* **Límite:** valores en el borde de lo permitido.
* **Negativo:** valores inválidos que se deben rechazar.
* **Error:** valores que deben producir un mensaje de error específico.
"""

# --------------------------------------------------------------------------- #
# Entero -> romano
# --------------------------------------------------------------------------- #

#: (tipo, entrada, romano esperado)
ENTEROS_VALIDOS = [
    ("Límite", 1, "I"),
    ("Límite", 2, "II"),
    ("Límite", 3, "III"),
    ("Límite", 4, "IV"),
    ("Normal", 9, "IX"),
    ("Normal", 14, "XIV"),
    ("Normal", 40, "XL"),
    ("Normal", 49, "XLIX"),
    ("Normal", 90, "XC"),
    ("Normal", 400, "CD"),
    ("Normal", 444, "CDXLIV"),
    ("Normal", 900, "CM"),
    ("Normal", 1990, "MCMXC"),
    ("Normal", 2024, "MMXXIV"),
    ("Normal", 3549, "MMMDXLIX"),
    ("Límite", 3998, "MMMCMXCVIII"),
    ("Límite", 3999, "MMMCMXCIX"),
]

#: (tipo, entrada, código de error esperado)
ENTEROS_INVALIDOS = [
    ("Límite", 0, "fuera_de_rango"),
    ("Límite", -1, "fuera_de_rango"),
    ("Límite", 4000, "fuera_de_rango"),
    ("Negativo", -1990, "fuera_de_rango"),
    ("Negativo", 10000, "fuera_de_rango"),
    ("Error", 12.5, "tipo_invalido"),
    ("Error", 12.0, "tipo_invalido"),
    ("Error", "doce", "tipo_invalido"),
    ("Error", "12a", "tipo_invalido"),
    ("Error", "", "tipo_invalido"),
    ("Error", "  ", "tipo_invalido"),
    ("Error", None, "tipo_invalido"),
    ("Error", True, "tipo_invalido"),
    ("Error", [1, 2], "tipo_invalido"),
]

# --------------------------------------------------------------------------- #
# Romano -> entero
# --------------------------------------------------------------------------- #

#: (tipo, entrada, normalizado esperado, entero esperado)
ROMANOS_VALIDOS = [
    ("Límite", "I", "I", 1),
    ("Límite", "III", "III", 3),
    ("Normal", "IV", "IV", 4),
    ("Normal", "IX", "IX", 9),
    ("Normal", "XIV", "XIV", 14),
    ("Normal", "XL", "XL", 40),
    ("Normal", "XC", "XC", 90),
    ("Normal", "CD", "CD", 400),
    ("Normal", "CM", "CM", 900),
    ("Normal", "MCMXC", "MCMXC", 1990),
    ("Normal", "MMXXIV", "MMXXIV", 2024),
    ("Límite", "MMMCMXCIX", "MMMCMXCIX", 3999),
    # RF-07: la aplicación acepta minúsculas y las normaliza.
    ("Normal", "mcmxc", "MCMXC", 1990),
    ("Normal", "MmXxIv", "MMXXIV", 2024),
    ("Normal", "  xiv  ", "XIV", 14),
]

#: (tipo, entrada, código de error esperado, regla esperada)
ROMANOS_INVALIDOS = [
    ("Error", "", "vacio", "RF-06"),
    ("Error", "   ", "vacio", "RF-06"),
    ("Error", "A", "caracter_desconocido", "RF-08"),
    ("Error", "XY", "caracter_desconocido", "RF-08"),
    ("Error", "X1V", "caracter_desconocido", "RF-08"),
    ("Error", "X V", "caracter_desconocido", "RF-08"),
    ("Negativo", "IIII", "repeticion_excesiva", "RF-09"),
    ("Negativo", "XXXX", "repeticion_excesiva", "RF-09"),
    ("Negativo", "MMMM", "repeticion_excesiva", "RF-09"),
    ("Negativo", "VV", "repeticion_excesiva", "RF-09"),
    ("Negativo", "LL", "repeticion_excesiva", "RF-09"),
    ("Negativo", "DD", "repeticion_excesiva", "RF-09"),
    ("Negativo", "IC", "forma_no_canonica", "RF-12"),
    ("Negativo", "IL", "forma_no_canonica", "RF-12"),
    ("Negativo", "XD", "forma_no_canonica", "RF-12"),
    ("Negativo", "VX", "forma_no_canonica", "RF-12"),
    ("Negativo", "IXI", "forma_no_canonica", "RF-12"),
    ("Negativo", "XCX", "forma_no_canonica", "RF-12"),
    ("Negativo", "MCMC", "forma_no_canonica", "RF-12"),
    ("Negativo", "IIV", "forma_no_canonica", "RF-12"),
]

#: Desgloses esperados (RF-13).
DESGLOSES = [
    (1990, "MCMXC", ["M", "CM", "XC"], "1000 + 900 + 90"),
    (2024, "MMXXIV", ["M", "M", "X", "X", "IV"], "1000 + 1000 + 10 + 10 + 4"),
    (4, "IV", ["IV"], "4"),
    (3999, "MMMCMXCIX", ["M", "M", "M", "CM", "XC", "IX"],
     "1000 + 1000 + 1000 + 900 + 90 + 9"),
]
