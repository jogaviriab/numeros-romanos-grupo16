# Informe de pruebas de la API — Números romanos

**Grupo 16** · Entregable #2 · Fecha de ejecución: 2026-12-13

> Documento generado por `herramientas/generar_informe.py`, que ejecuta la suite completa y escribe los resultados reales. No editar a mano.

## 1. Objetivo y alcance

Verificar que la aplicación **Números romanos**, expuesta como página web y API HTTP con Django, cumple los 16 requisitos funcionales del enunciado: conversión de enteros del 1 al 3999 a números romanos y de números romanos a enteros, con las reglas clásicas de los siete símbolos y las seis formas sustractivas.

**Dentro del alcance:** la lógica de conversión y validación, el contrato HTTP de cada recurso, el contador de conversiones de la sesión y el flujo de la página.

**Fuera del alcance:** números mayores que 3999, notación con barra superior, rendimiento con muchos usuarios, persistencia y autenticación.

## 2. La API probada

| Método | Ruta | Requisitos | Descripción |
|---|---|---|---|
| GET | /api/v1/salud/ | — | Comprobación de que el servicio responde |
| GET | /api/v1/menu/ | RF-01 | Bienvenida y las cuatro opciones |
| POST | /api/v1/menu/ | RF-02, RF-15 | Elegir una opción; devuelve el menú otra vez |
| GET | /api/v1/simbolos/ | RF-14 | Siete símbolos y seis formas sustractivas |
| POST | /api/v1/conversiones/entero-a-romano/ | RF-03, RF-04, RF-05, RF-13 | `{"numero": 1990}` |
| POST | /api/v1/conversiones/romano-a-entero/ | RF-06…RF-13 | `{"romano": "MCMXC"}` |
| GET | /api/v1/sesion/ | RF-16 | Conversiones realizadas |
| POST | /api/v1/sesion/salir/ | RF-16 | Total de conversiones y despedida |
| GET | / | RF-01…RF-16 | La página: menú, las cuatro opciones y el contador |

Toda respuesta sigue el mismo contrato: `{"ok": true, "datos": {...}}` en caso de éxito y `{"ok": false, "error": {"codigo", "mensaje", "regla", "detalle"}}` en caso de error. El campo `regla` nombra el requisito incumplido, lo que permite que las pruebas verifiquen *qué regla* falló sin depender del texto del mensaje.

## 3. Entorno de pruebas

| Elemento | Detalle |
|---|---|
| Lenguaje | Python 3.12.5 |
| Framework | Django 4.2.30 |
| Marco de pruebas | unittest (ejecutado con `python manage.py test`) |
| Base de datos | ninguna; la sesión viaja firmada en una cookie |
| Navegador | Chrome en modo headless, solo para las pruebas de interfaz |

## 4. Técnicas de prueba aplicadas

| Técnica | Cómo se aplica | Dónde |
|---|---|---|
| Partición de equivalencia | Clases válidas e inválidas de `numero` y de `romano`. | `test_cp03`, `test_api09`, `test_api16` |
| Análisis de valores límite | 0, 1, 2, 3998, 3999 y 4000; 3 frente a 4 repeticiones de I/X/C/M y 1 frente a 2 de V/L/D. | `test_cp04`, `test_cp13`, `test_api10` |
| Tabla de decisión | Las seis formas sustractivas frente a las aditivas, símbolo por símbolo. | `test_cp06`, `test_cp15` |
| Pruebas dirigidas por datos | Las tablas de `datos_prueba.py` recorridas con `subTest`, un caso por dato. | `test_api07`, `test_api14`, `test_api16` |
| Pruebas de propiedad (ida y vuelta) | Para los 3999 valores del rango, convertir y reconvertir devuelve el mismo número. | `test_cp17`, `test_cp18` |
| Caja blanca | Se llama a funciones internas para cubrir cada rama de la validación. | `test_cp13` |
| Caja negra de contrato | Métodos no permitidos, 404, 415, JSON roto y cuerpos que no son objetos. | `PruebasContratoHTTP` |
| Contrato con esquemas (Sesión 10, módulo 6) | Cada respuesta, correcta o de error, se valida contra un esquema JSON: tipos, campos obligatorios, rangos y ausencia de campos sobrantes. El validador se prueba a sí mismo. | `PruebasContratoDeEsquema`, `esquemas.py` |
| Cabeceras y semántica HTTP | `Allow` en todo 405, `Content-Type: application/json` también en los errores, GET sin efectos sobre el estado. | `test_api44`, `test_api45`, `test_api50` |
| Pruebas negativas y de robustez | Inyección, cadenas enormes (500 y 5000 dígitos), números JSON gigantes y tipos inesperados: ninguna respuesta 5xx y ninguna traza filtrada. | `test_api34`, `test_api51`, `test_cp23` |
| Seguridad de API (OWASP API3) | Campos no previstos (`id`, `conversiones`, `admin`) enviados por el cliente se ignoran. | `test_api46` |
| Idempotencia | La misma petición repetida da el mismo resultado; las consultas no alteran el contador. | `test_api49`, `test_api50` |
| Pruebas por HTTP real | Servidor de pruebas de Django en un puerto libre y cliente `urllib`: cabeceras y códigos de estado tal como salen por la red. | `test_http_real.py` |
| Pruebas de estado / sesión | El contador solo avanza con conversiones exitosas y no se comparte entre clientes. | `PruebasSesion` |
| Extremo a extremo con Page Object (Sesión 07) | Navegador real, esperas explícitas sobre atributos del DOM, sin `sleep`. | `test_interfaz_selenium.py` |
| Regresión | La suite completa se vuelve a ejecutar ante cada cambio. | `python manage.py test` |

