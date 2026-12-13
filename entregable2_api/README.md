# Entregable #2 — API de Números romanos

Grupo 16 · Proyecto *Números romanos* · Curso de *Software Testing*

**Página web + API HTTP** en Django que convierte enteros (1 a 3999) a números
romanos y números romanos a enteros, con las pruebas automatizadas que verifican
los 16 requisitos funcionales del enunciado.

La página en `/` reproduce el flujo de la aplicación de consola del enunciado:
bienvenida, menú con las cuatro opciones, pantalla de cada opción, regreso al
menú y despedida con el total de conversiones. Todo lo hace llamando a la propia
API, que es lo que se prueba.

---

## 1. Cómo ejecutarlo

```bash
cd entregable2_api
python -m venv .venv && .venv\Scripts\activate      # Windows
pip install -r requirements.txt

python manage.py runserver                          # http://127.0.0.1:8000/
python manage.py test                               # toda la suite
python manage.py test romanos.tests.test_dominio    # solo pruebas unitarias
python manage.py test --exclude-tag=selenium        # sin navegador
```

No hace falta `migrate`: el proyecto **no usa base de datos**. El contador de
conversiones de la sesión (RF-16) viaja firmado dentro de una cookie
(`SESSION_ENGINE = signed_cookies`), así que la API es sin estado en el servidor.

Para publicarla en internet, ver **[DESPLIEGUE.md](DESPLIEGUE.md)**: toda la
configuración que cambia entre el computador y el servidor se lee de variables
de entorno, y hay instrucciones listas para Render, PythonAnywhere, Docker y red
local.

## 2. Estructura

```
entregable2_api/
├── manage.py
├── requirements.txt             Django y el servidor WSGI
├── requirements-dev.txt         + Selenium, para las pruebas de interfaz
├── DESPLIEGUE.md                Cómo publicar la página
├── Procfile / render.yaml / Dockerfile / runtime.txt   Archivos de despliegue
├── config/                      Proyecto Django (settings, urls, wsgi)
├── docs/informe_pruebas_api.md  EL INFORME, generado ejecutando la suite
├── docs/trazabilidad.md         Matriz de requisitos frente a pruebas
├── herramientas/                Generador del informe y de la trazabilidad
└── romanos/
    ├── dominio.py               Reglas del sistema romano. Sin Django.
    ├── servicios.py             Casos de uso + contador de sesión (RF-16)
    ├── views.py                 Traducción HTTP <-> casos de uso
    ├── urls.py                  Rutas de /api/v1/
    ├── datos_prueba.py          Datos normales, límite, negativos y de error
    ├── templates/romanos/       La página: menú y las cuatro opciones
    ├── tests/test_dominio.py    24 pruebas unitarias (caja blanca y negra)
    ├── tests/test_api.py        51 pruebas de la API (cliente de pruebas de Django)
    ├── tests/esquemas.py        El contrato como esquemas JSON y su validador
    ├── tests/test_http_real.py  6 pruebas por HTTP real (servidor + urllib)
    └── tests/test_interfaz_selenium.py   12 pruebas de interfaz (Page Object)
```

La separación en tres capas es intencional y es lo que hace la API *probable*:
`dominio.py` se prueba sin levantar nada, `views.py` se prueba con el cliente de
Django sin navegador, se repite una muestra por HTTP real (servidor y cliente
`urllib`), y la página se prueba con Selenium.

## 3. Contrato de la API

Base: `/api/v1/`. Todo entra y sale como `application/json`, también los errores (400, 404, 405, 415).

**Éxito**

```json
{"ok": true, "datos": { ... }}
```

**Error**

```json
{"ok": false,
 "error": {"codigo": "fuera_de_rango",
           "mensaje": "El número debe estar entre 1 y 3999. ...",
           "regla": "RF-04",
           "detalle": {"recibido": 0, "minimo": 1, "maximo": 3999}}}
```

El campo `codigo` es estable: las pruebas se escriben contra él y no contra el
texto del mensaje, que puede cambiar de redacción. El campo `regla` apunta al
requisito funcional incumplido, lo que hace la trazabilidad automática.

### Recursos

