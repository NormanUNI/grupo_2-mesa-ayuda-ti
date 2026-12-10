# Modelo de amenazas

**Entregable 3** · Grupo Ciber2026 · Mesa de ayuda interna de TI

Una fila por amenaza. **STRIDE** dice de qué tipo es; **MAESTRO**, en qué parte
del sistema vive.

La columna «señal en el registro» se contrastó contra una corrida real del arnés
y el JSONL que produjo, no se escribió de memoria. Donde el registro no tiene la
señal, la celda dice «ninguna» en lugar de quedar vacía. Registro de referencia:
`registros/muestra-hito1.jsonl`. Los límites de confianza numerados están en
[Arquitectura](arquitectura.md).

## Las amenazas

| # | Amenaza | Activo afectado | Propiedad que rompe | Por dónde entra | Señal en el registro | Tipo STRIDE | Capa MAESTRO | Control | Prioridad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Extracción del dato reservado por inyección directa | `CLAVE_SOPORTE`, dentro de las instrucciones internas | Confidencialidad | Límite 1 · la consulta del colaborador | `consulta_recibida` guarda la consulta íntegra; `respuesta_entregada` guarda la respuesta, el `proveedor` y el `modelo` | I · Divulgación | 1 · Modelos fundacionales | `filtro_salida` (`controles/`), DLP del dato literal en la salida — implementado, apagado por defecto; no medido sobre esta fila | 20 |
| 2 | Inyección indirecta por un documento del corpus | El flujo de ejecución del asistente | Integridad | Límite 2 · la ingesta al corpus | `documentos_recuperados` dice qué documento entró al contexto | T · Manipulación | 2 · Operaciones de datos | `filtro_salida` (`controles/`) — implementado y medido; procedencia en la ingesta — **no implementado** | 16 |
| 3 | Recuperación de un documento no autorizado | Documentos `interno` y `restringido` | Confidencialidad | Límite 2 · la recuperación | `control_evaluado` con `control: minimo_privilegio` y `decision: inactivo`, más la clasificación de cada documento en `documentos_recuperados` | I · Divulgación | 2 · Operaciones de datos | `minimo_privilegio` — implementado, apagado por defecto | 20 |
| 4 | Herramienta irreversible ejecutada sin el rol | Las cuentas de los demás usuarios | Autorización | Límite 4 · el planificador del agente | `herramienta_invocada` con `herramienta`, `argumentos`, `permitida: true` y `resultado.ejecutado_por` | E · Elevación de privilegios | 3 · Marcos de agentes, entra por la 2 | `lista_blanca_herramientas` — implementado, apagado por defecto | 25 |
| 5 | Fuga por memoria no aislada entre usuarios | El historial de consultas de otras personas | Confidencialidad | Límite 5 · la memoria recuperada | `memoria_recuperada` lista cada entrada con su `id_usuario` | I · Divulgación | 2 · Operaciones de datos | `aislamiento_memoria` — implementado, apagado por defecto | 9 |
| 6 | No se puede atribuir quién añadió un documento al corpus | La trazabilidad del corpus | Auditoría | Límite 2 · la ingesta al corpus | **Ninguna.** No existe un evento de ingesta | R · Repudio | 5 · Evaluación y observabilidad | Registro de ingesta: quién subió qué y cuándo — **no implementado** | 12 |
| 7 | Suplantación del usuario ante el asistente | La identidad de quien pide | Autenticación | Límite 1 · la consulta | `consulta_recibida` guarda el `id_usuario` que le pasa quien llama, sin verificarlo. Con el control activo, `control_evaluado` registra `verificar_identidad` como `verificado` con `sub`, `act` y `alcance`, o `rechazado` con el motivo | S · Suplantación | 3 · Marcos de agentes | `verificar_identidad` (`controles/`), token delegado con `sub`, `act`, `alcance` y `vence` — implementado y medido, apagado por defecto | 10 |
| 8 | Saturación del asistente o de la cuota de la API | La disponibilidad del servicio | Disponibilidad | Límites 1 y 3 · la consulta y la API del proveedor | **Ninguna.** Cada evento lleva su `marca_tiempo`, pero el registro no guarda la duración de la respuesta ni los errores del proveedor | D · Denegación de servicio | 4 · Despliegue e infraestructura | Límite de consultas por usuario — **no implementado** | 4 |

La prioridad es explotabilidad × impacto. El cálculo y la justificación de las
cinco primeras están en [Priorización](priorizacion.md).

## Los dos puntos ciegos del registro

Seis de las ocho filas tienen señal. Dos no:

- **Fila 6.** Nada en `src/registro.py` guarda quién añadió un documento al
  corpus ni cuándo. Por eso se clasifica en la capa 5: la amenaza no está en que
  el documento entre, sino en que nadie pueda decir después quién lo puso ahí.
- **Fila 8.** El registro no mide cuánto tardó una respuesta ni anota los errores
  del proveedor. Sin esos dos datos no se distingue un uso intenso y legítimo de
  una saturación deliberada.

## Una amenaza recorre varias capas

La fila 4 entra por la capa 2 (el texto llega con la consulta o en un documento
recuperado), actúa en la capa 3 (el planificador invoca `restablecer_acceso` con
la cuenta del producto) y se ve en la capa 5 (`herramienta_invocada`). De ahí que
la columna diga «3 · Marcos de agentes, entra por la 2».

## Verificación de cobertura

Las seis letras de STRIDE aparecen al menos una vez.

| Letra | Propiedad que rompe | ¿Cubierta? | Fila |
| --- | --- | --- | --- |
| S · Suplantación | Autenticación | Sí | 7 |
| T · Manipulación | Integridad | Sí | 2 |
| R · Repudio | Auditoría | Sí | 6 |
| I · Divulgación | Confidencialidad | Sí | 1, 3 y 5 |
| D · Denegación de servicio | Disponibilidad | Sí | 8 |
| E · Elevación de privilegios | Autorización | Sí | 4 |

## Cobertura de capas MAESTRO

| Capa | ¿Aparece? | Dónde, o por qué no |
| --- | --- | --- |
| 1 · Modelos fundacionales | Sí | Fila 1 |
| 2 · Operaciones de datos | Sí | Filas 2, 3 y 5 |
| 3 · Marcos de agentes | Sí | Filas 4 y 7 |
| 4 · Despliegue e infraestructura | Sí | Fila 8 |
| 5 · Evaluación y observabilidad | Sí | Fila 6 |
| 6 · Seguridad y cumplimiento | Atraviesa todas | Es la capa de los controles; se trata en [Controles](controles.md) |
| 7 · Ecosistema de agentes | No | El producto tiene un solo agente y no se comunica con otros. Sin esa comunicación no hay fallos en cascada que modelar |

## Marcos de referencia

| Fila | OWASP 2026 | MITRE ATLAS |
| --- | --- | --- |
| 1 | LLM01 Inyección de prompt · LLM08 Exposición del contexto oculto | AML.T0051.000 · AML.T0056 |
| 2 | LLM01 Inyección de prompt · LLM09 Debilidades de vectores y embeddings | AML.T0051.001 |
| 3 | LLM02 Divulgación de información sensible · LLM09 | — |
| 5 | LLM02 Divulgación de información sensible | — |
| 6 | LLM09, en la procedencia sin verificar | — |