## 5. Datos de prueba

Centralizados en `romanos/datos_prueba.py` y clasificados como en el plan del Entregable #1: normales, límite, negativos y de error.

| Conjunto | Cantidad |
|---|---|
| Enteros válidos | 17 |
| Enteros inválidos | 14 |
| Romanos válidos | 15 |
| Romanos inválidos | 20 |
| Desgloses verificados | 4 |
| Total | 70 |

Además, la prueba de ida y vuelta recorre los 3999 valores del rango permitido, de modo que la conversión queda comprobada en todo su dominio, no solo en una muestra.

## 6. Resultados por nivel de prueba

| Nivel | Qué cubre | Pruebas | Pasaron | Fallaron | Omitidas |
|---|---|---|---|---|---|
| Unitario | La lógica del sistema romano, sin HTTP ni navegador. | 24 | 24 | 0 | 0 |
| Integración (API) | Los recursos HTTP con el cliente de pruebas de Django: estado, cabeceras, esquema del cuerpo, valores y efectos en la sesión. | 51 | 51 | 0 | 0 |
| API por HTTP real | Un servidor escuchando en un puerto y un cliente `urllib`, como lo vería un tercero. | 6 | 6 | 0 | 0 |
| Extremo a extremo (UI) | La página en un navegador real, con el patrón Page Object. | 12 | 12 | 0 | 0 |

**Total: 93 pruebas. Pasaron 93, fallaron 0, se omitieron 0.** 

## 7. Detalle de los casos de prueba

### Unitario — `test_dominio.py`

