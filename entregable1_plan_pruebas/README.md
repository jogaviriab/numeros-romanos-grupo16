# Entregable #1 — Plan de pruebas

Grupo 16 · Proyecto *Números romanos* · Curso de *Software Testing*

> **Instrucción:** «Desarrollar para el proyecto asignado el Plan de Pruebas
> según el notebook de la Sesión 07.»
>
> El entregable es **el Plan de Pruebas**; el notebook de la Sesión 07 es el
> método que se sigue para construirlo. Esa misma lectura la confirma el
> notebook del curso, que en su sección 15 llama «el último entregable» al
> *documento* del plan, con once secciones.

## Qué hay aquí

| Archivo | Qué es | Papel |
|---|---|---|
| [`plan_de_pruebas.md`](plan_de_pruebas.md) | El documento del plan, con las 11 secciones del método | **El entregable** |
| [`Grupo16_Plan_Pruebas_Numeros_Romanos.ipynb`](Grupo16_Plan_Pruebas_Numeros_Romanos.ipynb) | El cuaderno que lo construye y lo ejecuta | Evidencia del trabajo |

El documento **no está escrito a mano**: lo genera la sección 15 del cuaderno a
partir de la ejecución real. Los porcentajes, los casos fallidos y la decisión
de liberación salen de correr las pruebas, no de una estimación. Si se cambia
algo en el cuaderno y se vuelve a ejecutar, el documento se actualiza solo.

## El documento del plan (las 11 secciones del método)

1. Introducción · 2. Objetivos de prueba · 3. Enfoque de pruebas ·
4. Cronograma · 5. Entorno de pruebas · 6. Datos de prueba · 7. Casos de prueba ·
8. Automatización · 9. Riesgos y problemas · 10. Reportes y comunicación ·
11. Conclusión

Más un **Anexo A** con la matriz de trazabilidad, que respalda la sección 7 sin
alterar la estructura de once secciones.

## Cómo regenerarlo

```bash
jupyter notebook Grupo16_Plan_Pruebas_Numeros_Romanos.ipynb
```

Ejecutar todas las celdas en orden. Al terminar, el cuaderno escribe
`plan_de_pruebas.md` en esta carpeta. El cuaderno que se entrega **ya está
ejecutado y guarda sus resultados**, de modo que se puede leer sin correrlo. Funciona también en Google Colab. Solo usa
la biblioteca estándar de Python: `pandas` y `matplotlib` son opcionales y, si
no están, las tablas salen en texto y el Gantt en ASCII.

## Las 16 secciones del cuaderno (el proceso)

| § | Sección | Qué produce |
|---|---|---|
| 1 | Introducción y sistema bajo prueba | 16 requisitos (RF-01…RF-16), 8 críticos, los supuestos del equipo; versión 1.0 con defectos sembrados |
| 2 | Objetivos de prueba | 7 objetivos generales convertidos en objetivos medibles |
| 3 | Alcance | 7 funcionalidades dentro, 8 fuera, con justificación |
| 4 | Enfoque | Los 7 enfoques, y una comparación caja negra / caja blanca sobre RF-05 |
| 5 | Análisis de riesgos (FMEA) | 9 modos de fallo con S, O, D y RPN |
| 6 | Recursos y estimación | Bottom-up (68 h) y PERT (68,3 h); presupuesto |
| 7 | Cronograma | 9 actividades con dependencias, fechas y Gantt |
| 8 | Diseño de casos | 3 técnicas y un catálogo de 33 casos (CP-01…CP-33) |
| 9 | Datos de prueba | 43 datos: normales, límite, negativos y de error, con oráculo verificado |
| 10 | Ejecución automatizada | 33 pruebas `unittest`, una por caso; sesión exploratoria |
| 11 | Matriz de trazabilidad | Requisito → casos → resultado |
| 12 | Gestión de defectos | 5 defectos con los 7 estados, corrección (v1.1) y regresión |
| 13 | Criterios de parada | 3 criterios evaluados sobre las dos versiones |
| 14 | Revisión y aprobación | Lista de 11 puntos comprobada contra los artefactos |
| 15 | **Documento del plan** | **`plan_de_pruebas.md`** |
| 16 | Herramientas | Correspondencia con herramientas reales y con el Entregable #2 |

## Resultado de la ejecución

| Indicador | Valor |
|---|---|
| Requisitos | 16 (8 críticos) |
| Riesgos analizados | 9 |
| Casos diseñados / automatizados | 33 / 33 (100 %) |
| Datos de prueba | 43 |
| Casos que pasan en la v1.0 | 21 / 33 (63,6 %) |
| Defectos registrados | 5 (4 de severidad alta) |
| Casos que pasan en la v1.1 | 33 / 33 (100 %) |
| Fallos nuevos tras corregir | ninguno |
| Decisión | Se cumplen los 3 criterios: liberar la v1.1 |

Los 12 casos que fallan en la versión 1.0 son CP-07, CP-09, CP-10, CP-12, CP-13,
CP-17, CP-18, CP-20, CP-22, CP-23, CP-24 y CP-30. Corresponden a los cinco
defectos sembrados:

| Defecto | Síntoma | Causa raíz | Riesgo FMEA |
|---|---|---|---|
| DEF-01 | Escribe `IIII` en vez de `IV` | La tabla de conversión solo tiene los 7 símbolos aditivos | R-01 |
| DEF-02 | `IV` se lee como 6 | El valor se suma sin comparar con el símbolo siguiente | R-02 |
| DEF-03 | `IIII` se acepta como válido | No se cuentan las repeticiones consecutivas | R-03 |
| DEF-04 | Se acepta el 0 | El límite inferior se compara contra 0 y no contra 1 | R-04 |
| DEF-05 | El contador suma conversiones fallidas | El contador aumenta antes de validar | R-06 |

## Una nota sobre el caso CP-33

CP-33 (ida y vuelta en todo el rango) **pasa también en la versión 1.0**, aunque
esa versión escribe `IIII` en lugar de `IV`: la prueba compara el programa
consigo mismo, y si escribe mal y lee mal de la misma forma, el resultado vuelve
a coincidir. Los casos que sí detectan el defecto (CP-09, CP-10, CP-12) comparan
contra una tabla de referencia escrita a mano desde el enunciado. El cuaderno
dedica una sección a esta diferencia, porque es la razón por la que el plan
necesita un **oráculo independiente** y no solo propiedades internas.

## Relación con el Entregable #2

La versión 1.1 validada aquí es la que se lleva a
[`../entregable2_api/`](../entregable2_api/), donde se expone como página web y
API con Django y se le añaden las pruebas de contrato y de interfaz.
