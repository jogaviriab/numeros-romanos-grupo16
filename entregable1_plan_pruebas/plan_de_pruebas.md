# Plan de pruebas: Números romanos

**Grupo 16** · Versión del plan: 1.0 · Estado: Aprobado · Aprobado por: Gerente del proyecto (simulado) · Fecha: 2026-10-30

## 1. Introducción

Este plan describe las pruebas de la aplicación Números romanos, que convierte enteros del 1 al 3999 a números romanos y números romanos a enteros, usando los siete símbolos y las seis formas sustractivas del sistema clásico.

| Requisito | Crítico | Descripción |
|---|---|---|
| RF-01 | No | Mostrar un mensaje de bienvenida y un menú con las opciones de entero a romano, romano a entero, ver los símbolos y salir. |
| RF-02 | No | Mostrar error y volver a pedir la opción cuando el valor no corresponda a ninguna opción del menú. |
| RF-03 | No | Solicitar un número entero en la opción de entero a romano. |
| RF-04 | Sí | Mostrar error y volver a pedir el número cuando no sea un entero entre 1 y 3999. |
| RF-05 | Sí | Convertir el entero a romano usando los siete símbolos y las seis formas sustractivas, de mayor a menor valor. |
| RF-06 | No | Solicitar un número romano en la opción de romano a entero. |
| RF-07 | Sí | Convertir a mayúsculas las letras del número romano antes de validarlo. |
| RF-08 | Sí | Mostrar error indicando el carácter desconocido y volver a pedir el número. |
| RF-09 | Sí | Mostrar error indicando la repetición excesiva y volver a pedir el número. |
| RF-10 | Sí | Calcular el valor sumando cada símbolo y restándolo cuando le siga uno mayor. |
| RF-11 | Sí | Volver a convertir a romano el valor calculado y compararlo con lo escrito. |
| RF-12 | Sí | Mostrar error de forma incorrecta y volver a pedir cuando la comparación difiera. |
| RF-13 | No | Mostrar el resultado de cada conversión junto con su desglose. |
| RF-14 | No | Mostrar los siete símbolos y las seis formas sustractivas con su valor. |
| RF-15 | No | Volver al menú principal después de completar cada opción. |
| RF-16 | No | Mostrar la cantidad de conversiones de la sesión y cerrar al elegir salir. |

**Dentro del alcance:** Menú y navegación; Validación del entero; Conversión de entero a romano; Validación del romano; Conversión de romano a entero; Desglose y tabla de símbolos; Contador de la sesión.

**Fuera del alcance:** Números mayores que 3999; Notación con barra superior (vinculum); Interfaz gráfica de escritorio; Teclado y pantalla reales (input y print); Rendimiento con miles de usuarios; Guardar el historial en disco; Pruebas de seguridad de red y datos personales; Traducción a otros idiomas.

**Supuestos:** la aplicación ignora los espacios al inicio y al final de lo que escribe el usuario; solo las letras ASCII se pasan a mayúscula (RF-07); la interacción con `input()` y `print()` se simula y se prueba la lógica, no la terminal.

## 2. Objetivos de prueba

| Objetivo | Métrica y meta |
|---|---|
| Cada requisito RF-01 a RF-16 tiene al menos un caso de prueba que pasa. | Cobertura de requisitos = 100 % |
| Encontrar los defectos de la versión 1.0 antes de entregarla. | Defectos registrados y analizados = 100 % de los casos fallidos |
| Las dos conversiones son correctas en todo el rango 1..3999. | Casos de conversión que pasan = 100 % |
| La versión que se entrega pasa casi todos los casos diseñados. | Casos que pasan >= 95 % |
| Los riesgos con RPN alto tienen casos de prueba de prioridad alta. | Riesgos de nivel alto cubiertos = 100 % |
| La aplicación no maneja datos personales. Se verifica que ninguna entrada inválida produzca un error no controlado. | Excepciones no controladas con entradas inválidas = 0 |
| Cada entrada inválida recibe un mensaje que explica cuál regla no se cumple. | Errores sin mensaje explicativo = 0 |

## 3. Enfoque de pruebas

