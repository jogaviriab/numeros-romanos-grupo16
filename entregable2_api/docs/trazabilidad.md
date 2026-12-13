# Matriz de trazabilidad — Requisitos frente a pruebas

> Archivo generado por `herramientas/generar_informe.py` ejecutando la suite.
> No editar a mano.

Pruebas analizadas: **93**. Requisitos cubiertos: **16 de 16**.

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

## Pruebas de soporte (no asociadas a un requisito funcional)

Verifican el contrato HTTP de la API, no una regla del dominio.

- `PruebasContratoDeEsquema.test_api43_el_validador_detecta_un_contrato_roto`
- `PruebasContratoHTTP.test_api28_metodo_no_permitido`
- `PruebasContratoHTTP.test_api29_tipo_de_contenido_invalido`
- `PruebasContratoHTTP.test_api30_json_malformado`
- `PruebasContratoHTTP.test_api31_cuerpo_que_no_es_objeto`
- `PruebasContratoHTTP.test_api32_cuerpo_vacio`
- `PruebasContratoHTTP.test_api33_recurso_inexistente`
- `PruebasContratoHTTP.test_api34_ninguna_entrada_invalida_rompe_el_servidor`
- `PruebasContratoHTTP.test_api35_los_acentos_viajan_sin_escapar`
- `PruebasInterfazWeb.test_api36_la_pagina_de_inicio_responde`
- `PruebasInterfazWeb.test_api39_la_pagina_identifica_al_grupo_y_a_sus_autores`
- `PruebasProtocoloHTTP.test_api44_el_405_informa_los_metodos_permitidos`
- `PruebasProtocoloHTTP.test_api45_toda_respuesta_de_error_es_json`
- `PruebasProtocoloHTTP.test_api51_los_errores_no_filtran_detalles_internos`
- `PruebasSalud.test_api01_salud_responde`
- `PruebasSalud.test_api02_rutas_con_nombre`
- `PruebasHTTPReal.test_http01_el_servicio_responde_por_la_red`
- `PruebasHTTPReal.test_http04_el_405_trae_la_cabecera_allow_por_la_red`