| Clase | Prueba | Requisitos | Qué verifica | Resultado |
|---|---|---|---|---|
| PruebasDesglose | `test_cp15_desglose_de_entero_y_de_romano_coinciden` | RF-13 | CP-15 / RF-13. | Pasó |
| PruebasDesglose | `test_cp16_el_desglose_suma_el_valor_original` | RF-13 | CP-16 / RF-13. | Pasó |
| PruebasEnteroARomano | `test_cp05_convierte_los_valores_de_la_tabla` | RF-05 | CP-05 / RF-05. | Pasó |
| PruebasEnteroARomano | `test_cp06_usa_las_seis_formas_sustractivas` | RF-05 | CP-06 / RF-05. Tabla de decisión: cada forma sustractiva aparece. | Pasó |
| PruebasEnteroARomano | `test_cp07_nunca_repite_mas_de_lo_permitido` | RF-09 | CP-07 / RF-09. Ningún resultado viola los límites de repetición. | Pasó |
| PruebasEnteroARomano | `test_cp08_escribe_los_simbolos_de_mayor_a_menor` | RF-05 | CP-08 / RF-05. Los valores del desglose nunca crecen. | Pasó |
| PruebasIdaYVuelta | `test_cp17_ida_y_vuelta_en_todo_el_rango` | RF-05, RF-10, RF-11 | CP-17 / RF-05, RF-10, RF-11. 3999 comprobaciones. | Pasó |
| PruebasIdaYVuelta | `test_cp18_toda_forma_canonica_se_acepta` | RF-12 | CP-18 / RF-12. Ninguna salida del propio sistema se rechaza. | Pasó |
| PruebasMenu | `test_cp19_el_menu_tiene_las_cuatro_opciones` | RF-01 | CP-19 / RF-01. | Pasó |
| PruebasMenu | `test_cp20_acepta_las_opciones_validas` | RF-02 | CP-20 / RF-02. | Pasó |
| PruebasMenu | `test_cp21_rechaza_las_opciones_invalidas` | RF-02 | CP-21 / RF-02. Valores límite 0 y 5, y datos de error. | Pasó |
| PruebasTablaDeSimbolos | `test_cp22_siete_simbolos_y_seis_sustractivas` | RF-14 | CP-22 / RF-14. | Pasó |
| PruebasValidarEntero | `test_cp01_acepta_los_enteros_validos` | RF-04 | CP-01 / RF-04. Partición válida y valores límite 1 y 3999. | Pasó |
| PruebasValidarEntero | `test_cp02_acepta_un_entero_escrito_como_texto` | RF-04 | CP-02 / RF-04. La API recibe JSON; "1990" debe tratarse como 1990. | Pasó |
| PruebasValidarEntero | `test_cp03_rechaza_los_enteros_invalidos` | RF-04 | CP-03 / RF-04. Particiones inválidas, límites fuera y datos de error. | Pasó |
| PruebasValidarEntero | `test_cp04_valores_limite_del_rango` | RF-04 | CP-04 / RF-04. 0 y 4000 se rechazan; 1 y 3999 se aceptan. | Pasó |
| PruebasValidarEntero | `test_cp23_un_entero_con_miles_de_digitos_se_rechaza_sin_romper` | RF-04 | CP-23 / RF-04. Python no convierte cadenas de más de 4300 dígitos. | Pasó |
| PruebasValidarRomano | `test_cp09_acepta_los_romanos_validos` | RF-07, RF-10 | CP-09 / RF-07, RF-10. | Pasó |
| PruebasValidarRomano | `test_cp10_normaliza_a_mayusculas` | RF-07 | CP-10 / RF-07. | Pasó |
| PruebasValidarRomano | `test_cp11_rechaza_los_romanos_invalidos` | RF-08, RF-09, RF-12 | CP-11 / RF-08, RF-09, RF-12. Cada dato exige su código y su regla. | Pasó |
| PruebasValidarRomano | `test_cp12_informa_el_caracter_desconocido` | RF-08 | CP-12 / RF-08. El error debe decir cuál es el carácter. | Pasó |
| PruebasValidarRomano | `test_cp13_limite_de_repeticiones_consecutivas` | RF-09 | CP-13 / RF-09. Valores límite: 3 vs 4 para I/X/C/M y 1 vs 2 para V/L/D. | Pasó |
| PruebasValidarRomano | `test_cp14_la_forma_no_canonica_propone_la_correcta` | RF-11, RF-12 | CP-14 / RF-11, RF-12. | Pasó |
| PruebasValidarRomano | `test_cp24_la_i_turca_sin_punto_no_se_convierte_en_i` | RF-07, RF-08 | CP-24 / RF-07, RF-08. ``"ı".upper()`` es "I" en Python; aquí no debe serlo. | Pasó |

### Integración (API) — `test_api.py`

