"""Pruebas de la API HTTP con el cliente de pruebas de Django.

Se verifica el **contrato** de cada recurso: método, código de estado, cabeceras,
forma y tipos del JSON (contra un esquema), códigos de error y la regla (RF) que
cada error reporta. Es la lista de comprobación de la guía de la Sesión 10: código
de estado, cabeceras, estructura del cuerpo, valores y efectos en el servidor.

Organización: una clase por requisito o grupo de requisitos, de modo que la
matriz de trazabilidad del plan de pruebas se lea directamente del informe.
"""

import json

from django.test import Client, SimpleTestCase
from django.urls import reverse

from romanos import datos_prueba as datos
from romanos.tests import esquemas

RUTA_ENTERO = "/api/v1/conversiones/entero-a-romano/"
RUTA_ROMANO = "/api/v1/conversiones/romano-a-entero/"


class BaseAPI(SimpleTestCase):
    """Utilidades compartidas por todas las pruebas de la API.

    Se usa ``SimpleTestCase`` porque la aplicación no tiene base de datos: el
    contador de la sesión viaja firmado en una cookie.
    """

    def setUp(self):
        self.cliente = Client()

    # -- ayudas ------------------------------------------------------------ #
    def publicar(self, ruta, cuerpo, tipo="application/json"):
        return self.cliente.post(ruta, data=json.dumps(cuerpo), content_type=tipo)

    def datos_de(self, respuesta, estado=200):
        self.assertEqual(respuesta.status_code, estado)
        self.assertEqual(respuesta["Content-Type"].split(";")[0], "application/json")
        cuerpo = respuesta.json()
        self.assertTrue(cuerpo["ok"], msg=f"Se esperaba éxito y llegó: {cuerpo}")
        return cuerpo["datos"]

    def error_de(self, respuesta, estado=400):
        self.assertEqual(respuesta.status_code, estado)
        self.assertEqual(respuesta["Content-Type"].split(";")[0], "application/json")
        cuerpo = respuesta.json()
        self.assertFalse(cuerpo["ok"], msg=f"Se esperaba error y llegó: {cuerpo}")
        error = cuerpo["error"]
        for campo in ("codigo", "mensaje", "regla", "detalle"):
            self.assertIn(campo, error)
        self.assertTrue(error["mensaje"].strip(), "El mensaje de error no puede estar vacío")
        return error


class PruebasSalud(BaseAPI):
    """Recurso de comprobación."""

    def test_api01_salud_responde(self):
        """API-01. GET /api/v1/salud/ devuelve 200."""
        datos_ = self.datos_de(self.cliente.get("/api/v1/salud/"))
        self.assertEqual(datos_["estado"], "activo")

    def test_api02_rutas_con_nombre(self):
        """API-02. Las rutas están registradas con su nombre."""
        self.assertEqual(reverse("romanos:salud"), "/api/v1/salud/")
        self.assertEqual(reverse("romanos:entero_a_romano"), RUTA_ENTERO)
        self.assertEqual(reverse("romanos:romano_a_entero"), RUTA_ROMANO)


