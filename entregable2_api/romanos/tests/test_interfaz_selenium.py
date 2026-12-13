"""Pruebas de la interfaz web con Selenium (Sesión 07: arquitectura de Selenium).

Es un nivel adicional a las pruebas de API de la guía de la Sesión 10 (ver
``test_api.py`` y ``test_http_real.py``): comprueba que la página que consume la
API funciona en un navegador real. Se aplican tres ideas:

1. **LiveServerTestCase**: Django levanta un servidor real para que el navegador
   lo visite, en lugar de usar el cliente de pruebas.
2. **Esperas explícitas** (``WebDriverWait``): la página pide los datos a la API
   con ``fetch``, así que el resultado llega *después* del clic. Nunca se usa
   ``sleep``; se espera a que un atributo del DOM cambie de valor.
3. **Page Object**: los localizadores viven en una sola clase
   (:class:`PaginaRomanos`). Si cambia el HTML, se corrige en un solo lugar.

La página reproduce el flujo de la aplicación de consola: menú principal,
elección de una opción, pantalla de la opción y regreso al menú. Las pruebas
recorren ese flujo igual que lo haría una persona.

Estas pruebas se **omiten automáticamente** si Selenium o Chrome no están
disponibles, para que la suite siga siendo ejecutable en cualquier equipo::

    pip install "selenium>=4.6"
    python manage.py test romanos.tests.test_interfaz_selenium
"""

import unittest

from django.test import LiveServerTestCase, tag

try:
    from selenium import webdriver
    from selenium.common.exceptions import WebDriverException
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait
    SELENIUM_DISPONIBLE = True
except ImportError:  # pragma: no cover - depende del entorno
    SELENIUM_DISPONIBLE = False

    class By:  # type: ignore[no-redef]
        """Sustituto mínimo para que el módulo se pueda importar sin Selenium."""

        ID = "id"
        CSS_SELECTOR = "css selector"

    class WebDriverException(Exception):  # type: ignore[no-redef]
        pass


# --------------------------------------------------------------------------- #
# Page Object
# --------------------------------------------------------------------------- #