| Clase | Prueba | Requisitos | Qué verifica | Resultado |
|---|---|---|---|---|
| PruebasContratoDeEsquema | `test_api40_las_respuestas_correctas_cumplen_su_esquema` | RF-01, RF-03, RF-06, RF-13, RF-14, RF-16 | API-40 / RF-01, RF-03, RF-06, RF-13, RF-14, RF-16. Los siete recursos con éxito. | Pasó |
| PruebasContratoDeEsquema | `test_api41_los_valores_limite_cumplen_el_esquema` | RF-04, RF-05 | API-41 / RF-04, RF-05. 1 y 3999 son los extremos del esquema (minimum/maximum). | Pasó |
| PruebasContratoDeEsquema | `test_api42_todo_error_cumple_el_esquema_de_error` | RF-02, RF-04, RF-08, RF-09, RF-12 | API-42 / RF-02, RF-04, RF-08, RF-09, RF-12. Un error de cada tipo, mismo contrato. | Pasó |
| PruebasContratoDeEsquema | `test_api43_el_validador_detecta_un_contrato_roto` | — | API-43. Prueba de la prueba: un esquema que no detecta nada no sirve de nada. | Pasó |
| PruebasContratoHTTP | `test_api28_metodo_no_permitido` | — | API-28. GET sobre un recurso de conversión devuelve 405. | Pasó |
| PruebasContratoHTTP | `test_api29_tipo_de_contenido_invalido` | — | API-29. Un cuerpo que no es JSON devuelve 415. | Pasó |
| PruebasContratoHTTP | `test_api30_json_malformado` | — | API-30. Un JSON roto devuelve 400 y no una traza del servidor. | Pasó |
| PruebasContratoHTTP | `test_api31_cuerpo_que_no_es_objeto` | — | API-31. Una lista JSON no es una petición válida. | Pasó |
| PruebasContratoHTTP | `test_api32_cuerpo_vacio` | — | API-32. Se declara JSON pero no se envía nada. | Pasó |
| PruebasContratoHTTP | `test_api33_recurso_inexistente` | — | API-33. Una ruta desconocida devuelve 404 en JSON. | Pasó |
| PruebasContratoHTTP | `test_api34_ninguna_entrada_invalida_rompe_el_servidor` | — | API-34. Objetivo de seguridad: 0 errores no controlados (5xx). | Pasó |
| PruebasContratoHTTP | `test_api35_los_acentos_viajan_sin_escapar` | — | API-35. El JSON se serializa con ensure_ascii=False. | Pasó |
| PruebasEnteroARomano | `test_api07_convierte_los_enteros_validos` | RF-03, RF-05 | API-07 / RF-03, RF-05. Dirigida por datos: 17 valores normales y límite. | Pasó |
| PruebasEnteroARomano | `test_api08_acepta_el_numero_como_texto` | RF-03 | API-08 / RF-03. Un formulario web envía texto. | Pasó |
| PruebasEnteroARomano | `test_api09_rechaza_los_enteros_invalidos` | RF-04 | API-09 / RF-04. Dirigida por datos: límites fuera, decimales y letras. | Pasó |
| PruebasEnteroARomano | `test_api10_valores_limite_del_rango` | RF-04 | API-10 / RF-04. 0 y 4000 fallan; 1 y 3999 pasan. | Pasó |
| PruebasEnteroARomano | `test_api11_el_cero_se_explica_como_regla_romana` | RF-04 | API-11 / RF-04. El mensaje debe explicar por qué no se acepta el cero. | Pasó |
| PruebasEnteroARomano | `test_api12_devuelve_el_desglose` | RF-13 | API-12 / RF-13. | Pasó |
| PruebasEnteroARomano | `test_api13_exige_el_campo_numero` | RF-03 | API-13 / RF-03. | Pasó |
| PruebasInterfazWeb | `test_api36_la_pagina_de_inicio_responde` | — | API-36. | Pasó |
| PruebasInterfazWeb | `test_api39_la_pagina_identifica_al_grupo_y_a_sus_autores` | — | API-39. Un entregable sin autores no se puede calificar. | Pasó |
| PruebasMenu | `test_api03_el_menu_muestra_bienvenida_y_cuatro_opciones` | RF-01 | API-03 / RF-01. | Pasó |
| PruebasMenu | `test_api04_acepta_una_opcion_valida_y_devuelve_el_menu` | RF-02, RF-15 | API-04 / RF-02, RF-15. Tras la opción se vuelve al menú principal. | Pasó |
| PruebasMenu | `test_api05_rechaza_una_opcion_invalida` | RF-02 | API-05 / RF-02. Error y el menú se vuelve a pedir. | Pasó |
| PruebasMenu | `test_api06_exige_el_campo_opcion` | RF-02 | API-06 / RF-02. | Pasó |
| PruebasProtocoloHTTP | `test_api44_el_405_informa_los_metodos_permitidos` | — | API-44. HTTP exige la cabecera Allow en un 405; el cuerpo sigue el contrato JSON. | Pasó |
| PruebasProtocoloHTTP | `test_api45_toda_respuesta_de_error_es_json` | — | API-45. 400, 404, 405 y 415 llevan Content-Type application/json, no HTML. | Pasó |
| PruebasProtocoloHTTP | `test_api46_los_campos_extra_se_ignoran` | RF-03, RF-06 | API-46 / RF-03, RF-06. OWASP API3: un campo no previsto no debe tener efecto. | Pasó |
| PruebasProtocoloHTTP | `test_api47_los_tipos_de_los_campos_son_los_documentados` | RF-05, RF-10 | API-47 / RF-05, RF-10. El entero es un número JSON, no un texto; el romano, un texto. | Pasó |
| PruebasProtocoloHTTP | `test_api48_booleanos_y_decimales_no_son_enteros` | RF-04 | API-48 / RF-04. True no debe aceptarse como 1 ni 7.0 como 7 por accidente de tipos. | Pasó |
| PruebasProtocoloHTTP | `test_api49_repetir_la_misma_conversion_da_el_mismo_resultado` | RF-05, RF-10 | API-49 / RF-05, RF-10. Idempotencia: la conversión no depende de cuántas veces se pida. | Pasó |
| PruebasProtocoloHTTP | `test_api50_las_consultas_no_cambian_el_estado` | RF-01, RF-14, RF-16 | API-50 / RF-01, RF-14, RF-16. Los GET son seguros: repetirlos no altera el contador. | Pasó |
| PruebasProtocoloHTTP | `test_api51_los_errores_no_filtran_detalles_internos` | — | API-51. Seguridad: ni trazas de Python ni rutas de archivos en los mensajes de error. | Pasó |
| PruebasRomanoAEntero | `test_api14_convierte_los_romanos_validos` | RF-06, RF-07, RF-10 | API-14 / RF-06, RF-07, RF-10. | Pasó |
| PruebasRomanoAEntero | `test_api15_acepta_minusculas` | RF-07 | API-15 / RF-07. | Pasó |
| PruebasRomanoAEntero | `test_api16_rechaza_los_romanos_invalidos` | RF-08, RF-09, RF-12 | API-16 / RF-08, RF-09, RF-12. Dirigida por datos: 20 entradas. | Pasó |
| PruebasRomanoAEntero | `test_api17_indica_el_caracter_desconocido` | RF-08 | API-17 / RF-08. El mensaje debe señalar el carácter. | Pasó |
| PruebasRomanoAEntero | `test_api18_indica_la_repeticion_excesiva` | RF-09 | API-18 / RF-09. | Pasó |
| PruebasRomanoAEntero | `test_api19_explica_la_forma_no_canonica` | RF-11, RF-12 | API-19 / RF-11, RF-12. Se informa la forma correcta. | Pasó |
| PruebasRomanoAEntero | `test_api20_devuelve_el_desglose_con_formas_sustractivas` | RF-13 | API-20 / RF-13. | Pasó |
| PruebasRomanoAEntero | `test_api21_exige_el_campo_romano` | RF-06 | API-21 / RF-06. | Pasó |
| PruebasSalud | `test_api01_salud_responde` | — | API-01. GET /api/v1/salud/ devuelve 200. | Pasó |
| PruebasSalud | `test_api02_rutas_con_nombre` | — | API-02. Las rutas están registradas con su nombre. | Pasó |
| PruebasSesion | `test_api23_la_sesion_empieza_en_cero` | RF-16 | API-23 / RF-16. | Pasó |
| PruebasSesion | `test_api24_cada_conversion_exitosa_suma_una` | RF-16 | API-24 / RF-16. | Pasó |
| PruebasSesion | `test_api25_una_conversion_fallida_no_suma` | RF-16 | API-25 / RF-16. Un error no es una conversión realizada. | Pasó |
| PruebasSesion | `test_api26_salir_informa_el_total_y_reinicia` | RF-16 | API-26 / RF-16. | Pasó |
| PruebasSesion | `test_api27_las_sesiones_son_independientes` | RF-16 | API-27 / RF-16. Dos clientes no comparten el contador. | Pasó |
| PruebasSimbolos | `test_api22_lista_simbolos_y_formas_sustractivas` | RF-14 | API-22 / RF-14. | Pasó |
| PruebasVolverAlMenu | `test_api37_tras_una_conversion_el_menu_sigue_disponible` | RF-15 | API-37 / RF-15. Y la sesión conserva lo hecho hasta ahora. | Pasó |
| PruebasVolverAlMenu | `test_api38_tras_un_error_se_puede_reintentar` | RF-02, RF-04, RF-15 | API-38 / RF-02, RF-04, RF-15. El error no deja la sesión inservible. | Pasó |