class PruebasMenu(BaseAPI):
    """RF-01, RF-02 y RF-15."""

    def test_api03_el_menu_muestra_bienvenida_y_cuatro_opciones(self):
        """API-03 / RF-01."""
        datos_ = self.datos_de(self.cliente.get("/api/v1/menu/"))
        self.assertIn("Bienvenido", datos_["bienvenida"])
        self.assertEqual(len(datos_["opciones"]), 4)
        self.assertEqual(
            [o["accion"] for o in datos_["opciones"]],
            ["entero_a_romano", "romano_a_entero", "ver_simbolos", "salir"],
        )

    def test_api04_acepta_una_opcion_valida_y_devuelve_el_menu(self):
        """API-04 / RF-02, RF-15. Tras la opción se vuelve al menú principal."""
        datos_ = self.datos_de(self.publicar("/api/v1/menu/", {"opcion": "2"}))
        self.assertEqual(datos_["accion"], "romano_a_entero")
        self.assertEqual(len(datos_["menu"]), 4)

    def test_api05_rechaza_una_opcion_invalida(self):
        """API-05 / RF-02. Error y el menú se vuelve a pedir."""
        for opcion in ("0", "5", "x", ""):
            with self.subTest(opcion=opcion):
                error = self.error_de(self.publicar("/api/v1/menu/", {"opcion": opcion}))
                self.assertEqual(error["codigo"], "opcion_invalida")
                self.assertEqual(error["regla"], "RF-02")
                self.assertEqual(error["detalle"]["opciones"], ["1", "2", "3", "4"])

    def test_api06_exige_el_campo_opcion(self):
        """API-06 / RF-02."""
        error = self.error_de(self.publicar("/api/v1/menu/", {}))
        self.assertEqual(error["codigo"], "campo_faltante")


class PruebasEnteroARomano(BaseAPI):
    """RF-03, RF-04, RF-05 y RF-13."""

    def test_api07_convierte_los_enteros_validos(self):
        """API-07 / RF-03, RF-05. Dirigida por datos: 17 valores normales y límite."""
        for tipo, entrada, esperado in datos.ENTEROS_VALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                datos_ = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": entrada}))
                self.assertEqual(datos_["romano"], esperado)
                self.assertEqual(datos_["entero"], entrada)

    def test_api08_acepta_el_numero_como_texto(self):
        """API-08 / RF-03. Un formulario web envía texto."""
        datos_ = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": "1990"}))
        self.assertEqual(datos_["romano"], "MCMXC")

    def test_api09_rechaza_los_enteros_invalidos(self):
        """API-09 / RF-04. Dirigida por datos: límites fuera, decimales y letras."""
        for tipo, entrada, codigo in datos.ENTEROS_INVALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                error = self.error_de(self.publicar(RUTA_ENTERO, {"numero": entrada}))
                self.assertEqual(error["codigo"], codigo)
                self.assertEqual(error["regla"], "RF-04")

    def test_api10_valores_limite_del_rango(self):
        """API-10 / RF-04. 0 y 4000 fallan; 1 y 3999 pasan."""
        self.assertEqual(self.datos_de(self.publicar(RUTA_ENTERO, {"numero": 1}))["romano"], "I")
        self.assertEqual(
            self.datos_de(self.publicar(RUTA_ENTERO, {"numero": 3999}))["romano"], "MMMCMXCIX"
        )
        for fuera in (0, 4000):
            with self.subTest(valor=fuera):
                error = self.error_de(self.publicar(RUTA_ENTERO, {"numero": fuera}))
                self.assertEqual(error["codigo"], "fuera_de_rango")
                self.assertEqual(error["detalle"]["minimo"], 1)
                self.assertEqual(error["detalle"]["maximo"], 3999)

    def test_api11_el_cero_se_explica_como_regla_romana(self):
        """API-11 / RF-04. El mensaje debe explicar por qué no se acepta el cero."""
        error = self.error_de(self.publicar(RUTA_ENTERO, {"numero": 0}))
        self.assertIn("cero", error["mensaje"].lower())

    def test_api12_devuelve_el_desglose(self):
        """API-12 / RF-13."""
        for numero, romano, simbolos, suma in datos.DESGLOSES:
            with self.subTest(numero=numero):
                datos_ = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": numero}))
                self.assertEqual([p["simbolo"] for p in datos_["desglose"]], simbolos)
                self.assertEqual(datos_["desglose_texto"], suma)

    def test_api13_exige_el_campo_numero(self):
        """API-13 / RF-03."""
        error = self.error_de(self.publicar(RUTA_ENTERO, {"valor": 10}))
        self.assertEqual(error["codigo"], "campo_faltante")
        self.assertEqual(error["detalle"]["campo"], "numero")


