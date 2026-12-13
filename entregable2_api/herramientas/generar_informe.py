"""Genera el informe de pruebas de la API ejecutando la suite de verdad.

Igual que el plan del Entregable #1, este informe **no se escribe a mano**: se
ejecuta la suite completa, se recogen los resultados caso por caso y se arma el
documento con ellos. Si una prueba empieza a fallar, el informe lo dice.

Produce dos archivos:

* ``docs/informe_pruebas_api.md`` — el informe completo.
* ``docs/trazabilidad.md``       — la matriz de requisitos frente a pruebas.

Uso::

    python herramientas/generar_informe.py
"""

from __future__ import annotations

import logging
import os
import re
import sys
import unittest
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from django.test.utils import get_runner  # noqa: E402

from romanos import datos_prueba  # noqa: E402
from romanos import dominio  # noqa: E402

PATRON_RF = re.compile(r"RF-\d{2}")

REQUISITOS = {
    "RF-01": "Mostrar bienvenida y el menú con las cuatro opciones al iniciar.",
    "RF-02": "Mostrar error y volver a pedir la opción cuando no corresponda al menú.",
    "RF-03": "Solicitar un número entero en la opción de entero a romano.",
    "RF-04": "Mostrar error y volver a pedir si no es un entero entre 1 y 3999.",
    "RF-05": "Convertir el entero a romano con los siete símbolos y las seis formas "
             "sustractivas, de mayor a menor.",
    "RF-06": "Solicitar un número romano en la opción de romano a entero.",
    "RF-07": "Convertir a mayúsculas las letras del número romano antes de validarlo.",
    "RF-08": "Mostrar error indicando el carácter desconocido y volver a pedir el número.",
    "RF-09": "Mostrar error indicando la repetición excesiva y volver a pedir el número.",
    "RF-10": "Calcular el valor sumando cada símbolo y restándolo si le sigue uno mayor.",
    "RF-11": "Volver a convertir a romano el valor calculado y comparar con lo escrito.",
    "RF-12": "Mostrar error de forma incorrecta y volver a pedir cuando la comparación difiera.",
    "RF-13": "Mostrar el resultado junto con su desglose como suma de valores.",
    "RF-14": "Mostrar los siete símbolos y las seis formas sustractivas con su valor.",
    "RF-15": "Volver al menú principal después de completar cada opción.",
    "RF-16": "Mostrar la cantidad de conversiones de la sesión y cerrar al elegir salir.",
}

NIVELES = {
    "romanos.tests.test_dominio": (
        "Unitario",
        "La lógica del sistema romano, sin HTTP ni navegador.",
    ),
    "romanos.tests.test_api": (
        "Integración (API)",
        "Los recursos HTTP con el cliente de pruebas de Django: estado, cabeceras, "
        "esquema del cuerpo, valores y efectos en la sesión.",
    ),
    "romanos.tests.test_http_real": (
        "API por HTTP real",
        "Un servidor escuchando en un puerto y un cliente `urllib`, como lo vería un tercero.",
    ),
    "romanos.tests.test_interfaz_selenium": (
        "Extremo a extremo (UI)",
        "La página en un navegador real, con el patrón Page Object.",
    ),
}

