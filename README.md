# Proyecto 16 — Números romanos

Grupo 16 · Curso de *Software Testing* · Universidad Nacional de Colombia

Aplicación que convierte números enteros del 1 al 3999 a números romanos y
números romanos a enteros, con su plan de pruebas y su API probada.

## Entregables

| | Entregable | Qué se entrega | Evidencia de cómo se hizo |
|---|---|---|---|
| **#1** | Planificación del testing (Sesión 07) | [`plan_de_pruebas.md`](entregable1_plan_pruebas/plan_de_pruebas.md) — el documento del plan, 11 secciones | [el cuaderno](entregable1_plan_pruebas/Grupo16_Plan_Pruebas_Numeros_Romanos.ipynb) que lo genera, 16 secciones ejecutables |
| **#2** | Página web + API y sus pruebas (Sesión 10) | [`entregable2_api/`](entregable2_api/) — la aplicación, más el [informe de pruebas](entregable2_api/docs/informe_pruebas_api.md) | `python manage.py test` (93 pruebas) |

**Ningún documento está escrito a mano.** El plan lo genera la sección 15 del
cuaderno y el informe de la API lo genera `generar_informe.py` ejecutando la
suite, así que sus porcentajes y sus conclusiones son resultados medidos, no
estimaciones. Si algo empieza a fallar, los documentos lo dicen.

El Entregable #2 es una **página web** (`/`) que reproduce el flujo de la
aplicación de consola del enunciado —bienvenida, menú, las cuatro opciones,
regreso al menú y despedida con el total de conversiones— consumiendo su propia
API (`/api/v1/`). Las instrucciones para publicarla están en
[entregable2_api/DESPLIEGUE.md](entregable2_api/DESPLIEGUE.md).

```
numeros-romanos-grupo16/
├── entregables.md                    Instrucciones de los dos entregables
├── entregable1_plan_pruebas/
│   ├── plan_de_pruebas.md            EL ENTREGABLE (generado por el cuaderno)
│   ├── Grupo16_Plan_Pruebas_Numeros_Romanos.ipynb
│   └── README.md
├── entregable2_api/
│   ├── romanos/                      Dominio, servicios, vistas, página y pruebas
│   ├── config/                       Proyecto Django
│   ├── docs/informe_pruebas_api.md   Informe de pruebas (generado al ejecutarlas)
│   ├── docs/trazabilidad.md          Matriz de requisitos frente a pruebas
│   ├── DESPLIEGUE.md                 Render, PythonAnywhere, Docker, red local
│   └── README.md
└── README.md                         Este archivo
```

El enunciado (PDF) y el material del curso (Sesión 07 y Sesión 10) no forman
parte del repositorio.

## Resumen de resultados

| Indicador | Entregable #1 | Entregable #2 |
|---|---|---|
| Requisitos cubiertos | 16 / 16 | 16 / 16 |
| Casos de prueba | 33 (100 % automatizados) | 93 (24 unitarias, 51 de API, 6 por HTTP real, 12 de interfaz) |
| Resultado | v1.0: 21/33 · v1.1: **33/33** | **93/93** (con Chrome; sin navegador, las 12 de Selenium se omiten y pasan 81) |
| Defectos encontrados y cerrados | 5 | 4 más, hallados al probar la API como cliente externo (ver el informe, sección 9) |

## Cómo se conectan los dos entregables

El Entregable #1 parte de una versión 1.0 con cinco defectos sembrados, los
descubre con 33 casos de prueba, los registra, los corrige en la versión 1.1 y
comprueba por regresión que nada más se dañó. **Esa versión 1.1 es la que el
Entregable #2 expone como API HTTP** (`romanos/dominio.py`), y sobre ella se
añaden las pruebas que una aplicación de consola no permite: contrato HTTP,
códigos de estado, esquemas del contrato, sesión, HTTP real y extremo a extremo
con Selenium.

| Concepto del plan | Dónde vive en la API |
|---|---|
| Lógica validada de la v1.1 | `romanos/dominio.py` |
| Contador de conversiones (RF-16) | `romanos/servicios.py` + sesión de Django |
| Catálogo de casos | `romanos/tests/test_dominio.py`, `test_api.py`, `test_http_real.py` |
| Datos normales, límite, negativos y de error | `romanos/datos_prueba.py` |
| Documento generado desde la ejecución | `herramientas/generar_informe.py` → `docs/` |

## Técnicas de prueba aplicadas

Partición de equivalencia · análisis de valores límite · tabla de decisión ·
pruebas dirigidas por datos · pruebas de propiedad (ida y vuelta) · caja blanca ·
caja negra de contrato · validación de esquemas · cabeceras HTTP · seguridad de
API (campos extra) · idempotencia · pruebas negativas y de robustez ·
exploratorias · HTTP real · extremo a extremo con Page Object · regresión.

Cada técnica está señalada en el código y en los dos README de los entregables.

## Requisitos de software

Python 3.9 o superior. Para el Entregable #2, `pip install -r
entregable2_api/requirements.txt` (Django y, opcionalmente, Selenium con Chrome
para las pruebas de interfaz).
