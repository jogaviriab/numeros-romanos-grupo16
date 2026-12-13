"""Pruebas unitarias de la lógica de dominio (caja blanca y caja negra).

Técnicas aplicadas:

* **Partición de equivalencia:** clases válidas e inválidas de cada entrada.
* **Análisis de valores límite:** 0, 1, 2, 3998, 3999, 4000 y las longitudes
  de repetición 3/4 (I, X, C, M) y 1/2 (V, L, D).
* **Tabla de decisión:** las seis formas sustractivas frente a las aditivas.
* **Prueba de ida y vuelta (round-trip):** para todo n en 1..3999,
  ``romano_a_entero(entero_a_romano(n)) == n``.

Cada prueba indica en su nombre y en su docstring el requisito (RF) y el caso
de prueba (CP) del plan que verifica.
"""

import unittest

from romanos import datos_prueba as datos
from romanos import dominio
from romanos.dominio import ErrorRomano


class PruebasValidarEntero(unittest.TestCase):
    """RF-04: el entero debe estar entre 1 y 3999, sin decimales ni letras."""

    def test_cp01_acepta_los_enteros_validos(self):
        """CP-01 / RF-04. Partición válida y valores límite 1 y 3999."""
        for tipo, entrada, _ in datos.ENTEROS_VALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                self.assertEqual(dominio.validar_entero(entrada), entrada)

    def test_cp02_acepta_un_entero_escrito_como_texto(self):
        """CP-02 / RF-04. La API recibe JSON; "1990" debe tratarse como 1990."""
        self.assertEqual(dominio.validar_entero("1990"), 1990)
        self.assertEqual(dominio.validar_entero("  7 "), 7)
        self.assertEqual(dominio.validar_entero("+7"), 7)

    def test_cp03_rechaza_los_enteros_invalidos(self):
        """CP-03 / RF-04. Particiones inválidas, límites fuera y datos de error."""
        for tipo, entrada, codigo in datos.ENTEROS_INVALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                with self.assertRaises(ErrorRomano) as capturado:
                    dominio.validar_entero(entrada)
                self.assertEqual(capturado.exception.codigo, codigo)
                self.assertEqual(capturado.exception.regla, "RF-04")

    def test_cp04_valores_limite_del_rango(self):
        """CP-04 / RF-04. 0 y 4000 se rechazan; 1 y 3999 se aceptan."""
        self.assertEqual(dominio.validar_entero(1), 1)
        self.assertEqual(dominio.validar_entero(3999), 3999)
        for fuera in (0, 4000):
            with self.subTest(valor=fuera):
                with self.assertRaises(ErrorRomano) as capturado:
                    dominio.validar_entero(fuera)
                self.assertEqual(capturado.exception.codigo, "fuera_de_rango")

    def test_cp23_un_entero_con_miles_de_digitos_se_rechaza_sin_romper(self):
        """CP-23 / RF-04. Python no convierte cadenas de más de 4300 dígitos."""
        for texto in ("9" * 5000, "-" + "9" * 5000):
            with self.subTest(digitos=len(texto)):
                with self.assertRaises(ErrorRomano) as capturado:
                    dominio.validar_entero(texto)
                self.assertEqual(capturado.exception.codigo, "fuera_de_rango")
                self.assertEqual(capturado.exception.regla, "RF-04")


class PruebasEnteroARomano(unittest.TestCase):
    """RF-05: conversión de mayor a menor con las seis formas sustractivas."""

    def test_cp05_convierte_los_valores_de_la_tabla(self):
        """CP-05 / RF-05."""
        for tipo, entrada, esperado in datos.ENTEROS_VALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                self.assertEqual(dominio.entero_a_romano(entrada), esperado)

    def test_cp06_usa_las_seis_formas_sustractivas(self):
        """CP-06 / RF-05. Tabla de decisión: cada forma sustractiva aparece."""
        for simbolo, valor in dominio.SUSTRACTIVAS:
            with self.subTest(forma=simbolo):
                self.assertEqual(dominio.entero_a_romano(valor), simbolo)

    def test_cp07_nunca_repite_mas_de_lo_permitido(self):
        """CP-07 / RF-09. Ningún resultado viola los límites de repetición."""
        for numero in range(dominio.MINIMO, dominio.MAXIMO + 1):
            romano = dominio.entero_a_romano(numero)
            anterior, seguidas = "", 0
            for caracter in romano:
                seguidas = seguidas + 1 if caracter == anterior else 1
                anterior = caracter
                if seguidas > dominio.REPETICIONES_MAXIMAS[caracter]:
                    self.fail(f"{numero} produjo «{romano}», con exceso de «{caracter}»")

    def test_cp08_escribe_los_simbolos_de_mayor_a_menor(self):
        """CP-08 / RF-05. Los valores del desglose nunca crecen."""
        for numero in (1990, 2024, 3999, 444, 1666):
            with self.subTest(numero=numero):
                valores = [p["valor"] for p in dominio.desglose_de_entero(numero)]
                self.assertEqual(valores, sorted(valores, reverse=True))