class PruebasRomanoAEntero(BaseAPI):
    """RF-06 a RF-13."""

    def test_api14_convierte_los_romanos_validos(self):
        """API-14 / RF-06, RF-07, RF-10."""
        for tipo, entrada, normalizado, entero in datos.ROMANOS_VALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                datos_ = self.datos_de(self.publicar(RUTA_ROMANO, {"romano": entrada}))
                self.assertEqual(datos_["normalizado"], normalizado)
                self.assertEqual(datos_["entero"], entero)

    def test_api15_acepta_minusculas(self):
        """API-15 / RF-07."""
        datos_ = self.datos_de(self.publicar(RUTA_ROMANO, {"romano": "mcmxc"}))
        self.assertEqual(datos_["normalizado"], "MCMXC")
        self.assertEqual(datos_["entero"], 1990)

    def test_api16_rechaza_los_romanos_invalidos(self):
        """API-16 / RF-08, RF-09, RF-12. Dirigida por datos: 20 entradas."""
        for tipo, entrada, codigo, regla in datos.ROMANOS_INVALIDOS:
            with self.subTest(tipo=tipo, entrada=entrada):
                error = self.error_de(self.publicar(RUTA_ROMANO, {"romano": entrada}))
                self.assertEqual(error["codigo"], codigo)
                self.assertEqual(error["regla"], regla)

    def test_api17_indica_el_caracter_desconocido(self):
        """API-17 / RF-08. El mensaje debe señalar el carácter."""
        error = self.error_de(self.publicar(RUTA_ROMANO, {"romano": "XQV"}))
        self.assertEqual(error["codigo"], "caracter_desconocido")
        self.assertEqual(error["detalle"]["caracter"], "Q")
        self.assertIn("Q", error["mensaje"])

    def test_api18_indica_la_repeticion_excesiva(self):
        """API-18 / RF-09."""
        error = self.error_de(self.publicar(RUTA_ROMANO, {"romano": "IIII"}))
        self.assertEqual(error["codigo"], "repeticion_excesiva")
        self.assertEqual(error["detalle"], {"caracter": "I", "repeticiones": 4, "maximo": 3})

    def test_api19_explica_la_forma_no_canonica(self):
        """API-19 / RF-11, RF-12. Se informa la forma correcta."""
        error = self.error_de(self.publicar(RUTA_ROMANO, {"romano": "IC"}))
        self.assertEqual(error["codigo"], "forma_no_canonica")
        self.assertEqual(error["detalle"]["forma_correcta"], "XCIX")

    def test_api20_devuelve_el_desglose_con_formas_sustractivas(self):
        """API-20 / RF-13."""
        datos_ = self.datos_de(self.publicar(RUTA_ROMANO, {"romano": "MCMXC"}))
        self.assertEqual([p["simbolo"] for p in datos_["desglose"]], ["M", "CM", "XC"])
        self.assertEqual(datos_["desglose_texto"], "1000 + 900 + 90")

    def test_api21_exige_el_campo_romano(self):
        """API-21 / RF-06."""
        error = self.error_de(self.publicar(RUTA_ROMANO, {}))
        self.assertEqual(error["codigo"], "campo_faltante")
        self.assertEqual(error["detalle"]["campo"], "romano")


class PruebasVolverAlMenu(BaseAPI):
    """RF-15: después de cada opción se vuelve al menú principal."""

    def test_api37_tras_una_conversion_el_menu_sigue_disponible(self):
        """API-37 / RF-15. Y la sesión conserva lo hecho hasta ahora."""
        self.publicar(RUTA_ENTERO, {"numero": 1990})
        datos_ = self.datos_de(self.cliente.get("/api/v1/menu/"))
        self.assertEqual(len(datos_["opciones"]), 4)
        self.assertEqual(self.datos_de(self.cliente.get("/api/v1/sesion/"))["conversiones"], 1)

    def test_api38_tras_un_error_se_puede_reintentar(self):
        """API-38 / RF-02, RF-04, RF-15. El error no deja la sesión inservible."""
        self.error_de(self.publicar(RUTA_ENTERO, {"numero": 4000}))
        datos_ = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": 3999}))
        self.assertEqual(datos_["romano"], "MMMCMXCIX")
        self.assertEqual(datos_["conversiones"], 1)