| Método | Ruta | Requisitos | Descripción |
|---|---|---|---|
| GET  | `/api/v1/salud/` | — | Comprobación de que el servicio responde |
| GET  | `/api/v1/menu/` | RF-01 | Bienvenida y las cuatro opciones |
| POST | `/api/v1/menu/` | RF-02, RF-15 | Elegir una opción; devuelve el menú otra vez |
| GET  | `/api/v1/simbolos/` | RF-14 | Siete símbolos y seis formas sustractivas |
| POST | `/api/v1/conversiones/entero-a-romano/` | RF-03, RF-04, RF-05, RF-13 | `{"numero": 1990}` |
| POST | `/api/v1/conversiones/romano-a-entero/` | RF-06…RF-13 | `{"romano": "MCMXC"}` |
| GET  | `/api/v1/sesion/` | RF-16 | Conversiones realizadas |
| POST | `/api/v1/sesion/salir/` | RF-16 | Total de conversiones y despedida |
| GET  | `/` | RF-01…RF-16 | La página: menú, las cuatro opciones y el contador |

### Ejemplos

```bash
curl -X POST http://127.0.0.1:8000/api/v1/conversiones/entero-a-romano/ \
     -H "Content-Type: application/json" -d "{\"numero\": 1990}"
```

```json
{"ok": true,
 "datos": {"entrada": 1990, "entero": 1990, "romano": "MCMXC",
           "desglose": [{"simbolo": "M", "valor": 1000},
                        {"simbolo": "CM", "valor": 900},
                        {"simbolo": "XC", "valor": 90}],
           "desglose_texto": "1000 + 900 + 90",
           "conversiones": 1}}
```

```bash
curl -X POST http://127.0.0.1:8000/api/v1/conversiones/romano-a-entero/ \
     -H "Content-Type: application/json" -d "{\"romano\": \"IC\"}"
```

```json
{"ok": false,
 "error": {"codigo": "forma_no_canonica",
           "mensaje": "«IC» no está escrito en su forma correcta. El valor 99 se escribe «XCIX».",
           "regla": "RF-12",
           "detalle": {"recibido": "IC", "valor": 99, "forma_correcta": "XCIX"}}}
```

### Códigos de error

| Código | Estado | Regla | Cuándo |
|---|---|---|---|
| `opcion_invalida` | 400 | RF-02 | La opción no está en el menú |
| `tipo_invalido` | 400 | RF-04 / RF-06 | Decimales, letras, `null`, listas, booleanos |
| `fuera_de_rango` | 400 | RF-04 | Fuera de 1…3999 (incluye el 0 y los números de miles de dígitos) |
| `vacio` | 400 | RF-06 | No se escribió ningún número romano |
| `caracter_desconocido` | 400 | RF-08 | Un carácter distinto de I V X L C D M |
| `repeticion_excesiva` | 400 | RF-09 | I/X/C/M más de 3 seguidas, V/L/D repetidos |
| `forma_no_canonica` | 400 | RF-12 | `IIII`, `VV`, `IC`… la reescritura no coincide |
| `campo_faltante` | 400 | RF-03 / RF-06 | Falta `numero` o `romano` |
| `json_invalido` / `peticion_invalida` | 400 | API | Cuerpo roto o que no es un objeto |
| `tipo_de_contenido_invalido` | 415 | API | El cuerpo no viene como JSON |
| `recurso_no_encontrado` | 404 | API | Ruta inexistente |
| `metodo_no_permitido` | 405 | API | Método no permitido; la cabecera `Allow` lista los permitidos |

## 4. Decisiones de diseño que afectan las pruebas

1. **Códigos de error estables.** Las aserciones usan `codigo` y `regla`, no el
   texto. Esto evita pruebas frágiles.
2. **Rechazo de decimales.** `12.0` se rechaza igual que `12.5`: el enunciado
   dice que el número «no puede tener decimales», y un JSON con punto decimal es
   un decimal escrito, aunque su parte fraccionaria sea cero.
3. **Primera regla que falla.** La validación de un romano se detiene en el
   primer error (RF-08 antes que RF-09, y RF-09 antes que RF-12), tal como una
   consola explicaría «cuál regla no se cumple».
4. **El contador solo suma conversiones exitosas** (RF-16): un intento con error
   no es una conversión realizada.
5. **`csrf_exempt` en los recursos de la API.** Es una API sin autenticación ni
   datos personales, pensada para consumirse con `curl` y desde las pruebas. La
   protección CSRF sigue activa para el resto del sitio.
6. **Sin base de datos.** Nada que persistir; evita migraciones y hace que las
   pruebas sean `SimpleTestCase`, es decir, instantáneas. También simplifica el
   despliegue: basta un proceso WSGI.
7. **Todo error es JSON, incluso el 405.** `require_http_methods` de Django
   responde 405 con cuerpo vacío y `text/html`; el decorador `metodos_permitidos`
   de `views.py` devuelve el mismo sobre de error que el resto y la cabecera
   `Allow` que HTTP exige.