class PruebasValidarRomano(unittest.TestCase):
    """RF-07 a RF-12: normalización, caracteres, repeticiones y forma canónica."""

    def test_cp09_acepta_los_romanos_validos(self):
        """CP-09 / RF-07, RF-10."""
        for tipo, entrada, normalizado, entero in datos.ROMANOS_VALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                self.assertEqual(dominio.validar_romano(entrada), normalizado)
                self.assertEqual(dominio.romano_a_entero(entrada), entero)

    def test_cp10_normaliza_a_mayusculas(self):
        """CP-10 / RF-07."""
        self.assertEqual(dominio.normalizar_romano("mcmxc"), "MCMXC")
        self.assertEqual(dominio.normalizar_romano(" MmXxIv "), "MMXXIV")

    def test_cp11_rechaza_los_romanos_invalidos(self):
        """CP-11 / RF-08, RF-09, RF-12. Cada dato exige su código y su regla."""
        for tipo, entrada, codigo, regla in datos.ROMANOS_INVALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                with self.assertRaises(ErrorRomano) as capturado:
                    dominio.validar_romano(entrada)
                self.assertEqual(capturado.exception.codigo, codigo)
                self.assertEqual(capturado.exception.regla, regla)

    def test_cp12_informa_el_caracter_desconocido(self):
        """CP-12 / RF-08. El error debe decir cuál es el carácter."""
        with self.assertRaises(ErrorRomano) as capturado:
            dominio.validar_romano("XQV")
        self.assertEqual(capturado.exception.detalle["caracter"], "Q")
        self.assertEqual(capturado.exception.detalle["posicion"], 2)

    def test_cp13_limite_de_repeticiones_consecutivas(self):
        """CP-13 / RF-09. Valores límite: 3 vs 4 para I/X/C/M y 1 vs 2 para V/L/D."""
        for simbolo in ("I", "X", "C", "M"):
            with self.subTest(simbolo=simbolo, caso="tres veces"):
                dominio._verificar_repeticiones(simbolo * 3)  # no debe lanzar
            with self.subTest(simbolo=simbolo, caso="cuatro veces"):
                with self.assertRaises(ErrorRomano) as capturado:
                    dominio._verificar_repeticiones(simbolo * 4)
                self.assertEqual(capturado.exception.codigo, "repeticion_excesiva")
        for simbolo in ("V", "L", "D"):
            with self.subTest(simbolo=simbolo, caso="una vez"):
                dominio._verificar_repeticiones(simbolo)
            with self.subTest(simbolo=simbolo, caso="dos veces"):
                with self.assertRaises(ErrorRomano):
                    dominio._verificar_repeticiones(simbolo * 2)

    def test_cp14_la_forma_no_canonica_propone_la_correcta(self):
        """CP-14 / RF-11, RF-12."""
        with self.assertRaises(ErrorRomano) as capturado:
            dominio.validar_romano("IC")
        detalle = capturado.exception.detalle
        self.assertEqual(detalle["valor"], 99)
        self.assertEqual(detalle["forma_correcta"], "XCIX")

    def test_cp24_la_i_turca_sin_punto_no_se_convierte_en_i(self):
        """CP-24 / RF-07, RF-08. ``"ı".upper()`` es "I" en Python; aquí no debe serlo."""
        with self.assertRaises(ErrorRomano) as capturado:
            dominio.validar_romano("ı")
        self.assertEqual(capturado.exception.codigo, "caracter_desconocido")
        self.assertEqual(capturado.exception.detalle["caracter"], "ı")
        # Las letras ASCII en minúscula siguen funcionando (RF-07).
        self.assertEqual(dominio.validar_romano("mcmxc"), "MCMXC")