class PruebasSimbolos(BaseAPI):
    """RF-14."""

    def test_api22_lista_simbolos_y_formas_sustractivas(self):
        """API-22 / RF-14."""
        datos_ = self.datos_de(self.cliente.get("/api/v1/simbolos/"))
        self.assertEqual(len(datos_["simbolos"]), 7)
        self.assertEqual(len(datos_["sustractivas"]), 6)
        self.assertEqual(datos_["simbolos"][0], {"simbolo": "I", "valor": 1})
        self.assertEqual(datos_["sustractivas"][-1], {"simbolo": "CM", "valor": 900})


class PruebasSesion(BaseAPI):
    """RF-16: cuántas conversiones se hicieron en la sesión."""

    def test_api23_la_sesion_empieza_en_cero(self):
        """API-23 / RF-16."""
        self.assertEqual(self.datos_de(self.cliente.get("/api/v1/sesion/"))["conversiones"], 0)

    def test_api24_cada_conversion_exitosa_suma_una(self):
        """API-24 / RF-16."""
        self.publicar(RUTA_ENTERO, {"numero": 10})
        self.publicar(RUTA_ROMANO, {"romano": "X"})
        self.assertEqual(self.datos_de(self.cliente.get("/api/v1/sesion/"))["conversiones"], 2)

    def test_api25_una_conversion_fallida_no_suma(self):
        """API-25 / RF-16. Un error no es una conversión realizada."""
        self.publicar(RUTA_ENTERO, {"numero": 10})
        self.publicar(RUTA_ENTERO, {"numero": 0})
        self.publicar(RUTA_ROMANO, {"romano": "IIII"})
        self.assertEqual(self.datos_de(self.cliente.get("/api/v1/sesion/"))["conversiones"], 1)

    def test_api26_salir_informa_el_total_y_reinicia(self):
        """API-26 / RF-16."""
        for numero in (1, 2, 3):
            self.publicar(RUTA_ENTERO, {"numero": numero})
        datos_ = self.datos_de(self.cliente.post("/api/v1/sesion/salir/"))
        self.assertEqual(datos_["conversiones"], 3)
        self.assertIn("3 conversiones", datos_["despedida"])
        self.assertEqual(self.datos_de(self.cliente.get("/api/v1/sesion/"))["conversiones"], 0)

    def test_api27_las_sesiones_son_independientes(self):
        """API-27 / RF-16. Dos clientes no comparten el contador."""
        otro = Client()
        self.publicar(RUTA_ENTERO, {"numero": 10})
        self.assertEqual(otro.get("/api/v1/sesion/").json()["datos"]["conversiones"], 0)