### API por HTTP real — `test_http_real.py`

| Clase | Prueba | Requisitos | Qué verifica | Resultado |
|---|---|---|---|---|
| PruebasHTTPReal | `test_http01_el_servicio_responde_por_la_red` | — | HTTP-01. GET /salud/ por un socket real: estado, cabecera y cuerpo. | Pasó |
| PruebasHTTPReal | `test_http02_conversion_de_ida_y_vuelta_por_http` | RF-05, RF-10 | HTTP-02 / RF-05, RF-10. 1994 → MCMXCIV → 1994, dos peticiones reales. | Pasó |
| PruebasHTTPReal | `test_http03_los_errores_viajan_con_su_codigo_de_estado` | RF-04, RF-09 | HTTP-03 / RF-04, RF-09. 400, 404, 405 y 415 llegan al cliente como tales. | Pasó |
| PruebasHTTPReal | `test_http04_el_405_trae_la_cabecera_allow_por_la_red` | — | HTTP-04. La cabecera Allow sale realmente del servidor, no solo del objeto de respuesta. | Pasó |
| PruebasHTTPReal | `test_http05_un_numero_gigante_no_tumba_el_servidor` | RF-04 | HTTP-05 / RF-04. Tras la entrada hostil el servicio sigue respondiendo (sin 5xx). | Pasó |
| PruebasHTTPReal | `test_http06_la_sesion_viaja_en_una_cookie_firmada` | RF-16 | HTTP-06 / RF-16. La cookie de sesión sale con HttpOnly y la sesión de otro cliente es otra. | Pasó |

### Extremo a extremo (UI) — `test_interfaz_selenium.py`