8. **Números enormes.** Python se niega a convertir cadenas de más de 4300
   dígitos; esos casos se rechazan con 400 (`fuera_de_rango` o
   `peticion_invalida`) en lugar de dejar escapar la excepción como un 500.
9. **Solo las letras ASCII se pasan a mayúscula** (RF-07): `str.upper()` convierte
   la «ı» turca en «I», y el enunciado rechaza «cualquier otro carácter».
10. **La página marca su estado en el DOM.** `data-pantalla` en `#app`,
   `data-estado` y `data-regla` en cada resultado. Así las pruebas con Selenium
   esperan un cambio de atributo en vez de usar `sleep`, y verifican *qué regla*
   se incumplió sin depender del texto del mensaje.

## 5. Técnicas de prueba aplicadas

| Técnica | Dónde | Ejemplo |
|---|---|---|
| Partición de equivalencia | `test_dominio.py`, `test_api.py` | Clases válidas/inválidas de `numero` y de `romano` |
| Análisis de valores límite | `test_cp04`, `test_cp13`, `test_api10` | 0, 1, 3999, 4000; 3 vs 4 repeticiones; 1 vs 2 para V/L/D |
| Tabla de decisión | `test_cp06`, `test_cp15` | Las seis formas sustractivas frente a las aditivas |
| Pruebas dirigidas por datos | `datos_prueba.py` + `subTest` | 17 enteros válidos, 14 inválidos, 15 romanos válidos, 20 inválidos |
| Prueba de propiedad / ida y vuelta | `test_cp17`, `test_cp18` | `romano_a_entero(entero_a_romano(n)) == n` para los 3999 valores |
| Caja blanca | `test_cp13` | Llama a `_verificar_repeticiones` para cubrir cada rama |
| Caja negra de contrato | `PruebasContratoHTTP` | Métodos, 404, 405, 415, JSON roto |
| Contrato con esquemas (Sesión 10, módulo 6) | `esquemas.py`, `PruebasContratoDeEsquema` | Cada respuesta correcta y cada error se valida contra su esquema; el validador se prueba a sí mismo (`test_api43`) |
| Cabeceras y semántica HTTP | `PruebasProtocoloHTTP` | `Allow` en todo 405, errores en JSON, GET sin efectos (`test_api44`, `test_api45`, `test_api50`) |
| Seguridad de API (OWASP API3) | `test_api46` | `{"numero": 10, "id": 999, "conversiones": 500}`: los campos no previstos se ignoran |
| Idempotencia | `test_api49`, `test_api50` | La misma petición repetida da el mismo resultado |
| Pruebas negativas / robustez | `test_api34`, `test_api51`, `test_cp23` | Inyección, cadenas y números JSON de 5000 dígitos, tipos inesperados: nunca 5xx ni trazas |
| API por HTTP real | `test_http_real.py` | Servidor en un puerto libre y cliente `urllib`: cabeceras y estados tal como salen por la red |
| Extremo a extremo (E2E) | `test_interfaz_selenium.py` | Navegador real, esperas explícitas, Page Object |
| Regresión | Toda la suite | Se vuelve a ejecutar completa ante cada cambio |

## 6. Resultado de la última ejecución

```
Found 93 test(s).
System check identified no issues (0 silenced).
.............................................................................................
----------------------------------------------------------------------
Ran 93 tests in 10.474s

OK
```

Esto es con Chrome instalado y `pip install -r requirements-dev.txt`. Sin
navegador (o con `--exclude-tag=selenium`) corren 81 pruebas, todas correctas; las 12
de Selenium se omiten y la corrida termina con `OK (skipped=12)`. Cobertura de
requisitos: **16 de 16 (100 %)**.

El informe completo de pruebas está en
**[docs/informe_pruebas_api.md](docs/informe_pruebas_api.md)**: alcance, técnicas
aplicadas, datos, resultados caso por caso, trazabilidad y conclusión. No está
escrito a mano — se genera **ejecutando la suite**, así que si una prueba empieza
a fallar el informe lo dice:

```bash
python herramientas/generar_informe.py   # escribe el informe y la trazabilidad
```

> Nota: con `DEBUG = True` el servidor de desarrollo muestra la página de error
> de Django ante una ruta inexistente en lugar del JSON de `handler404`. El JSON
> se devuelve con `DEBUG = False`, que es como corre la suite de pruebas y como
> queda el servicio desplegado.