class PruebasContratoHTTP(BaseAPI):
    """Robustez del contrato: métodos, tipos de contenido y cuerpos malformados."""

    def test_api28_metodo_no_permitido(self):
        """API-28. GET sobre un recurso de conversión devuelve 405."""
        self.assertEqual(self.cliente.get(RUTA_ENTERO).status_code, 405)
        self.assertEqual(self.cliente.get(RUTA_ROMANO).status_code, 405)
        self.assertEqual(self.cliente.post("/api/v1/simbolos/").status_code, 405)

    def test_api29_tipo_de_contenido_invalido(self):
        """API-29. Un cuerpo que no es JSON devuelve 415."""
        respuesta = self.cliente.post(RUTA_ENTERO, data="numero=10",
                                      content_type="application/x-www-form-urlencoded")
        error = self.error_de(respuesta, estado=415)
        self.assertEqual(error["codigo"], "tipo_de_contenido_invalido")

    def test_api30_json_malformado(self):
        """API-30. Un JSON roto devuelve 400 y no una traza del servidor."""
        respuesta = self.cliente.post(RUTA_ENTERO, data="{numero: 10",
                                      content_type="application/json")
        error = self.error_de(respuesta)
        self.assertEqual(error["codigo"], "json_invalido")

    def test_api31_cuerpo_que_no_es_objeto(self):
        """API-31. Una lista JSON no es una petición válida."""
        respuesta = self.cliente.post(RUTA_ENTERO, data="[1, 2, 3]",
                                      content_type="application/json")
        self.assertEqual(self.error_de(respuesta)["codigo"], "peticion_invalida")

    def test_api32_cuerpo_vacio(self):
        """API-32. Se declara JSON pero no se envía nada."""
        respuesta = self.cliente.generic(
            "POST", RUTA_ENTERO, data="",
            content_type="application/json", CONTENT_TYPE="application/json",
        )
        self.assertEqual(self.error_de(respuesta)["codigo"], "peticion_invalida")

    def test_api33_recurso_inexistente(self):
        """API-33. Una ruta desconocida devuelve 404 en JSON."""
        respuesta = self.cliente.get("/api/v1/no-existe/")
        error = self.error_de(respuesta, estado=404)
        self.assertEqual(error["codigo"], "recurso_no_encontrado")

    def test_api34_ninguna_entrada_invalida_rompe_el_servidor(self):
        """API-34. Objetivo de seguridad: 0 errores no controlados (5xx)."""
        entradas = [
            {"numero": "<script>alert(1)</script>"},
            {"numero": "1; DROP TABLE usuarios"},
            {"numero": "9" * 500},
            {"numero": "9" * 5000},       # más de 4300 dígitos: límite de Python
            {"numero": {"anidado": 1}},
            {"numero": [1, 2, 3]},
        ]
        for cuerpo in entradas:
            with self.subTest(cuerpo=cuerpo):
                respuesta = self.publicar(RUTA_ENTERO, cuerpo)
                self.assertLess(respuesta.status_code, 500)
                self.assertFalse(respuesta.json()["ok"])
        for cuerpo in [{"romano": "<b>X</b>"}, {"romano": "M" * 400}, {"romano": 10}]:
            with self.subTest(cuerpo=cuerpo):
                respuesta = self.publicar(RUTA_ROMANO, cuerpo)
                self.assertLess(respuesta.status_code, 500)
                self.assertFalse(respuesta.json()["ok"])
        # Un número JSON (sin comillas) de miles de dígitos: se envía el texto crudo.
        crudo = '{"numero": ' + "9" * 5000 + "}"
        respuesta = self.cliente.post(RUTA_ENTERO, data=crudo, content_type="application/json")
        self.assertLess(respuesta.status_code, 500)
        self.assertFalse(respuesta.json()["ok"])

    def test_api35_los_acentos_viajan_sin_escapar(self):
        """API-35. El JSON se serializa con ensure_ascii=False."""
        respuesta = self.publicar(RUTA_ROMANO, {"romano": "XQV"})
        self.assertIn("carácter", respuesta.content.decode("utf-8"))


class PruebasInterfazWeb(BaseAPI):
    """La página que consume la API (se automatiza con Selenium aparte)."""

    def test_api36_la_pagina_de_inicio_responde(self):
        """API-36."""
        respuesta = self.cliente.get("/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Números romanos")
        self.assertContains(respuesta, 'id="entrada-entero"')
        self.assertContains(respuesta, 'id="entrada-romano"')

    def test_api39_la_pagina_identifica_al_grupo_y_a_sus_autores(self):
        """API-39. Un entregable sin autores no se puede calificar."""
        respuesta = self.cliente.get("/")
        self.assertContains(respuesta, "Grupo 16")
        self.assertContains(respuesta, "Jorge Humberto Gaviria Botero")
        self.assertContains(respuesta, "Emmanuel Alberto Mejía Arango")