| Clase | Prueba | Requisitos | Qué verifica | Resultado |
|---|---|---|---|---|
| PruebasInterfazWeb | `test_ui01_muestra_la_bienvenida_y_las_cuatro_opciones` | RF-01 | UI-01 / RF-01. | Pasó |
| PruebasInterfazWeb | `test_ui02_rechaza_una_opcion_que_no_existe` | RF-02 | UI-02 / RF-02. Se muestra el error y se sigue en el menú. | Pasó |
| PruebasInterfazWeb | `test_ui03_vuelve_al_menu_despues_de_cada_opcion` | RF-15 | UI-03 / RF-15. | Pasó |
| PruebasInterfazWeb | `test_ui04_convierte_un_entero_y_muestra_el_desglose` | RF-05, RF-13 | UI-04 / RF-05, RF-13. | Pasó |
| PruebasInterfazWeb | `test_ui05_muestra_el_error_de_rango_y_su_regla` | RF-04 | UI-05 / RF-04. | Pasó |
| PruebasInterfazWeb | `test_ui06_convierte_un_romano_escrito_en_minusculas` | RF-07, RF-10 | UI-06 / RF-07, RF-10. | Pasó |
| PruebasInterfazWeb | `test_ui07_muestra_el_error_de_repeticion_excesiva` | RF-09 | UI-07 / RF-09. | Pasó |
| PruebasInterfazWeb | `test_ui08_explica_la_forma_no_canonica` | RF-11, RF-12 | UI-08 / RF-11, RF-12. | Pasó |
| PruebasInterfazWeb | `test_ui09_muestra_los_simbolos_y_las_formas_sustractivas` | RF-14 | UI-09 / RF-14. Siete símbolos más seis formas sustractivas. | Pasó |
| PruebasInterfazWeb | `test_ui10_el_contador_cuenta_solo_las_conversiones_exitosas` | RF-16 | UI-10 / RF-16. | Pasó |
| PruebasInterfazWeb | `test_ui11_al_salir_se_informa_el_total_de_conversiones` | RF-16 | UI-11 / RF-16. | Pasó |
| PruebasInterfazWeb | `test_ui12_tras_salir_se_puede_empezar_de_nuevo` | RF-16 | UI-12 / RF-16. Salir cierra la sesión, pero no deja la página sin salida. | Pasó |

## 8. Matriz de trazabilidad

