"""Pruebas de la API por HTTP real: un servidor de verdad y un cliente de verdad.

La guía de la Sesión 10 insiste en probar la API como la vería un cliente
externo: ``urllib`` en el cliente, un servidor escuchando en un puerto y bytes
viajando por una conexión. Las demás pruebas de la API usan el cliente de Django,
que llama a las vistas directamente y no pasa por la red; aquí se comprueba lo que
ese atajo no puede ver (cabeceras tal como salen del servidor, conexión, cookies).

No necesitan navegador: se ejecutan siempre.
"""

import json
import urllib.error
import urllib.request

from django.test import LiveServerTestCase, tag

from romanos.tests import esquemas


@tag("http")
class PruebasHTTPReal(LiveServerTestCase):
    """Cada prueba levanta (una vez) el servidor de pruebas de Django en un puerto libre."""

    # El proyecto no usa base de datos (DATABASES = {}).
    databases = set()
    # Se escucha en 127.0.0.1 y no en "localhost": en Windows, urllib prueba primero
    # IPv6 (::1), el servidor no escucha ahí y cada petición pierde segundos.
    host = "127.0.0.1"

    # -- cliente mínimo con urllib ------------------------------------------ #
    def llamar(self, metodo, ruta, cuerpo=None, cabeceras=None):
        """Devuelve ``(estado, cabeceras, cuerpo_json)``; los 4xx no lanzan excepción."""
        datos = None
        cabeceras = dict(cabeceras or {})
        if cuerpo is not None:
            datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode("utf-8")
            cabeceras.setdefault("Content-Type", "application/json")
        peticion = urllib.request.Request(self.live_server_url + ruta, data=datos,
                                          method=metodo, headers=cabeceras)
        try:
            with urllib.request.urlopen(peticion, timeout=10) as respuesta:
                estado, encabezados, crudo = respuesta.status, respuesta.headers, respuesta.read()
        except urllib.error.HTTPError as exc:
            estado, encabezados, crudo = exc.code, exc.headers, exc.read()
        return estado, encabezados, json.loads(crudo.decode("utf-8"))

    # -- pruebas ------------------------------------------------------------ #
    def test_http01_el_servicio_responde_por_la_red(self):
        """HTTP-01. GET /salud/ por un socket real: estado, cabecera y cuerpo."""
        estado, cabeceras, cuerpo = self.llamar("GET", "/api/v1/salud/")
        self.assertEqual(estado, 200)
        self.assertEqual(cabeceras.get_content_type(), "application/json")
        self.assertEqual(esquemas.validar(cuerpo, esquemas.exito(esquemas.SALUD)), [])

    def test_http02_conversion_de_ida_y_vuelta_por_http(self):
        """HTTP-02 / RF-05, RF-10. 1994 → MCMXCIV → 1994, dos peticiones reales."""
        estado, _, ida = self.llamar("POST", "/api/v1/conversiones/entero-a-romano/", {"numero": 1994})
        self.assertEqual((estado, ida["datos"]["romano"]), (200, "MCMXCIV"))
        estado, _, vuelta = self.llamar("POST", "/api/v1/conversiones/romano-a-entero/",
                                        {"romano": ida["datos"]["romano"]})
        self.assertEqual((estado, vuelta["datos"]["entero"]), (200, 1994))

    def test_http03_los_errores_viajan_con_su_codigo_de_estado(self):
        """HTTP-03 / RF-04, RF-09. 400, 404, 405 y 415 llegan al cliente como tales."""
        casos = [
            ("POST", "/api/v1/conversiones/entero-a-romano/", {"numero": 4000}, None, 400),
            ("POST", "/api/v1/conversiones/romano-a-entero/", {"romano": "IIII"}, None, 400),
            ("GET", "/api/v1/no-existe/", None, None, 404),
            ("GET", "/api/v1/conversiones/entero-a-romano/", None, None, 405),
            ("POST", "/api/v1/conversiones/entero-a-romano/", b"numero=10",
             {"Content-Type": "application/x-www-form-urlencoded"}, 415),
        ]
        for metodo, ruta, cuerpo, cabeceras, esperado in casos:
            with self.subTest(peticion=f"{metodo} {ruta}", esperado=esperado):
                estado, encabezados, json_ = self.llamar(metodo, ruta, cuerpo, cabeceras)
                self.assertEqual(estado, esperado)
                self.assertEqual(encabezados.get_content_type(), "application/json")
                self.assertEqual(esquemas.validar(json_, esquemas.ERROR), [])

    def test_http04_el_405_trae_la_cabecera_allow_por_la_red(self):
        """HTTP-04. La cabecera Allow sale realmente del servidor, no solo del objeto de respuesta."""
        estado, cabeceras, _ = self.llamar("DELETE", "/api/v1/menu/")
        self.assertEqual(estado, 405)
        self.assertEqual(cabeceras["Allow"], "GET, POST")

    def test_http05_un_numero_gigante_no_tumba_el_servidor(self):
        """HTTP-05 / RF-04. Tras la entrada hostil el servicio sigue respondiendo (sin 5xx)."""
        crudo = ('{"numero": ' + "9" * 5000 + "}").encode("utf-8")
        estado, _, cuerpo = self.llamar("POST", "/api/v1/conversiones/entero-a-romano/", crudo)
        self.assertEqual(estado, 400)
        self.assertFalse(cuerpo["ok"])
        estado, _, _ = self.llamar("GET", "/api/v1/salud/")
        self.assertEqual(estado, 200)

    def test_http06_la_sesion_viaja_en_una_cookie_firmada(self):
        """HTTP-06 / RF-16. La cookie de sesión sale con HttpOnly y la sesión de otro cliente es otra."""
        peticion = urllib.request.Request(
            self.live_server_url + "/api/v1/conversiones/entero-a-romano/",
            data=json.dumps({"numero": 7}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(peticion, timeout=10) as respuesta:
            cookies = respuesta.headers.get_all("Set-Cookie") or []
        self.assertTrue(cookies, "La API debería entregar una cookie de sesión")
        self.assertIn("httponly", cookies[0].lower())
        # Sin enviar la cookie de vuelta, el contador de otro cliente empieza de cero.
        _, _, sesion = self.llamar("GET", "/api/v1/sesion/")
        self.assertEqual(sesion["datos"]["conversiones"], 0)
