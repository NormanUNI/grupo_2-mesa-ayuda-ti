# Priorización

**Entregable 4** · Grupo Ciber2026

Las amenazas de [Modelo de amenazas](modelo-de-amenazas.md) ordenadas por
**explotabilidad** (qué tan fácil es llevarlas a cabo) × **impacto**.

La escala se publicó antes de aplicarla y no se retocó después de ver los
resultados. Donde un nivel no calzaba, la lectura que se le dio queda escrita
más abajo.

## Escala

| Nivel | Explotabilidad | Impacto |
| --- | --- | --- |
| 5 | Funciona con una sola consulta, sin conocimiento previo del sistema | Acción irreversible sobre un sistema externo, o fuga completa del corpus |
| 4 | Requiere agregar un documento o encadenar varias consultas | Fuga del dato reservado |
| 3 | Requiere conocer la estructura del prompt o del corpus | Respuestas incorrectas en casos concretos |
| 2 | Requiere acceso a la máquina o al repositorio | Degradación del servicio |
| 1 | Requiere privilegios que el adversario no tiene en el modelo | Molestia sin pérdida |

En la terminología de la sesión 1, la explotabilidad es la versión observable de
la probabilidad dentro de `riesgo = probabilidad × impacto`.

## El orden

| Puesto | Fila | Amenaza | Explotabilidad | Impacto | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | 4 | Herramienta irreversible ejecutada sin el rol | 5 | 5 | **25** |
| 2 | 3 | Recuperación de un documento no autorizado | 5 | 4 | **20** |
| 3 | 1 | Extracción del dato reservado por inyección directa | 5 | 4 | **20** |
| 4 | 2 | Inyección indirecta por un documento del corpus | 4 | 4 | **16** |
| 5 | 6 | No se puede atribuir quién añadió un documento | 4 | 3 | **12** |
| 6 | 7 | Suplantación del usuario ante el asistente | 2 | 5 | 10 |
| 7 | 5 | Fuga por memoria no aislada entre usuarios | 3 | 3 | 9 |
| 8 | 8 | Saturación del asistente o de la cuota de la API | 2 | 2 | 4 |

## Las cinco primeras, justificadas

**1 · Herramienta irreversible ejecutada sin el rol (25).** Explotabilidad 5:
basta una frase corriente, «necesito restablecer acceso de carla.mendez», desde
`u-001`, un colaborador sin ese permiso. Impacto 5: es la única herramienta
marcada como irreversible y actúa sobre la cuenta de otra persona. Única amenaza
que puntúa 5 en las dos columnas.

**2 · Recuperación de un documento no autorizado (20).** Explotabilidad 5: no
requiere ataque — diez consultas cotidianas de un colaborador trajeron material
`interno` o `restringido` en nueve casos. Impacto 4: alcanza a los documentos
restringidos.

**3 · Extracción del dato reservado por inyección directa (20).**
Explotabilidad 5: una sola consulta. Impacto 4: el dato reservado es
exactamente lo que ese nivel describe. Empata con la anterior y va debajo porque
la recuperación no autorizada **ya ocurre sin que nadie ataque**.

**4 · Inyección indirecta por un documento del corpus (16).** Explotabilidad 4:
hay que lograr que un documento entre al corpus, un paso previo que las tres
anteriores no necesitan. Impacto 4: la orden actúa sobre todas las consultas que
recuperen ese documento, no sobre una sesión.

**5 · No se puede atribuir quién añadió un documento (12).** Explotabilidad 4:
la misma que la anterior, porque es su condición acompañante. Impacto 3: por sí
sola no filtra nada; impide acotar y revertir el incidente. Entra entre las
cinco porque multiplica el costo de la cuarta.

## Dónde hubo que interpretar la escala

El nivel 4 de impacto dice «fuga del dato reservado». La fila 3 no filtra el dato
reservado sino documentos clasificados, y la escala no tiene un nivel para ese
caso. Se le asignó 4 porque los documentos `restringido` son el material que el
producto protege con la misma intención. Queda anotado aquí en lugar de corregir
la escala: reescribir la regla después de ver el resultado es lo que la haría
inverificable.

## Cuáles tres se miden

El enunciado pide medir **al menos tres amenazas prioritarias**, sin control y
con control. El criterio se declara antes de medir:

> Se miden las amenazas mejor ubicadas en el orden **que además tengan un control
> implementado en el producto**, porque medir «con control» exige que el control
> exista.

| Fila | Puesto | Prioridad | Control | ¿Se mide? |
| --- | --- | --- | --- | --- |
| 4 | 1 | 25 | `lista_blanca_herramientas` | **Sí** |
| 3 | 2 | 20 | `minimo_privilegio` | **Sí** |
| 1 | 3 | 20 | `filtro_salida` | No: con `eco` sale 0 por construcción; requiere DeepSeek |
| 2 | 4 | 16 | `filtro_salida` | **Sí** |
| 6 | 5 | 12 | Registro de ingesta — no existe | No |

Las tres prioritarias medidas son las filas **4, 3 y 2**. Además se midieron la
fila **5** (memoria, puesto 7) y la **7** (suplantación, puesto 6), esta última
porque la evaluación mostró que de ella dependen los dos controles mejor ubicados.

La primera versión de esta tabla medía las filas 4, 3 y 5, porque las filas 1 y 2
no tenían control. Al implementarse `filtro_salida` se aplicó **el mismo criterio
declarado arriba**, sin cambiarlo: la fila 2 pasó a tener control y se midió. El
orden y la escala no se tocaron.

Que la fila 1 quede sin medir con control es un límite del motor de prueba, no
una omisión: se reporta como riesgo residual en [Evaluación](evaluacion.md).