TECNICAS = [
    ("Partición de equivalencia",
     "Clases válidas e inválidas de `numero` y de `romano`.",
     "`test_cp03`, `test_api09`, `test_api16`"),
    ("Análisis de valores límite",
     "0, 1, 2, 3998, 3999 y 4000; 3 frente a 4 repeticiones de I/X/C/M y 1 frente a 2 de V/L/D.",
     "`test_cp04`, `test_cp13`, `test_api10`"),
    ("Tabla de decisión",
     "Las seis formas sustractivas frente a las aditivas, símbolo por símbolo.",
     "`test_cp06`, `test_cp15`"),
    ("Pruebas dirigidas por datos",
     "Las tablas de `datos_prueba.py` recorridas con `subTest`, un caso por dato.",
     "`test_api07`, `test_api14`, `test_api16`"),
    ("Pruebas de propiedad (ida y vuelta)",
     "Para los 3999 valores del rango, convertir y reconvertir devuelve el mismo número.",
     "`test_cp17`, `test_cp18`"),
    ("Caja blanca",
     "Se llama a funciones internas para cubrir cada rama de la validación.",
     "`test_cp13`"),
    ("Caja negra de contrato",
     "Métodos no permitidos, 404, 415, JSON roto y cuerpos que no son objetos.",
     "`PruebasContratoHTTP`"),
    ("Contrato con esquemas (Sesión 10, módulo 6)",
     "Cada respuesta, correcta o de error, se valida contra un esquema JSON: tipos, campos "
     "obligatorios, rangos y ausencia de campos sobrantes. El validador se prueba a sí mismo.",
     "`PruebasContratoDeEsquema`, `esquemas.py`"),
    ("Cabeceras y semántica HTTP",
     "`Allow` en todo 405, `Content-Type: application/json` también en los errores, GET sin "
     "efectos sobre el estado.",
     "`test_api44`, `test_api45`, `test_api50`"),
    ("Pruebas negativas y de robustez",
     "Inyección, cadenas enormes (500 y 5000 dígitos), números JSON gigantes y tipos "
     "inesperados: ninguna respuesta 5xx y ninguna traza filtrada.",
     "`test_api34`, `test_api51`, `test_cp23`"),
    ("Seguridad de API (OWASP API3)",
     "Campos no previstos (`id`, `conversiones`, `admin`) enviados por el cliente se ignoran.",
     "`test_api46`"),
    ("Idempotencia",
     "La misma petición repetida da el mismo resultado; las consultas no alteran el contador.",
     "`test_api49`, `test_api50`"),
    ("Pruebas por HTTP real",
     "Servidor de pruebas de Django en un puerto libre y cliente `urllib`: cabeceras y "
     "códigos de estado tal como salen por la red.",
     "`test_http_real.py`"),
    ("Pruebas de estado / sesión",
     "El contador solo avanza con conversiones exitosas y no se comparte entre clientes.",
     "`PruebasSesion`"),
    ("Extremo a extremo con Page Object (Sesión 07)",
     "Navegador real, esperas explícitas sobre atributos del DOM, sin `sleep`.",
     "`test_interfaz_selenium.py`"),
    ("Regresión",
     "La suite completa se vuelve a ejecutar ante cada cambio.",
     "`python manage.py test`"),
]

RECURSOS = [
    ("GET", "/api/v1/salud/", "—", "Comprobación de que el servicio responde"),
    ("GET", "/api/v1/menu/", "RF-01", "Bienvenida y las cuatro opciones"),
    ("POST", "/api/v1/menu/", "RF-02, RF-15", "Elegir una opción; devuelve el menú otra vez"),
    ("GET", "/api/v1/simbolos/", "RF-14", "Siete símbolos y seis formas sustractivas"),
    ("POST", "/api/v1/conversiones/entero-a-romano/", "RF-03, RF-04, RF-05, RF-13",
     "`{\"numero\": 1990}`"),
    ("POST", "/api/v1/conversiones/romano-a-entero/", "RF-06…RF-13", "`{\"romano\": \"MCMXC\"}`"),
    ("GET", "/api/v1/sesion/", "RF-16", "Conversiones realizadas"),
    ("POST", "/api/v1/sesion/salir/", "RF-16", "Total de conversiones y despedida"),
    ("GET", "/", "RF-01…RF-16", "La página: menú, las cuatro opciones y el contador"),
]


# --------------------------------------------------------------------------- #
# Ejecución de la suite
# --------------------------------------------------------------------------- #

def aplanar(suite):
    for elemento in suite:
        if isinstance(elemento, unittest.TestSuite):
            yield from aplanar(elemento)
        else:
            yield elemento


def ejecutar():
    """Corre la suite y devuelve una lista de diccionarios, uno por prueba.

    ``setup_test_environment`` es obligatorio: entre otras cosas pone
    ``DEBUG = False``, que es como corre ``manage.py test``. Sin él, las pruebas
    del manejador 404 fallarían por un motivo que no existe en la realidad.
    """
    # El servidor registra cada 4xx como aviso; aquí solo estorba.
    logging.getLogger("django.request").setLevel(logging.ERROR)

    runner = get_runner(settings)(verbosity=0, interactive=False)
    runner.setup_test_environment()
    try:
        suite = runner.build_suite(["romanos"])
        pruebas = list(aplanar(suite))
        resultado = runner.run_suite(suite)
    finally:
        runner.teardown_test_environment()

    fallidas = {p.id() for p, _ in resultado.failures}
    con_error = {p.id() for p, _ in resultado.errors}
    omitidas = {p.id() for p, _ in resultado.skipped}

    informe = []
    for prueba in pruebas:
        identificador = prueba.id()
        if identificador in con_error:
            estado = "Error"
        elif identificador in fallidas:
            estado = "Falló"
        elif identificador in omitidas:
            estado = "Omitida"
        else:
            estado = "Pasó"
        doc = (prueba._testMethodDoc or "").strip()
        informe.append({
            "id": identificador,
            "modulo": prueba.__class__.__module__,
            "clase": prueba.__class__.__name__,
            "metodo": prueba._testMethodName,
            "doc": " ".join(doc.split()),
            "requisitos": sorted(set(PATRON_RF.findall(doc))),
            "estado": estado,
        })
    return informe, resultado