class PaginaRomanos:
    """La página de inicio: sus localizadores y sus acciones."""

    APP = (By.ID, "app")
    BIENVENIDA = (By.ID, "bienvenida")
    OPCIONES = (By.CSS_SELECTOR, "#opciones button")
    ENTRADA_OPCION = (By.ID, "entrada-opcion")
    BOTON_OPCION = (By.ID, "boton-opcion")
    ERROR_OPCION = (By.ID, "error-opcion")
    BOTON_VOLVER = (By.ID, "boton-volver")

    ENTRADA_ENTERO = (By.ID, "entrada-entero")
    BOTON_ENTERO = (By.ID, "boton-entero")
    RESULTADO_ENTERO = (By.ID, "resultado-entero")
    DESGLOSE_ENTERO = (By.ID, "desglose-entero")
    REGLA_ENTERO = (By.ID, "regla-entero")

    ENTRADA_ROMANO = (By.ID, "entrada-romano")
    BOTON_ROMANO = (By.ID, "boton-romano")
    RESULTADO_ROMANO = (By.ID, "resultado-romano")
    DESGLOSE_ROMANO = (By.ID, "desglose-romano")
    REGLA_ROMANO = (By.ID, "regla-romano")

    TABLA_SIMBOLOS = (By.ID, "simbolos")
    CONTADOR = (By.ID, "contador-conversiones")
    CONTADOR_LINEA = (By.ID, "contador-linea")
    DESPEDIDA = (By.ID, "despedida")
    EMPEZAR_DE_NUEVO = (By.ID, "empezar-de-nuevo")

    def __init__(self, driver, url_base, espera=10):
        self.driver = driver
        self.url_base = url_base
        self.espera = WebDriverWait(driver, espera)

    # -- navegación -------------------------------------------------------- #
    def abrir(self):
        self.driver.get(self.url_base + "/")
        # La página se arma pidiendo el menú a la API: esperamos a que termine.
        self.espera.until(
            lambda d: d.find_element(*self.APP).get_attribute("data-listo") == "si"
        )
        return self

    def pantalla(self):
        return self.driver.find_element(*self.APP).get_attribute("data-pantalla")

    def esperar_pantalla(self, nombre):
        self.espera.until(lambda d: self.pantalla() == nombre)
        return self

    def opciones_del_menu(self):
        return [b.text for b in self.driver.find_elements(*self.OPCIONES)]

    def bienvenida(self):
        return self.driver.find_element(*self.BIENVENIDA).text

    def elegir_con_boton(self, numero):
        self.driver.find_element(By.ID, f"boton-opcion-{numero}").click()
        return self

    def elegir_escribiendo(self, texto):
        self._escribir(self.ENTRADA_OPCION, texto)
        self.driver.find_element(*self.BOTON_OPCION).click()
        return self

    def error_de_opcion(self):
        self.espera.until(
            lambda d: d.find_element(*self.ERROR_OPCION).get_attribute("data-estado") == "error"
        )
        return self.driver.find_element(*self.ERROR_OPCION).text

    def volver_al_menu(self):
        self.driver.find_element(*self.BOTON_VOLVER).click()
        return self.esperar_pantalla("menu")

    # -- conversiones ------------------------------------------------------ #
    def _escribir(self, localizador, texto):
        campo = self.driver.find_element(*localizador)
        campo.clear()
        campo.send_keys(texto)

    def _esperar_estado(self, localizador, estado):
        """Espera a que ``data-estado`` del resultado cambie: sin ``sleep``."""
        self.espera.until(
            lambda d: d.find_element(*localizador).get_attribute("data-estado") == estado
        )
        return self.driver.find_element(*localizador)

    def convertir_entero(self, valor):
        self._escribir(self.ENTRADA_ENTERO, valor)
        self.driver.find_element(*self.BOTON_ENTERO).click()
        return self

    def convertir_romano(self, valor):
        self._escribir(self.ENTRADA_ROMANO, valor)
        self.driver.find_element(*self.BOTON_ROMANO).click()
        return self

    def resultado_entero(self):
        return self._esperar_estado(self.RESULTADO_ENTERO, "ok").text

    def error_entero(self):
        return self._esperar_estado(self.RESULTADO_ENTERO, "error").text

    def regla_incumplida_entero(self):
        self._esperar_estado(self.RESULTADO_ENTERO, "error")
        return self.driver.find_element(*self.RESULTADO_ENTERO).get_attribute("data-regla")

    def resultado_romano(self):
        return self._esperar_estado(self.RESULTADO_ROMANO, "ok").text

    def error_romano(self):
        return self._esperar_estado(self.RESULTADO_ROMANO, "error").text

    def regla_incumplida_romano(self):
        self._esperar_estado(self.RESULTADO_ROMANO, "error")
        return self.driver.find_element(*self.RESULTADO_ROMANO).get_attribute("data-regla")

    def desglose_entero(self):
        return self.driver.find_element(*self.DESGLOSE_ENTERO).text

    def desglose_romano(self):
        return self.driver.find_element(*self.DESGLOSE_ROMANO).text

    # -- símbolos y sesión ------------------------------------------------- #
    def filas_de_simbolos(self):
        tabla = self.espera.until(EC.presence_of_element_located(self.TABLA_SIMBOLOS))
        return [fila.text for fila in tabla.find_elements(By.CSS_SELECTOR, "tbody tr")]

    def contador(self):
        return int(self.driver.find_element(*self.CONTADOR).text)

    def contador_visible(self):
        return self.driver.find_element(*self.CONTADOR_LINEA).is_displayed()

    def esperar_contador(self, valor):
        self.espera.until(lambda d: d.find_element(*self.CONTADOR).text == str(valor))
        return self.contador()

    def despedida(self):
        self.espera.until(lambda d: d.find_element(*self.DESPEDIDA).text != "")
        return self.driver.find_element(*self.DESPEDIDA).text

    def empezar_de_nuevo(self):
        self.driver.find_element(*self.EMPEZAR_DE_NUEVO).click()
        self.espera.until(
            lambda d: d.find_element(*self.APP).get_attribute("data-listo") == "si"
        )
        return self.esperar_pantalla("menu")