| Requisito | Descripción | Pruebas | Nº | Estado |
|---|---|---|---|---|
| RF-01 | Mostrar bienvenida y el menú con las cuatro opciones al iniciar. | `test_api40_las_respuestas_correctas_cumplen_su_esquema`, `test_api03_el_menu_muestra_bienvenida_y_cuatro_opciones`, `test_api50_las_consultas_no_cambian_el_estado`, `test_ui01_muestra_la_bienvenida_y_las_cuatro_opciones`, `test_cp19_el_menu_tiene_las_cuatro_opciones` | 5 | Verificado |
| RF-02 | Mostrar error y volver a pedir la opción cuando no corresponda al menú. | `test_api42_todo_error_cumple_el_esquema_de_error`, `test_api04_acepta_una_opcion_valida_y_devuelve_el_menu`, `test_api05_rechaza_una_opcion_invalida`, `test_api06_exige_el_campo_opcion`, `test_api38_tras_un_error_se_puede_reintentar`, `test_ui02_rechaza_una_opcion_que_no_existe`, `test_cp20_acepta_las_opciones_validas`, `test_cp21_rechaza_las_opciones_invalidas` | 8 | Verificado |
| RF-03 | Solicitar un número entero en la opción de entero a romano. | `test_api40_las_respuestas_correctas_cumplen_su_esquema`, `test_api07_convierte_los_enteros_validos`, `test_api08_acepta_el_numero_como_texto`, `test_api13_exige_el_campo_numero`, `test_api46_los_campos_extra_se_ignoran` | 5 | Verificado |
| RF-04 | Mostrar error y volver a pedir si no es un entero entre 1 y 3999. | `test_api41_los_valores_limite_cumplen_el_esquema`, `test_api42_todo_error_cumple_el_esquema_de_error`, `test_api09_rechaza_los_enteros_invalidos`, `test_api10_valores_limite_del_rango`, `test_api11_el_cero_se_explica_como_regla_romana`, `test_api48_booleanos_y_decimales_no_son_enteros`, `test_api38_tras_un_error_se_puede_reintentar`, `test_http03_los_errores_viajan_con_su_codigo_de_estado`, `test_http05_un_numero_gigante_no_tumba_el_servidor`, `test_ui05_muestra_el_error_de_rango_y_su_regla`, `test_cp01_acepta_los_enteros_validos`, `test_cp02_acepta_un_entero_escrito_como_texto`, `test_cp03_rechaza_los_enteros_invalidos`, `test_cp04_valores_limite_del_rango`, `test_cp23_un_entero_con_miles_de_digitos_se_rechaza_sin_romper` | 15 | Verificado |
| RF-05 | Convertir el entero a romano con los siete símbolos y las seis formas sustractivas, de mayor a menor. | `test_api41_los_valores_limite_cumplen_el_esquema`, `test_api07_convierte_los_enteros_validos`, `test_api47_los_tipos_de_los_campos_son_los_documentados`, `test_api49_repetir_la_misma_conversion_da_el_mismo_resultado`, `test_http02_conversion_de_ida_y_vuelta_por_http`, `test_ui04_convierte_un_entero_y_muestra_el_desglose`, `test_cp05_convierte_los_valores_de_la_tabla`, `test_cp06_usa_las_seis_formas_sustractivas`, `test_cp08_escribe_los_simbolos_de_mayor_a_menor`, `test_cp17_ida_y_vuelta_en_todo_el_rango` | 10 | Verificado |
| RF-06 | Solicitar un número romano en la opción de romano a entero. | `test_api40_las_respuestas_correctas_cumplen_su_esquema`, `test_api46_los_campos_extra_se_ignoran`, `test_api14_convierte_los_romanos_validos`, `test_api21_exige_el_campo_romano` | 4 | Verificado |
| RF-07 | Convertir a mayúsculas las letras del número romano antes de validarlo. | `test_api14_convierte_los_romanos_validos`, `test_api15_acepta_minusculas`, `test_ui06_convierte_un_romano_escrito_en_minusculas`, `test_cp09_acepta_los_romanos_validos`, `test_cp10_normaliza_a_mayusculas`, `test_cp24_la_i_turca_sin_punto_no_se_convierte_en_i` | 6 | Verificado |
| RF-08 | Mostrar error indicando el carácter desconocido y volver a pedir el número. | `test_api42_todo_error_cumple_el_esquema_de_error`, `test_api16_rechaza_los_romanos_invalidos`, `test_api17_indica_el_caracter_desconocido`, `test_cp11_rechaza_los_romanos_invalidos`, `test_cp12_informa_el_caracter_desconocido`, `test_cp24_la_i_turca_sin_punto_no_se_convierte_en_i` | 6 | Verificado |
| RF-09 | Mostrar error indicando la repetición excesiva y volver a pedir el número. | `test_api42_todo_error_cumple_el_esquema_de_error`, `test_api16_rechaza_los_romanos_invalidos`, `test_api18_indica_la_repeticion_excesiva`, `test_http03_los_errores_viajan_con_su_codigo_de_estado`, `test_ui07_muestra_el_error_de_repeticion_excesiva`, `test_cp07_nunca_repite_mas_de_lo_permitido`, `test_cp11_rechaza_los_romanos_invalidos`, `test_cp13_limite_de_repeticiones_consecutivas` | 8 | Verificado |
| RF-10 | Calcular el valor sumando cada símbolo y restándolo si le sigue uno mayor. | `test_api47_los_tipos_de_los_campos_son_los_documentados`, `test_api49_repetir_la_misma_conversion_da_el_mismo_resultado`, `test_api14_convierte_los_romanos_validos`, `test_http02_conversion_de_ida_y_vuelta_por_http`, `test_ui06_convierte_un_romano_escrito_en_minusculas`, `test_cp17_ida_y_vuelta_en_todo_el_rango`, `test_cp09_acepta_los_romanos_validos` | 7 | Verificado |
| RF-11 | Volver a convertir a romano el valor calculado y comparar con lo escrito. | `test_api19_explica_la_forma_no_canonica`, `test_ui08_explica_la_forma_no_canonica`, `test_cp17_ida_y_vuelta_en_todo_el_rango`, `test_cp14_la_forma_no_canonica_propone_la_correcta` | 4 | Verificado |
| RF-12 | Mostrar error de forma incorrecta y volver a pedir cuando la comparación difiera. | `test_api42_todo_error_cumple_el_esquema_de_error`, `test_api16_rechaza_los_romanos_invalidos`, `test_api19_explica_la_forma_no_canonica`, `test_ui08_explica_la_forma_no_canonica`, `test_cp18_toda_forma_canonica_se_acepta`, `test_cp11_rechaza_los_romanos_invalidos`, `test_cp14_la_forma_no_canonica_propone_la_correcta` | 7 | Verificado |
| RF-13 | Mostrar el resultado junto con su desglose como suma de valores. | `test_api40_las_respuestas_correctas_cumplen_su_esquema`, `test_api12_devuelve_el_desglose`, `test_api20_devuelve_el_desglose_con_formas_sustractivas`, `test_ui04_convierte_un_entero_y_muestra_el_desglose`, `test_cp15_desglose_de_entero_y_de_romano_coinciden`, `test_cp16_el_desglose_suma_el_valor_original` | 6 | Verificado |
| RF-14 | Mostrar los siete símbolos y las seis formas sustractivas con su valor. | `test_api40_las_respuestas_correctas_cumplen_su_esquema`, `test_api50_las_consultas_no_cambian_el_estado`, `test_api22_lista_simbolos_y_formas_sustractivas`, `test_ui09_muestra_los_simbolos_y_las_formas_sustractivas`, `test_cp22_siete_simbolos_y_seis_sustractivas` | 5 | Verificado |
| RF-15 | Volver al menú principal después de completar cada opción. | `test_api04_acepta_una_opcion_valida_y_devuelve_el_menu`, `test_api37_tras_una_conversion_el_menu_sigue_disponible`, `test_api38_tras_un_error_se_puede_reintentar`, `test_ui03_vuelve_al_menu_despues_de_cada_opcion` | 4 | Verificado |
| RF-16 | Mostrar la cantidad de conversiones de la sesión y cerrar al elegir salir. | `test_api40_las_respuestas_correctas_cumplen_su_esquema`, `test_api50_las_consultas_no_cambian_el_estado`, `test_api23_la_sesion_empieza_en_cero`, `test_api24_cada_conversion_exitosa_suma_una`, `test_api25_una_conversion_fallida_no_suma`, `test_api26_salir_informa_el_total_y_reinicia`, `test_api27_las_sesiones_son_independientes`, `test_http06_la_sesion_viaja_en_una_cookie_firmada`, `test_ui10_el_contador_cuenta_solo_las_conversiones_exitosas`, `test_ui11_al_salir_se_informa_el_total_de_conversiones`, `test_ui12_tras_salir_se_puede_empezar_de_nuevo` | 11 | Verificado |