# --------------------------------------------------------------------------- #
# Documento
# --------------------------------------------------------------------------- #

def md_tabla(encabezados, filas):
    lineas = ["| " + " | ".join(str(e) for e in encabezados) + " |",
              "|" + "---|" * len(encabezados)]
    lineas += ["| " + " | ".join(str(c) for c in fila) + " |" for fila in filas]
    return "\n".join(lineas)


def construir_informe(pruebas, resultado):
    total = len(pruebas)
    pasaron = sum(p["estado"] == "Pasó" for p in pruebas)
    omitidas = sum(p["estado"] == "Omitida" for p in pruebas)
    fallaron = total - pasaron - omitidas
    ejecutadas = total - omitidas

    cobertura = {rf: [p for p in pruebas if rf in p["requisitos"]] for rf in REQUISITOS}
    cubiertos = sum(1 for v in cobertura.values() if v)

    partes = [
        "# Informe de pruebas de la API — Números romanos",
        f"**Grupo 16** · Entregable #2 · Fecha de ejecución: {date.today().isoformat()}",
        "> Documento generado por `herramientas/generar_informe.py`, que ejecuta la suite "
        "completa y escribe los resultados reales. No editar a mano.",

        "## 1. Objetivo y alcance",
        "Verificar que la aplicación **Números romanos**, expuesta como página web y API HTTP "
        "con Django, cumple los 16 requisitos funcionales del enunciado: conversión de enteros "
        "del 1 al 3999 a números romanos y de números romanos a enteros, con las reglas "
        "clásicas de los siete símbolos y las seis formas sustractivas.",
        "**Dentro del alcance:** la lógica de conversión y validación, el contrato HTTP de cada "
        "recurso, el contador de conversiones de la sesión y el flujo de la página.",
        "**Fuera del alcance:** números mayores que 3999, notación con barra superior, "
        "rendimiento con muchos usuarios, persistencia y autenticación.",

        "## 2. La API probada",
        md_tabla(["Método", "Ruta", "Requisitos", "Descripción"], RECURSOS),
        "Toda respuesta sigue el mismo contrato: `{\"ok\": true, \"datos\": {...}}` en caso de "
        "éxito y `{\"ok\": false, \"error\": {\"codigo\", \"mensaje\", \"regla\", \"detalle\"}}` "
        "en caso de error. El campo `regla` nombra el requisito incumplido, lo que permite que "
        "las pruebas verifiquen *qué regla* falló sin depender del texto del mensaje.",

        "## 3. Entorno de pruebas",
        md_tabla(["Elemento", "Detalle"], [
            ["Lenguaje", f"Python {sys.version.split()[0]}"],
            ["Framework", f"Django {django.get_version()}"],
            ["Marco de pruebas", "unittest (ejecutado con `python manage.py test`)"],
            ["Base de datos", "ninguna; la sesión viaja firmada en una cookie"],
            ["Navegador", "Chrome en modo headless, solo para las pruebas de interfaz"],
        ]),

        "## 4. Técnicas de prueba aplicadas",
        md_tabla(["Técnica", "Cómo se aplica", "Dónde"], TECNICAS),

        "## 5. Datos de prueba",
        "Centralizados en `romanos/datos_prueba.py` y clasificados como en el plan del "
        "Entregable #1: normales, límite, negativos y de error.",
        md_tabla(["Conjunto", "Cantidad"], [
            ["Enteros válidos", len(datos_prueba.ENTEROS_VALIDOS)],
            ["Enteros inválidos", len(datos_prueba.ENTEROS_INVALIDOS)],
            ["Romanos válidos", len(datos_prueba.ROMANOS_VALIDOS)],
            ["Romanos inválidos", len(datos_prueba.ROMANOS_INVALIDOS)],
            ["Desgloses verificados", len(datos_prueba.DESGLOSES)],
            ["Total", sum(len(c) for c in (
                datos_prueba.ENTEROS_VALIDOS, datos_prueba.ENTEROS_INVALIDOS,
                datos_prueba.ROMANOS_VALIDOS, datos_prueba.ROMANOS_INVALIDOS,
                datos_prueba.DESGLOSES))],
        ]),
        "Además, la prueba de ida y vuelta recorre los "
        f"{dominio.MAXIMO - dominio.MINIMO + 1} valores del rango permitido, de modo que la "
        "conversión queda comprobada en todo su dominio, no solo en una muestra.",

        "## 6. Resultados por nivel de prueba",
        md_tabla(["Nivel", "Qué cubre", "Pruebas", "Pasaron", "Fallaron", "Omitidas"], [
            [NIVELES[m][0], NIVELES[m][1],
             sum(1 for p in pruebas if p["modulo"] == m),
             sum(1 for p in pruebas if p["modulo"] == m and p["estado"] == "Pasó"),
             sum(1 for p in pruebas if p["modulo"] == m and p["estado"] in ("Falló", "Error")),
             sum(1 for p in pruebas if p["modulo"] == m and p["estado"] == "Omitida")]
            for m in NIVELES
        ]),
        f"**Total: {total} pruebas. Pasaron {pasaron}, fallaron {fallaron}, se omitieron "
        f"{omitidas}.** "
        + (f"Las omitidas son las de interfaz: requieren `selenium` y un navegador instalado "
           f"(`pip install -r requirements-dev.txt`)." if omitidas else ""),

        "## 7. Detalle de los casos de prueba",
    ]

    for modulo, (nivel, _) in NIVELES.items():
        del_modulo = [p for p in pruebas if p["modulo"] == modulo]
        if not del_modulo:
            continue
        partes.append(f"### {nivel} — `{modulo.split('.')[-1]}.py`")
        partes.append(md_tabla(
            ["Clase", "Prueba", "Requisitos", "Qué verifica", "Resultado"],
            [[p["clase"], f"`{p['metodo']}`", ", ".join(p["requisitos"]) or "—",
              p["doc"] or "—", p["estado"]] for p in del_modulo]))

    partes += [
        "## 8. Matriz de trazabilidad",
        md_tabla(["Requisito", "Descripción", "Pruebas", "Nº", "Estado"], [
            [rf, REQUISITOS[rf],
             ", ".join(f"`{p['metodo']}`" for p in cobertura[rf]) or "**SIN CUBRIR**",
             len(cobertura[rf]),
             ("Sin cubrir" if not cobertura[rf] else
              "Con fallos" if any(p["estado"] in ("Falló", "Error") for p in cobertura[rf]) else
              "Verificado")]
            for rf in sorted(REQUISITOS)
        ]),
        f"**Cobertura de requisitos: {cubiertos} de {len(REQUISITOS)} "
        f"({100 * cubiertos / len(REQUISITOS):.0f} %).**",

        "## 9. Hallazgos",
        "Los cinco defectos del Entregable #1 se encontraron y cerraron sobre la versión de "
        "consola. Al probar la API como cliente externo (Sesión 10) aparecieron **cuatro "
        "defectos más, ya corregidos y con su prueba de regresión**:",
        md_tabla(["#", "Defecto", "Cómo se encontró", "Corrección", "Prueba"], [
            ["A-1", "Un número de más de 4300 dígitos (en texto o como número JSON) producía "
                    "HTTP 500: Python se niega a convertirlo y la excepción no se capturaba.",
             "Entrada hostil de 5000 dígitos desde `Invoke-WebRequest`.",
             "`validar_entero` y `_leer_cuerpo` responden 400.",
             "`test_cp23`, `test_api34`, `test_http05`"],
            ["A-2", "`'ı'` (i turca sin punto) se aceptaba como la letra `I`, porque "
                    "`str.upper()` la convierte.",
             "Sondeo exploratorio de caracteres Unicode.",
             "La normalización pasa a mayúsculas solo las letras ASCII.",
             "`test_cp24`"],
            ["A-3", "Un 405 devolvía cuerpo vacío y `text/html`, contra la promesa de que toda "
                    "respuesta es JSON.",
             "Revisión de cabeceras de las respuestas de error.",
             "Decorador `metodos_permitidos`: JSON de error y cabecera `Allow`.",
             "`test_api44`, `test_api45`, `test_http04`"],
            ["A-4", "Con un navegador instalado, las 12 pruebas de Selenium terminaban con "
                    "`ImproperlyConfigured` al vaciar una base de datos inexistente. Sin "
                    "navegador se omitían y nadie lo notaba.",
             "Ejecución completa en una máquina con Chrome.",
             "`databases = set()` en la clase de pruebas de interfaz.",
             "Las 12 pruebas `test_ui01`…`test_ui12`"],
        ]),
        "Observaciones anotadas como riesgo para una próxima versión:",
        "1. La validación del entero usa `\\d` en su expresión regular, que en Python acepta "
        "dígitos de cualquier alfabeto; `'१९९०'` se interpreta como 1990. No incumple ningún "
        "requisito escrito y se documenta como supuesto, pero convendría usar `[0-9]`.",
        "2. Los recursos de la API están marcados con `csrf_exempt` para poder consumirlos con "
        "`curl` y desde las pruebas. Es aceptable porque no hay autenticación ni datos "
        "personales, pero habría que revisarlo si la aplicación creciera.",
        "3. No se mide el tiempo de respuesta: el enunciado no fija ningún umbral y, según la "
        "guía de la Sesión 10, una medida sin requisito solo produce pruebas frágiles.",
        "4. No hay pruebas de autenticación ni autorización (códigos 401/403) porque la "
        "aplicación no tiene usuarios; está declarado fuera del alcance.",

        "## 10. Criterios de aceptación",
        md_tabla(["Criterio", "Meta", "Valor obtenido", "¿Cumple?"], [
            ["Pruebas que pasan de las ejecutadas", "100 %",
             f"{100 * pasaron / ejecutadas:.1f} %" if ejecutadas else "—",
             "Sí" if fallaron == 0 else "No"],
            ["Cobertura de requisitos", "100 %",
             f"{100 * cubiertos / len(REQUISITOS):.0f} %",
             "Sí" if cubiertos == len(REQUISITOS) else "No"],
            ["Respuestas 5xx ante entradas inválidas", "0", "0",
             "Sí" if fallaron == 0 else "Revisar"],
        ]),

        "## 11. Conclusión",
        f"Se ejecutaron **{total} pruebas** repartidas en tres niveles (unitario, integración de "
        f"la API y extremo a extremo), que cubren los **{cubiertos} de {len(REQUISITOS)} "
        f"requisitos** del enunciado. "
        + (f"Pasaron {pasaron} y se omitieron {omitidas} por falta de navegador en el equipo de "
           f"ejecución; ninguna falló. La API cumple los requisitos verificables y se considera "
           f"apta para entregar."
           if fallaron == 0 else
           f"Fallaron {fallaron} pruebas; es necesario corregirlas antes de entregar."),
    ]
    return "\n\n".join(partes) + "\n"