class PruebasContratoDeEsquema(BaseAPI):
    """Módulo 6 de la guía: el contrato completo, validado con un esquema.

    Cada respuesta se compara con el esquema de ``esquemas.py``: tipos de cada
    campo, campos obligatorios, rangos y que no sobren campos inesperados.
    """

    def afirmar_cumple(self, respuesta, esquema):
        errores = esquemas.validar(respuesta.json(), esquema)
        self.assertEqual(errores, [], "La respuesta no cumple el contrato:\n" + "\n".join(errores))

    def test_api40_las_respuestas_correctas_cumplen_su_esquema(self):
        """API-40 / RF-01, RF-03, RF-06, RF-13, RF-14, RF-16. Los siete recursos con éxito."""
        casos = [
            ("GET /salud", self.cliente.get("/api/v1/salud/"), esquemas.SALUD),
            ("GET /menu", self.cliente.get("/api/v1/menu/"), esquemas.MENU),
            ("POST /menu", self.publicar("/api/v1/menu/", {"opcion": "1"}), esquemas.OPCION_ELEGIDA),
            ("GET /simbolos", self.cliente.get("/api/v1/simbolos/"), esquemas.SIMBOLOS),
            ("entero-a-romano", self.publicar(RUTA_ENTERO, {"numero": 1990}), esquemas.ENTERO_A_ROMANO),
            ("romano-a-entero", self.publicar(RUTA_ROMANO, {"romano": "mcmxc"}), esquemas.ROMANO_A_ENTERO),
            ("GET /sesion", self.cliente.get("/api/v1/sesion/"), esquemas.SESION),
            ("POST /sesion/salir", self.cliente.post("/api/v1/sesion/salir/"), esquemas.SALIDA),
        ]
        for nombre, respuesta, esquema in casos:
            with self.subTest(recurso=nombre):
                self.assertEqual(respuesta.status_code, 200)
                self.afirmar_cumple(respuesta, esquemas.exito(esquema))

    def test_api41_los_valores_limite_cumplen_el_esquema(self):
        """API-41 / RF-04, RF-05. 1 y 3999 son los extremos del esquema (minimum/maximum)."""
        for numero in (1, 3999):
            with self.subTest(numero=numero):
                respuesta = self.publicar(RUTA_ENTERO, {"numero": numero})
                self.afirmar_cumple(respuesta, esquemas.exito(esquemas.ENTERO_A_ROMANO))

    def test_api42_todo_error_cumple_el_esquema_de_error(self):
        """API-42 / RF-02, RF-04, RF-08, RF-09, RF-12. Un error de cada tipo, mismo contrato."""
        casos = [
            ("opción inválida", self.publicar("/api/v1/menu/", {"opcion": "9"}), 400),
            ("entero fuera de rango", self.publicar(RUTA_ENTERO, {"numero": 4000}), 400),
            ("entero con letras", self.publicar(RUTA_ENTERO, {"numero": "abc"}), 400),
            ("carácter desconocido", self.publicar(RUTA_ROMANO, {"romano": "XQV"}), 400),
            ("repetición excesiva", self.publicar(RUTA_ROMANO, {"romano": "IIII"}), 400),
            ("forma no canónica", self.publicar(RUTA_ROMANO, {"romano": "IC"}), 400),
            ("campo faltante", self.publicar(RUTA_ENTERO, {}), 400),
            ("JSON roto", self.cliente.post(RUTA_ENTERO, data="{", content_type="application/json"), 400),
            ("número gigante", self.publicar(RUTA_ENTERO, {"numero": "9" * 5000}), 400),
            ("tipo de contenido", self.cliente.post(RUTA_ENTERO, data="x=1",
                                                    content_type="application/x-www-form-urlencoded"), 415),
            ("método no permitido", self.cliente.get(RUTA_ENTERO), 405),
            ("recurso inexistente", self.cliente.get("/api/v1/no-existe/"), 404),
        ]
        for nombre, respuesta, estado in casos:
            with self.subTest(caso=nombre):
                self.assertEqual(respuesta.status_code, estado)
                self.afirmar_cumple(respuesta, esquemas.ERROR)

    def test_api43_el_validador_detecta_un_contrato_roto(self):
        """API-43. Prueba de la prueba: un esquema que no detecta nada no sirve de nada."""
        rota = {"ok": True, "datos": {"entrada": 5, "entero": "5", "romano": "v",
                                      "desglose": [], "conversiones": 1, "id": 999}}
        errores = " | ".join(esquemas.validar(rota, esquemas.exito(esquemas.ENTERO_A_ROMANO)))
        self.assertIn("datos.entero: se esperaba integer", errores)   # tipo: texto en vez de entero
        self.assertIn("datos.romano: 'v' no cumple el patrón", errores)  # minúscula
        self.assertIn("datos.desglose: tiene 0 elementos", errores)      # minItems
        self.assertIn("falta el campo obligatorio 'desglose_texto'", errores)
        self.assertIn("campo no permitido 'id'", errores)
        # True no debe contar como entero.
        self.assertNotEqual(esquemas.validar({"conversiones": True}, esquemas.SESION), [])
        # Y un dato correcto no produce errores.
        correcto = {"conversiones": 0}
        self.assertEqual(esquemas.validar(correcto, esquemas.SESION), [])