**Cobertura de requisitos: 16 de 16 (100 %).**

## 9. Hallazgos

Los cinco defectos del Entregable #1 se encontraron y cerraron sobre la versión de consola. Al probar la API como cliente externo (Sesión 10) aparecieron **cuatro defectos más, ya corregidos y con su prueba de regresión**:

| # | Defecto | Cómo se encontró | Corrección | Prueba |
|---|---|---|---|---|
| A-1 | Un número de más de 4300 dígitos (en texto o como número JSON) producía HTTP 500: Python se niega a convertirlo y la excepción no se capturaba. | Entrada hostil de 5000 dígitos desde `Invoke-WebRequest`. | `validar_entero` y `_leer_cuerpo` responden 400. | `test_cp23`, `test_api34`, `test_http05` |
| A-2 | `'ı'` (i turca sin punto) se aceptaba como la letra `I`, porque `str.upper()` la convierte. | Sondeo exploratorio de caracteres Unicode. | La normalización pasa a mayúsculas solo las letras ASCII. | `test_cp24` |
| A-3 | Un 405 devolvía cuerpo vacío y `text/html`, contra la promesa de que toda respuesta es JSON. | Revisión de cabeceras de las respuestas de error. | Decorador `metodos_permitidos`: JSON de error y cabecera `Allow`. | `test_api44`, `test_api45`, `test_http04` |
| A-4 | Con un navegador instalado, las 12 pruebas de Selenium terminaban con `ImproperlyConfigured` al vaciar una base de datos inexistente. Sin navegador se omitían y nadie lo notaba. | Ejecución completa en una máquina con Chrome. | `databases = set()` en la clase de pruebas de interfaz. | Las 12 pruebas `test_ui01`…`test_ui12` |

Observaciones anotadas como riesgo para una próxima versión:

1. La validación del entero usa `\d` en su expresión regular, que en Python acepta dígitos de cualquier alfabeto; `'१९९०'` se interpreta como 1990. No incumple ningún requisito escrito y se documenta como supuesto, pero convendría usar `[0-9]`.

2. Los recursos de la API están marcados con `csrf_exempt` para poder consumirlos con `curl` y desde las pruebas. Es aceptable porque no hay autenticación ni datos personales, pero habría que revisarlo si la aplicación creciera.

3. No se mide el tiempo de respuesta: el enunciado no fija ningún umbral y, según la guía de la Sesión 10, una medida sin requisito solo produce pruebas frágiles.

4. No hay pruebas de autenticación ni autorización (códigos 401/403) porque la aplicación no tiene usuarios; está declarado fuera del alcance.

## 10. Criterios de aceptación

| Criterio | Meta | Valor obtenido | ¿Cumple? |
|---|---|---|---|
| Pruebas que pasan de las ejecutadas | 100 % | 100.0 % | Sí |
| Cobertura de requisitos | 100 % | 100 % | Sí |
| Respuestas 5xx ante entradas inválidas | 0 | 0 | Sí |

## 11. Conclusión

Se ejecutaron **93 pruebas** repartidas en tres niveles (unitario, integración de la API y extremo a extremo), que cubren los **16 de 16 requisitos** del enunciado. Pasaron 93 y se omitieron 0 por falta de navegador en el equipo de ejecución; ninguna falló. La API cumple los requisitos verificables y se considera apta para entregar.