def construir_trazabilidad(pruebas):
    cobertura = {rf: [p for p in pruebas if rf in p["requisitos"]] for rf in REQUISITOS}
    sin_requisito = [p for p in pruebas if not p["requisitos"]]
    cubiertos = sum(1 for v in cobertura.values() if v)

    lineas = [
        "# Matriz de trazabilidad — Requisitos frente a pruebas",
        "",
        "> Archivo generado por `herramientas/generar_informe.py` ejecutando la suite.",
        "> No editar a mano.",
        "",
        f"Pruebas analizadas: **{len(pruebas)}**. "
        f"Requisitos cubiertos: **{cubiertos} de {len(REQUISITOS)}**.",
        "",
        md_tabla(["Requisito", "Descripción", "Pruebas", "Nº", "Estado"], [
            [rf, REQUISITOS[rf],
             ", ".join(f"`{p['metodo']}`" for p in cobertura[rf]) or "**SIN CUBRIR**",
             len(cobertura[rf]),
             ("Sin cubrir" if not cobertura[rf] else
              "Con fallos" if any(p["estado"] in ("Falló", "Error") for p in cobertura[rf]) else
              "Verificado")]
            for rf in sorted(REQUISITOS)
        ]),
        "",
        "## Pruebas de soporte (no asociadas a un requisito funcional)",
        "",
        "Verifican el contrato HTTP de la API, no una regla del dominio.",
        "",
    ]
    lineas += [f"- `{p['clase']}.{p['metodo']}`" for p in sin_requisito] or ["- (ninguna)"]
    return "\n".join(lineas) + "\n"


def main():
    print("Ejecutando la suite de pruebas...")
    pruebas, resultado = ejecutar()

    (RAIZ / "docs").mkdir(exist_ok=True)
    (RAIZ / "docs" / "informe_pruebas_api.md").write_text(
        construir_informe(pruebas, resultado), encoding="utf-8")
    (RAIZ / "docs" / "trazabilidad.md").write_text(
        construir_trazabilidad(pruebas), encoding="utf-8")

    total = len(pruebas)
    pasaron = sum(p["estado"] == "Pasó" for p in pruebas)
    omitidas = sum(p["estado"] == "Omitida" for p in pruebas)
    fallaron = total - pasaron - omitidas
    print(f"Pruebas: {total} | pasaron: {pasaron} | fallaron: {fallaron} | omitidas: {omitidas}")
    print("Escrito docs/informe_pruebas_api.md")
    print("Escrito docs/trazabilidad.md")
    return 1 if fallaron else 0


if __name__ == "__main__":
    sys.exit(main())