class PruebasProtocoloHTTP(BaseAPI):
    """Cabeceras y semántica del protocolo: lo que el cliente puede esperar de HTTP."""

    def test_api44_el_405_informa_los_metodos_permitidos(self):
        """API-44. HTTP exige la cabecera Allow en un 405; el cuerpo sigue el contrato JSON."""
        casos = [
            ("GET", RUTA_ENTERO, "POST"), ("GET", RUTA_ROMANO, "POST"),
            ("POST", "/api/v1/simbolos/", "GET"), ("POST", "/api/v1/salud/", "GET"),
            ("DELETE", "/api/v1/menu/", "GET, POST"), ("PUT", "/api/v1/sesion/", "GET"),
            ("GET", "/api/v1/sesion/salir/", "POST"),
        ]
        for metodo, ruta, permitidos in casos:
            with self.subTest(peticion=f"{metodo} {ruta}"):
                respuesta = self.cliente.generic(metodo, ruta)
                error = self.error_de(respuesta, estado=405)
                self.assertEqual(respuesta["Allow"], permitidos)
                self.assertEqual(error["codigo"], "metodo_no_permitido")
                self.assertEqual(error["detalle"]["metodo"], metodo)

    def test_api45_toda_respuesta_de_error_es_json(self):
        """API-45. 400, 404, 405 y 415 llevan Content-Type application/json, no HTML."""
        respuestas = [
            self.publicar(RUTA_ENTERO, {"numero": 0}),
            self.cliente.get("/api/v1/no-existe/"),
            self.cliente.get(RUTA_ENTERO),
            self.cliente.post(RUTA_ENTERO, data="x", content_type="text/plain"),
        ]
        for respuesta in respuestas:
            with self.subTest(estado=respuesta.status_code):
                self.assertGreaterEqual(respuesta.status_code, 400)
                self.assertEqual(respuesta["Content-Type"].split(";")[0], "application/json")
                self.assertIn(b'"ok": false', respuesta.content)

    def test_api46_los_campos_extra_se_ignoran(self):
        """API-46 / RF-03, RF-06. OWASP API3: un campo no previsto no debe tener efecto."""
        base = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": 10}))
        con_extras = self.datos_de(self.publicar(
            RUTA_ENTERO,
            {"numero": 10, "id": 999, "conversiones": 500, "ok": False, "romano": "ZZ", "admin": True}))
        self.assertEqual(con_extras["romano"], "X")
        self.assertEqual(con_extras["entero"], 10)
        self.assertNotIn("id", con_extras)
        self.assertNotIn("admin", con_extras)
        # El contador no se pudo falsear: ya había una conversión (la de ``base``) y esta es la 2.
        self.assertEqual((base["conversiones"], con_extras["conversiones"]), (1, 2))
        otro = self.datos_de(self.publicar(RUTA_ROMANO, {"romano": "x", "entero": 1, "conversiones": 77}))
        self.assertEqual(otro["entero"], 10)
        self.assertEqual(otro["conversiones"], 3)

    def test_api47_los_tipos_de_los_campos_son_los_documentados(self):
        """API-47 / RF-05, RF-10. El entero es un número JSON, no un texto; el romano, un texto."""
        deseado = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": "1990"}))
        self.assertIs(type(deseado["entero"]), int)        # aunque se envió como texto
        self.assertIs(type(deseado["romano"]), str)
        self.assertIs(type(deseado["conversiones"]), int)
        self.assertIsInstance(deseado["desglose"], list)
        for parte in deseado["desglose"]:
            self.assertIs(type(parte["valor"]), int)
            self.assertIs(type(parte["simbolo"]), str)
        inverso = self.datos_de(self.publicar(RUTA_ROMANO, {"romano": "MCMXC"}))
        self.assertIs(type(inverso["entero"]), int)

    def test_api48_booleanos_y_decimales_no_son_enteros(self):
        """API-48 / RF-04. True no debe aceptarse como 1 ni 7.0 como 7 por accidente de tipos."""
        for valor in (True, False, 7.5, None):
            with self.subTest(valor=valor):
                error = self.error_de(self.publicar(RUTA_ENTERO, {"numero": valor}))
                self.assertEqual(error["regla"], "RF-04")

    def test_api49_repetir_la_misma_conversion_da_el_mismo_resultado(self):
        """API-49 / RF-05, RF-10. Idempotencia: la conversión no depende de cuántas veces se pida."""
        primera = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": 1994}))
        for _ in range(5):
            repetida = self.datos_de(self.publicar(RUTA_ENTERO, {"numero": 1994}))
            for campo in ("entrada", "entero", "romano", "desglose", "desglose_texto"):
                self.assertEqual(repetida[campo], primera[campo], campo)
        # Lo que sí cambia es el contador: cada éxito es una conversión más (RF-16).
        self.assertEqual(repetida["conversiones"], 6)

    def test_api50_las_consultas_no_cambian_el_estado(self):
        """API-50 / RF-01, RF-14, RF-16. Los GET son seguros: repetirlos no altera el contador."""
        self.publicar(RUTA_ENTERO, {"numero": 5})
        for ruta in ("/api/v1/salud/", "/api/v1/menu/", "/api/v1/simbolos/", "/api/v1/sesion/"):
            for _ in range(3):
                self.assertEqual(self.cliente.get(ruta).status_code, 200)
        self.assertEqual(self.datos_de(self.cliente.get("/api/v1/sesion/"))["conversiones"], 1)

    def test_api51_los_errores_no_filtran_detalles_internos(self):
        """API-51. Seguridad: ni trazas de Python ni rutas de archivos en los mensajes de error."""
        respuestas = [
            self.cliente.post(RUTA_ENTERO, data="{", content_type="application/json"),
            self.publicar(RUTA_ENTERO, {"numero": "9" * 5000}),
            self.publicar(RUTA_ROMANO, {"romano": "<script>"}),
            self.cliente.get("/api/v1/no-existe/"),
        ]
        for respuesta in respuestas:
            with self.subTest(estado=respuesta.status_code):
                texto = respuesta.content.decode("utf-8")
                for pista in ("Traceback", "File \"", ".py", "Exception", "django"):
                    self.assertNotIn(pista, texto)