class PruebasDesglose(unittest.TestCase):
    """RF-13: el resultado se muestra con su desglose."""

    def test_cp15_desglose_de_entero_y_de_romano_coinciden(self):
        """CP-15 / RF-13."""
        for numero, romano, simbolos, suma in datos.DESGLOSES:
            with self.subTest(numero=numero):
                desde_entero = dominio.desglose_de_entero(numero)
                desde_romano = dominio.desglose_de_romano(romano)
                self.assertEqual([p["simbolo"] for p in desde_entero], simbolos)
                self.assertEqual(desde_entero, desde_romano)
                self.assertEqual(dominio.texto_desglose(desde_entero), suma)

    def test_cp16_el_desglose_suma_el_valor_original(self):
        """CP-16 / RF-13."""
        for numero in (1, 4, 49, 1990, 2024, 3999):
            with self.subTest(numero=numero):
                partes = dominio.desglose_de_entero(numero)
                self.assertEqual(sum(p["valor"] for p in partes), numero)


class PruebasIdaYVuelta(unittest.TestCase):
    """Propiedad que debe cumplirse en todo el rango permitido."""

    def test_cp17_ida_y_vuelta_en_todo_el_rango(self):
        """CP-17 / RF-05, RF-10, RF-11. 3999 comprobaciones."""
        for numero in range(dominio.MINIMO, dominio.MAXIMO + 1):
            romano = dominio.entero_a_romano(numero)
            if dominio.romano_a_entero(romano) != numero:
                self.fail(f"Falla la ida y vuelta en {numero} («{romano}»)")

    def test_cp18_toda_forma_canonica_se_acepta(self):
        """CP-18 / RF-12. Ninguna salida del propio sistema se rechaza."""
        for numero in range(dominio.MINIMO, dominio.MAXIMO + 1):
            romano = dominio.entero_a_romano(numero)
            try:
                dominio.validar_romano(romano)
            except ErrorRomano as exc:  # pragma: no cover - solo si hay defecto
                self.fail(f"«{romano}» ({numero}) fue rechazado: {exc.codigo}")


class PruebasMenu(unittest.TestCase):
    """RF-01 y RF-02."""

    def test_cp19_el_menu_tiene_las_cuatro_opciones(self):
        """CP-19 / RF-01."""
        acciones = [opcion["accion"] for opcion in dominio.menu()]
        self.assertEqual(
            acciones,
            ["entero_a_romano", "romano_a_entero", "ver_simbolos", "salir"],
        )

    def test_cp20_acepta_las_opciones_validas(self):
        """CP-20 / RF-02."""
        for opcion in ("1", "2", "3", "4"):
            with self.subTest(opcion=opcion):
                self.assertEqual(dominio.validar_opcion(opcion), opcion)
        self.assertEqual(dominio.validar_opcion(1), "1")

    def test_cp21_rechaza_las_opciones_invalidas(self):
        """CP-21 / RF-02. Valores límite 0 y 5, y datos de error."""
        for opcion in ("0", "5", "", "  ", "uno", None, "1.0"):
            with self.subTest(opcion=opcion):
                with self.assertRaises(ErrorRomano) as capturado:
                    dominio.validar_opcion(opcion)
                self.assertEqual(capturado.exception.codigo, "opcion_invalida")
                self.assertEqual(capturado.exception.regla, "RF-02")


class PruebasTablaDeSimbolos(unittest.TestCase):
    """RF-14."""

    def test_cp22_siete_simbolos_y_seis_sustractivas(self):
        """CP-22 / RF-14."""
        tabla = dominio.tabla_simbolos()
        self.assertEqual(len(tabla["simbolos"]), 7)
        self.assertEqual(len(tabla["sustractivas"]), 6)
        self.assertEqual(
            [s["simbolo"] for s in tabla["simbolos"]],
            ["I", "V", "X", "L", "C", "D", "M"],
        )
        self.assertEqual(
            [s["simbolo"] for s in tabla["sustractivas"]],
            ["IV", "IX", "XL", "XC", "CD", "CM"],
        )
        self.assertEqual(tabla["rango"], {"minimo": 1, "maximo": 3999})


if __name__ == "__main__":  # pragma: no cover
    unittest.main(verbosity=2)