# --------------------------------------------------------------------------- #
# Pruebas
# --------------------------------------------------------------------------- #

def _crear_driver():
    opciones = webdriver.ChromeOptions()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_argument("--window-size=1280,900")
    return webdriver.Chrome(options=opciones)


@tag("selenium")
@unittest.skipUnless(SELENIUM_DISPONIBLE, "Selenium no está instalado")
class PruebasInterfazWeb(LiveServerTestCase):
    """Pruebas de extremo a extremo sobre un navegador real."""

    #: La aplicación no usa base de datos (la sesión va firmada en una cookie).
    #: Sin esto, LiveServerTestCase intenta vaciar la base «default» al terminar
    #: cada prueba y falla con ImproperlyConfigured, porque DATABASES está vacío.
    databases = set()

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        try:
            cls.driver = _crear_driver()
        except WebDriverException as exc:  # pragma: no cover - depende del entorno
            super().tearDownClass()
            raise unittest.SkipTest(f"No se pudo abrir Chrome: {exc}")

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "driver", None):
            cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        self.driver.delete_all_cookies()      # cada prueba empieza con sesión limpia
        self.pagina = PaginaRomanos(self.driver, self.live_server_url).abrir()

    # ------------------------------------------------------------ menú ---- #
    def test_ui01_muestra_la_bienvenida_y_las_cuatro_opciones(self):
        """UI-01 / RF-01."""
        self.assertIn("Bienvenido", self.pagina.bienvenida())
        opciones = self.pagina.opciones_del_menu()
        self.assertEqual(len(opciones), 4)
        self.assertTrue(opciones[0].startswith("1)"))
        self.assertIn("Salir", opciones[3])

    def test_ui02_rechaza_una_opcion_que_no_existe(self):
        """UI-02 / RF-02. Se muestra el error y se sigue en el menú."""
        self.pagina.elegir_escribiendo("9")
        self.assertIn("no es una opción", self.pagina.error_de_opcion())
        self.assertEqual(self.pagina.pantalla(), "menu")

    def test_ui03_vuelve_al_menu_despues_de_cada_opcion(self):
        """UI-03 / RF-15."""
        for numero, pantalla in [("1", "entero_a_romano"),
                                 ("2", "romano_a_entero"),
                                 ("3", "ver_simbolos")]:
            with self.subTest(opcion=numero):
                self.pagina.elegir_con_boton(numero).esperar_pantalla(pantalla)
                self.pagina.volver_al_menu()
                self.assertEqual(self.pagina.pantalla(), "menu")

    # -------------------------------------------------- entero a romano --- #
    def test_ui04_convierte_un_entero_y_muestra_el_desglose(self):
        """UI-04 / RF-05, RF-13."""
        self.pagina.elegir_con_boton("1").esperar_pantalla("entero_a_romano")
        self.pagina.convertir_entero("1990")
        self.assertEqual(self.pagina.resultado_entero(), "MCMXC")
        self.assertIn("1000 + 900 + 90", self.pagina.desglose_entero())

    def test_ui05_muestra_el_error_de_rango_y_su_regla(self):
        """UI-05 / RF-04."""
        self.pagina.elegir_con_boton("1").esperar_pantalla("entero_a_romano")
        self.pagina.convertir_entero("0")
        self.assertIn("cero", self.pagina.error_entero().lower())
        self.assertEqual(self.pagina.regla_incumplida_entero(), "RF-04")

    # -------------------------------------------------- romano a entero --- #
    def test_ui06_convierte_un_romano_escrito_en_minusculas(self):
        """UI-06 / RF-07, RF-10."""
        self.pagina.elegir_con_boton("2").esperar_pantalla("romano_a_entero")
        self.pagina.convertir_romano("mcmxc")
        self.assertEqual(self.pagina.resultado_romano(), "1990")
        self.assertIn("1000 + 900 + 90", self.pagina.desglose_romano())

    def test_ui07_muestra_el_error_de_repeticion_excesiva(self):
        """UI-07 / RF-09."""
        self.pagina.elegir_escribiendo("2")
        self.pagina.esperar_pantalla("romano_a_entero")
        self.pagina.convertir_romano("IIII")
        self.assertIn("repetirse", self.pagina.error_romano())
        self.assertEqual(self.pagina.regla_incumplida_romano(), "RF-09")

    def test_ui08_explica_la_forma_no_canonica(self):
        """UI-08 / RF-11, RF-12."""
        self.pagina.elegir_con_boton("2").esperar_pantalla("romano_a_entero")
        self.pagina.convertir_romano("IC")
        self.assertIn("XCIX", self.pagina.error_romano())
        self.assertEqual(self.pagina.regla_incumplida_romano(), "RF-12")

    # -------------------------------------------------------- símbolos --- #
    def test_ui09_muestra_los_simbolos_y_las_formas_sustractivas(self):
        """UI-09 / RF-14. Siete símbolos más seis formas sustractivas."""
        self.pagina.elegir_con_boton("3").esperar_pantalla("ver_simbolos")
        filas = self.pagina.filas_de_simbolos()
        self.assertEqual(len(filas), 13)
        self.assertIn("I", filas[0])
        self.assertIn("CM", filas[-1])

    # ---------------------------------------------------------- sesión --- #
    def test_ui10_el_contador_cuenta_solo_las_conversiones_exitosas(self):
        """UI-10 / RF-16."""
        self.pagina.elegir_con_boton("1").esperar_pantalla("entero_a_romano")
        self.pagina.convertir_entero("10")
        self.assertEqual(self.pagina.esperar_contador(1), 1)
        self.pagina.convertir_entero("0")               # falla: no debe contar
        self.pagina.error_entero()
        self.assertEqual(self.pagina.contador(), 1)
        self.pagina.volver_al_menu().elegir_con_boton("2").esperar_pantalla("romano_a_entero")
        self.pagina.convertir_romano("X")
        self.assertEqual(self.pagina.esperar_contador(2), 2)

    def test_ui11_al_salir_se_informa_el_total_de_conversiones(self):
        """UI-11 / RF-16."""
        self.pagina.elegir_con_boton("1").esperar_pantalla("entero_a_romano")
        self.pagina.convertir_entero("2024")
        self.pagina.esperar_contador(1)
        self.pagina.volver_al_menu().elegir_con_boton("4")
        self.pagina.esperar_pantalla("salir")
        self.assertIn("1 conversiones", self.pagina.despedida())
        # El contador del pie se oculta aquí: diría 0 y contradiría a la
        # despedida, que es la que cumple el RF-16.
        self.assertFalse(self.pagina.contador_visible())

    def test_ui12_tras_salir_se_puede_empezar_de_nuevo(self):
        """UI-12 / RF-16. Salir cierra la sesión, pero no deja la página sin salida."""
        self.pagina.elegir_con_boton("1").esperar_pantalla("entero_a_romano")
        self.pagina.convertir_entero("2024")
        self.pagina.esperar_contador(1)
        self.pagina.volver_al_menu().elegir_con_boton("4")
        self.pagina.esperar_pantalla("salir")
        self.pagina.empezar_de_nuevo()
        self.assertEqual(self.pagina.pantalla(), "menu")
        self.assertEqual(self.pagina.contador(), 0)
