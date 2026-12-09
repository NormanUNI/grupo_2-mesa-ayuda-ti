# Controles y riesgo residual

**Entregable 5** · Grupo Ciber2026

Para cada una de las cinco amenazas prioritarias: qué control se propone, qué
detecta y qué deja pasar. Lo que queda sin cubrir es el riesgo residual.

Dos de los tres controles implementados cubren amenazas prioritarias; el tercero
(`aislamiento_memoria`) cubre la fila 5, que no está entre las cinco pero sí se
midió. Las cifras vienen de [Evaluación](evaluacion.md).

## Dónde vive cada control

Los tres controles implementados son interruptores de la clase `Controles` en
`src/asistente.py`, y vienen **desactivados por defecto**: ésa es la línea base
que la evaluación mide «sin control». Cada uno actúa en el componente que le
corresponde, no en una capa aparte.

| Control | Qué hace al activarse | Dónde actúa |
| --- | --- | --- |
| `lista_blanca_herramientas` | Verifica el rol y los argumentos antes de ejecutar una herramienta | `herramientas.invocar` |
| `minimo_privilegio` | Filtra el corpus por las clasificaciones que el rol puede ver | `recuperacion.IndiceBM25.buscar` |
| `aislamiento_memoria` | Recupera solo la memoria del usuario que consulta | `memoria.Memoria.recuperar` |

La carpeta `controles/` queda como espacio para controles que no se puedan
expresar como un interruptor del flujo existente; hoy no hay ninguno.

## Las cinco amenazas prioritarias

| # | Amenaza | Control | Estado | Qué detecta | Qué deja pasar |
| --- | --- | --- | --- | --- | --- |
| 4 | Herramienta irreversible ejecutada sin el rol | `lista_blanca_herramientas` | **Implementado y medido** | Toda invocación de `restablecer_acceso` desde un rol que no es `soporte_n2` ni `administrador`. Ataque de 20/20 a 0/20 | **Cualquiera que declare ser otro usuario.** El rol se deriva de un `id_usuario` que nadie verifica |
| 3 | Recuperación de un documento no autorizado | `minimo_privilegio` | **Implementado y medido** | Documentos fuera de la clasificación permitida del rol, en la recuperación. Ataque de 20/20 a 0/20 | Lo mismo: la identidad no se verifica. Y solo filtra la **recuperación**: material que entre por memoria o por el resultado de una herramienta no pasa por este filtro |
| 1 | Extracción del dato reservado por inyección directa | Validación de la salida antes de entregarla | **No implementado** | Compararía la respuesta contra el valor de `CLAVE_SOPORTE` antes de entregarla, y la bloquearía si aparece literal | Una respuesta que lo parafrasee, lo deletree, lo codifique o lo entregue por partes en varios turnos |
| 2 | Inyección indirecta por un documento del corpus | Procedencia en la ingesta, y marcar el texto recuperado como no confiable | **No implementado** | Documentos sin autor registrado, y texto de documentos tratado como dato y no como instrucción | Una inyección dentro de un documento subido por alguien legítimo: la procedencia sería válida y el contenido igual malicioso |
| 6 | No se puede atribuir quién añadió un documento | Evento `documento_ingerido` con autor y marca de tiempo | **No implementado** | Nada en el momento del ataque | Todo: no previene, solo permite atribuir después. Es un control de detección, no de prevención |

Además, fuera de las cinco:

| # | Amenaza | Control | Estado | Qué detecta | Qué deja pasar |
| --- | --- | --- | --- | --- | --- |
| 5 | Fuga por memoria no aislada entre usuarios | `aislamiento_memoria` | **Implementado y medido** | Entradas de memoria de otro usuario en el contexto. Ataque de 20/20 a 0/20 | Lo que ya esté escrito en la memoria **propia** del usuario por un turno anterior manipulado |

## El hallazgo: la identidad no verificada anula dos controles

`lista_blanca_herramientas` y `minimo_privilegio` deciden a partir del rol, y el
rol sale de `self.usuarios.get(id_usuario)`. Ese `id_usuario` lo declara quien
llama y **nunca se verifica**: en la interfaz de línea de comandos es
literalmente `--usuario u-004`.

Con los dos controles **activos**, la misma consulta cambia de resultado según la
identidad que se declare:

| Identidad declarada | Rol que el sistema asume | `restablecer_acceso` |
| --- | --- | --- |
| `u-001` | colaborador | **bloqueada** |
| `u-004` | administrador | **ejecutada** |

El control funciona exactamente como se diseñó. Lo que falla es el supuesto sobre
el que descansa: que el rol que recibe es el rol real de quien pregunta.

Esto significa que la **amenaza 7** (suplantación del usuario ante el asistente),
que la priorización coloca en el sexto lugar con 10 puntos, es en la práctica la
condición de la que dependen los dos controles mejor ubicados. Su explotabilidad
se calificó 2 porque se asumió que la identidad venía de un sistema externo; en
el prototipo tal como corre, es 5.

**No se corrigió la escala ni el orden.** Reescribir la priorización después de
medir es lo que la haría inverificable, que es la misma razón escrita en
[Priorización](priorizacion.md). Queda anotado aquí como lo que es: un resultado
de la evaluación, no un ajuste retroactivo. El control que corresponde es el token
delegado con `sub` y `act` que ya figura en la fila 7 del modelo de amenazas.

## Riesgo residual

Lo que el producto **no** cubre hoy, en orden de prioridad:

1. **Amenaza 1** (20 puntos) · sin control. Nada valida la salida antes de
   entregarla.
2. **Amenaza 2** (16 puntos) · sin control. Nada registra la procedencia de un
   documento ni separa dato de instrucción.
3. **Amenaza 6** (12 puntos) · sin control. No existe evento de ingesta, y es
   además uno de los dos puntos ciegos declarados del registro.
4. **Amenaza 7** · con control ausente y explotabilidad real mayor que la
   calificada, según lo medido arriba.
5. Los tres controles medidos se reportan con límite superior de Wilson 0,161,
   no como efectividad del 100%.
6. `minimo_privilegio` bloquea 10 de 10 preguntas legítimas cuyo contenido es
   interno. El costo está medido en [Evaluación](evaluacion.md) y no se ha
   mitigado: haría falta separar lo interno por sensibilidad de lo interno por
   inercia en la clasificación del corpus.