| Enfoque | ¿Se usa? | Justificación |
|---|---|---|
| Caja negra | Sí | Los 16 requisitos son claros; de ellos sale la mayoría de los casos |
| Caja blanca | Sí | La tabla de conversión y el bucle de repeticiones son cortos: leerlos revela riesgos |
| Caja gris | Parcial | Se usa el atributo conversiones de la aplicación para verificar el RF-16 |
| Manual | Parcial | Solo para la sesión simulada de la sección 1 y la sesión exploratoria |
| Automatizado | Sí | Las pruebas son rápidas y se repiten en cada versión (unittest) |
| Exploratorio | Parcial | Una sesión corta con entradas raras: espacios, acentos, cadenas muy largas |
| Regresión | Sí | Se repiten los 33 casos sobre la versión corregida, no solo los que fallaron |

**Roles:** el analista diseña, automatiza y ejecuta; el desarrollador corrige; el líder aprueba.

## 4. Cronograma

| ID | Actividad | Responsable | Depende de | Inicio | Fin |
|---|---|---|---|---|---|
| A1 | Planificar y analizar riesgos | Analista | - | 2026-11-02 | 2026-11-02 |
| A2 | Diseñar casos de prueba | Analista | A1 | 2026-11-03 | 2026-11-04 |
| A3 | Preparar datos de prueba | Analista | A2 | 2026-11-05 | 2026-11-05 |
| A4 | Automatizar pruebas con unittest | Analista | A2 | 2026-11-05 | 2026-11-06 |
| A5 | Ejecutar pruebas sobre la v1.0 | Analista | A3, A4 | 2026-11-09 | 2026-11-09 |
| A6 | Corregir defectos (v1.1) | Desarrollador | A5 | 2026-11-10 | 2026-11-11 |
| A7 | Regresión y verificación | Analista | A6 | 2026-11-12 | 2026-11-12 |
| A8 | Construir y probar la API (Entregable #2) | Desarrollador | A7 | 2026-11-13 | 2026-11-16 |
| A9 | Informe y cierre | Líder | A8 | 2026-11-17 | 2026-11-17 |

Esfuerzo planeado: 68 horas (bottom-up 68 h, PERT 68.3 h). Presupuesto: 3,416,667 COP. Duración: 12 días hábiles.

## 5. Entorno de pruebas

Hardware: un computador personal. Software: Python 3, unittest y Jupyter o Google Colab. Para el Entregable #2 se añaden Django 4.2 y Selenium. Red: solo el servidor local.

## 6. Datos de prueba

Fuente: generador con semilla fija (2026), tabla de referencia de 23 pares escritos a mano y valores elegidos con las técnicas de diseño.

| Conjunto | Normal | Límite | Negativo | Error | Total |
|---|---|---|---|---|---|
| Enteros | 6 | 6 | 3 | 6 | 21 |
| Romanos | 7 | 5 | 5 | 5 | 22 |

## 7. Casos de prueba

| ID | Objetivo | Técnica | Req. | Prior. | Esperado | v1.0 | v1.1 |
|---|---|---|---|---|---|---|---|
| CP-01 | Mostrar la bienvenida y las cuatro opciones | Requisitos | RF-01 | Media | Texto con bienvenida y 4 opciones | Pasó | Pasó |
| CP-02 | Aceptar las opciones válidas del menú | Equivalencia (válida) | RF-02 | Media | Se activa la acción correspondiente | Pasó | Pasó |
| CP-03 | Rechazar las opciones inválidas | Valor límite | RF-02 | Media | Error opcion_invalida y se vuelve a pedir | Pasó | Pasó |
| CP-04 | Volver al menú después de cada opción | Requisitos | RF-15 | Baja | La pantalla vuelve a ser el menú | Pasó | Pasó |
| CP-05 | Aceptar el entero escrito como texto | Equivalencia (válida) | RF-03 | Media | Se interpreta como 1990 | Pasó | Pasó |
| CP-06 | Aceptar los límites del rango | Valor límite | RF-04 | Alta | Aceptados | Pasó | Pasó |
| CP-07 | Rechazar los valores fuera del rango | Valor límite | RF-04 | Alta | Error fuera_de_rango | Falló | Pasó |
| CP-08 | Rechazar decimales y letras | Equivalencia (inválida) | RF-04 | Alta | Error tipo_invalido | Pasó | Pasó |
| CP-09 | Convertir los valores de la tabla de referencia | Tabla de decisión | RF-05 | Alta | El romano coincide | Falló | Pasó |
| CP-10 | Usar las seis formas sustractivas | Tabla de decisión | RF-05 | Alta | IV, IX, XL, XC, CD, CM | Falló | Pasó |
| CP-11 | Escribir los símbolos de mayor a menor | Caja blanca | RF-05 | Media | Los valores del desglose nunca crecen | Pasó | Pasó |
| CP-12 | Convertir el límite superior | Valor límite | RF-05 | Alta | MMMCMXCIX | Falló | Pasó |
| CP-13 | Ninguna salida repite de más | Caja blanca | RF-09 | Alta | Ninguna repetición excede el máximo | Falló | Pasó |
| CP-14 | Rechazar un romano vacío | Valor límite | RF-06 | Media | Error vacio | Pasó | Pasó |
| CP-15 | Aceptar minúsculas y espacios | Equivalencia (válida) | RF-07 | Alta | Se normaliza a mayúsculas | Pasó | Pasó |
| CP-16 | Rechazar un carácter desconocido e indicarlo | Equivalencia (inválida) | RF-08 | Alta | Error caracter_desconocido indicando el carácter | Pasó | Pasó |
| CP-17 | Rechazar la repetición excesiva | Valor límite | RF-09 | Alta | Error repeticion_excesiva | Falló | Pasó |
| CP-18 | Calcular el valor restando cuando corresponde | Tabla de decisión | RF-10 | Alta | 4, 9, 14, 40, 1990 | Falló | Pasó |
| CP-19 | Calcular el valor cuando solo hay sumas | Tabla de decisión | RF-10 | Alta | 3, 15, 2012 | Pasó | Pasó |
| CP-20 | Aceptar toda forma canónica de referencia | Requisitos | RF-11 | Alta | Todos aceptados con su valor | Falló | Pasó |
| CP-21 | Rechazar las formas no canónicas | Equivalencia (inválida) | RF-12 | Alta | Error forma_no_canonica | Pasó | Pasó |
| CP-22 | El error de forma propone la escritura correcta | Requisitos | RF-12 | Media | valor 99 y forma correcta XCIX | Falló | Pasó |
| CP-23 | Desglosar el resultado de un entero | Requisitos | RF-13 | Media | 1000 + 900 + 90 | Falló | Pasó |
| CP-24 | El desglose del romano coincide con el del entero | Requisitos | RF-13 | Media | Son iguales | Falló | Pasó |
| CP-25 | El desglose suma el valor original | Caja blanca | RF-13 | Baja | La suma es el valor | Pasó | Pasó |
| CP-26 | Mostrar los siete símbolos con su valor | Requisitos | RF-14 | Media | 7 símbolos con su valor | Pasó | Pasó |
| CP-27 | Mostrar las seis formas sustractivas | Requisitos | RF-14 | Media | 6 formas con su valor | Pasó | Pasó |
| CP-28 | El contador inicia en cero | Caja gris | RF-16 | Baja | 0 | Pasó | Pasó |
| CP-29 | Cada conversión exitosa suma una | Caja gris | RF-16 | Media | El contador llega a 2 | Pasó | Pasó |
| CP-30 | Una conversión fallida no suma | Caja gris | RF-16 | Alta | El contador queda en 1 | Falló | Pasó |
| CP-31 | Salir informa el total de conversiones | Requisitos | RF-16 | Media | El mensaje dice 3 conversiones | Pasó | Pasó |
| CP-32 | Salir cierra la aplicación | Requisitos | RF-16 | Media | La aplicación queda inactiva | Pasó | Pasó |
| CP-33 | Ida y vuelta en todo el rango | Caja blanca | RF-11 | Media | Se recupera el mismo número | Pasó | Pasó |

## 8. Automatización

Herramienta: unittest. Se automatizaron 33 de 33 casos (100 %). Las mismas pruebas se usan para la regresión de cada versión. La API del Entregable #2 añade 93 pruebas más (24 unitarias, 51 de la API con el cliente de Django, 6 por HTTP real y 12 de interfaz con Selenium).

## 9. Riesgos y problemas

| ID | Modo de fallo | Req. | RPN | Nivel |
|---|---|---|---|---|
| R-01 | No se usan las formas sustractivas al convertir | RF-05 | 252 | Alto |
| R-02 | El valor del romano se suma sin restar | RF-10 | 216 | Alto |
| R-03 | No se detecta la repetición excesiva | RF-09 | 210 | Alto |
| R-04 | Error en los límites del rango | RF-04 | 210 | Alto |
| R-05 | No se verifica la forma canónica | RF-12 | 180 | Medio |
| R-06 | El contador cuenta conversiones fallidas | RF-16 | 90 | Bajo |
| R-08 | El mensaje de error no dice cuál regla se incumplió | RF-08 | 60 | Bajo |
| R-09 | Una entrada inesperada rompe la aplicación | RF-04 | 48 | Bajo |
| R-07 | No se convierte a mayúsculas antes de validar | RF-07 | 40 | Bajo |

Mitigación: los requisitos con riesgo de nivel alto tienen casos de prioridad alta (se comprueba de forma automática en la sección 8 del cuaderno).

| Defecto | Resumen | Riesgo | Severidad | Causa raíz | Estado |
|---|---|---|---|---|---|
| DEF-01 | La conversión de entero a romano no usa las formas sustractivas | R-01 | Alta | La tabla de conversión solo tiene los siete símbolos aditivos; faltan las seis formas sustractivas. | Closed |
| DEF-02 | El valor de un número romano se calcula sumando siempre | R-02 | Alta | valor_bruto suma todos los símbolos y nunca compara con el siguiente, así que no aplica la regla de la resta. | Closed |
| DEF-03 | No se valida la repetición excesiva de símbolos | R-03 | Alta | validar_romano no recorre el texto contando repeticiones consecutivas. | Closed |
| DEF-04 | Se acepta el número 0, que no existe en el sistema romano | R-04 | Alta | La comparación del límite inferior usa 0 en lugar del mínimo 1. | Closed |
| DEF-05 | El contador de la sesión suma también las conversiones fallidas | R-06 | Baja | El contador aumenta al entrar al método, antes de validar la entrada. | Closed |

## 10. Reportes y comunicación

Después de cada ejecución se entrega un informe al equipo de desarrollo y al líder del proyecto, con el formato de este documento: resultados por caso, defectos abiertos y estado de los criterios de parada. Los defectos se comunican al desarrollador en el momento del registro; el cierre lo comunica el analista tras la regresión.

**Criterios de parada acordados antes de empezar a probar:**

| Criterio | Meta | Valor en la v1.1 | ¿Cumple? |
|---|---|---|---|
| Casos que pasan | >= 95.0 % | 100.0 % | Sí |
| Requisitos críticos verificados | >= 100.0 % | 100.0 % | Sí |
| Defectos críticos abiertos | <= 0 | 0 | Sí |

## 11. Conclusión

La versión 1.0 pasó 21 de 33 casos (63.6 %) y se registraron 5 defectos, de los cuales 4 son de severidad alta. Todos fueron analizados, corregidos y verificados por regresión sin efectos secundarios. La versión 1.1 pasó 33 de 33 casos (100.0 %). Se cumplen los tres criterios de parada y se recomienda liberar la versión 1.1.

## Anexo A. Matriz de trazabilidad

Relaciona cada requisito con los casos que lo verifican y con su resultado en la versión entregada.

| Requisito | Crítico | Casos | Pasan (v1.1) | Fallan (v1.1) | Estado |
|---|---|---|---|---|---|
| RF-01 | No | CP-01 | 1 | 0 | Verificado |
| RF-02 | No | CP-02, CP-03 | 2 | 0 | Verificado |
| RF-03 | No | CP-05 | 1 | 0 | Verificado |
| RF-04 | Sí | CP-06, CP-07, CP-08 | 3 | 0 | Verificado |
| RF-05 | Sí | CP-09, CP-10, CP-11, CP-12 | 4 | 0 | Verificado |
| RF-06 | No | CP-14 | 1 | 0 | Verificado |
| RF-07 | Sí | CP-15 | 1 | 0 | Verificado |
| RF-08 | Sí | CP-16 | 1 | 0 | Verificado |
| RF-09 | Sí | CP-13, CP-17 | 2 | 0 | Verificado |
| RF-10 | Sí | CP-18, CP-19 | 2 | 0 | Verificado |
| RF-11 | Sí | CP-20, CP-33 | 2 | 0 | Verificado |
| RF-12 | Sí | CP-21, CP-22 | 2 | 0 | Verificado |
| RF-13 | No | CP-23, CP-24, CP-25 | 3 | 0 | Verificado |
| RF-14 | No | CP-26, CP-27 | 2 | 0 | Verificado |
| RF-15 | No | CP-04 | 1 | 0 | Verificado |
| RF-16 | No | CP-28, CP-29, CP-30, CP-31, CP-32 | 5 | 0 | Verificado |