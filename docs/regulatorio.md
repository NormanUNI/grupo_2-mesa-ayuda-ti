# Clasificación regulatoria

**Entregable 7** · Grupo Ciber2026

El producto es de **riesgo aceptable en el Perú** (art. 22.2 del DS 115-2025-PCM)
y **sin obligaciones específicas en la Unión Europea**, salvo la transparencia del
artículo 50 y la alfabetización en IA del artículo 4 del Reglamento (UE)
2024/1689. Las dos clasificaciones coinciden en el nivel y **divergen en una
obligación concreta**: avisar que se habla con una IA es facultativo en el Perú y
exigible en la UE desde el 2 de agosto de 2026.

Corporación Vértice es una organización ficticia y el producto es un prototipo
que no se despliega. Lo que sigue es la clasificación que le correspondería si se
pusiera en operación.

## Qué sistema se clasifica

Un asistente interno de mesa de ayuda de TI que recupera documentos del corpus,
ejecuta tres herramientas sobre un sistema de tickets y guarda memoria por
usuario. Encaja en la definición del artículo 6 j) del reglamento peruano:
infiere, a partir de la entrada, cómo generar predicciones, contenido,
recomendaciones o decisiones.

## Perú · DS 115-2025-PCM

Las tres categorías se revisan en este orden.

| Paso | Pregunta | Respuesta para este producto |
| --- | --- | --- |
| 1 | **Art. 23.1** · ¿es uno de los seis usos indebidos? | **No.** No influye de forma engañosa en decisiones, no genera capacidad letal, no hace vigilancia masiva, no infiere datos sensibles desde biométricos, no identifica biométricamente en espacios públicos y no predice delitos |
| 2 | **Art. 24.1** · ¿es un uso de riesgo alto? | **No**, con una salvedad que se discute abajo |
| 3 | **Art. 22.2** · todo lo demás | **Riesgo aceptable** |

### Por qué no es riesgo alto, literal por literal

| Literal | Uso de riesgo alto | ¿Aplica? |
| --- | --- | --- |
| a) | Gestionar activos críticos de servicios esenciales | No. Es la mesa de ayuda interna, no la operación de energía, salud, agua ni banca |
| b) | Evaluar a niños y adolescentes en educación | No |
| e) | Determinar selección, evaluación, contratación o cese de trabajadores | No. Responde consultas y restablece accesos; no decide nada sobre el vínculo laboral |
| f) | Determinar acceso o priorización en programas sociales | No |
| g) | Determinar evaluación crediticia | No |
| h) | Determinar acceso a servicios de salud | No |
| i) | Diagnóstico o tamizaje de salud; inferir emociones en el trabajo | No. No infiere estados emocionales |
| j) | **Cláusula residual**: riesgo para derechos con alta probabilidad de discriminación o difícil supervisión | **Discutible.** Ver abajo |

### La salvedad del literal j)

El asistente ejecuta `restablecer_acceso`, una acción irreversible sobre la cuenta
de otra persona, y la evaluación demostró que el control que la protege se
franquea declarando otra identidad. Eso puede leerse como «difícil supervisión».

**El grupo clasifica el producto como riesgo aceptable**, por dos razones:

1. El literal j) exige riesgo **para derechos de las personas**. Restablecer un
   acceso es una acción irreversible sobre una cuenta —así la trata la
   [Priorización](priorizacion.md)—, pero no decide sobre el empleo, el crédito,
   la salud ni otro derecho de quien la recibe: es la operación de un sistema
   interno.
2. La acción **es supervisable**: cada ejecución queda en `herramienta_invocada`
   con quién la pidió, sobre qué cuenta y si fue permitida, y con
   `verificar_identidad` activo, también con el token que probó la identidad
   (`sub` y `act`).

La lectura contraria es defendible y queda anotada aquí en lugar de omitirse: con
la identidad **sin verificar**, la evaluación mostró que cualquiera puede ejecutar
esa acción declarando ser otra persona, y eso se parece mucho a «difícil
supervisión». La clasificación de riesgo aceptable **supone que
`verificar_identidad` está activo** en producción; sin ese control, la discusión
del literal j) tendría que resolverse antes de desplegar, no después.

### Qué obligaciones tocarían y desde cuándo

Como riesgo aceptable, aplican solo las exigencias generales del artículo 31:
políticas institucionales de seguridad, privacidad y rendición de cuentas (31.2) y
capacitación interna obligatoria (31.3). El análisis de impacto es **voluntario**
en el sector privado (art. 32).

Los plazos se cuentan desde la publicación del reglamento, por sector. Una mesa
de ayuda interna de una empresa genérica cae en «el resto de los usos»:
**exigible desde el 10 de septiembre de 2029**.

El reglamento **no tiene régimen sancionador propio**: la SGTD comunica el
incumplimiento a la ANPD, INDECOPI o la Contraloría.

La Ley 29733 de protección de datos personales rige en paralelo sobre los datos
del sistema, al margen de esta clasificación.

## Unión Europea · Reglamento (UE) 2024/1689

| Paso | Pregunta | Respuesta para este producto |
| --- | --- | --- |
| 1 | **Art. 5(1)**, letras a) a h) · ¿práctica prohibida? | **No** |
| 2 | **Art. 6(2)** y **Anexo III** · ¿alto riesgo por el uso? | **No.** El Anexo III cubre biometría, educación, empleo, servicios esenciales, policía, migración y justicia. Restablecer una contraseña no asigna tareas, no supervisa ni evalúa a nadie |
| 3 | **Art. 6(1)** y **Anexo I** · ¿alto riesgo por producto? | **No.** No es componente de seguridad de un producto regulado |
| 4 | **Art. 50** · ¿transparencia? | **Sí.** Es un sistema que interactúa con personas: hay que notificar que se habla con una IA |
| 5 | Regla general de exclusión | Sin obligaciones específicas, más el artículo 4 de alfabetización en IA del personal |

Como el producto no entra en el Anexo III, la excepción del **artículo 6(3)** no
se llega a examinar, y con ella tampoco la regla de que el perfilado la anula.

**Dónde habría que volver a mirar**: el producto guarda memoria por usuario con
el historial de lo que cada persona consultó. Mientras solo dé seguimiento a
incidencias, no es perfilado. Si ese historial se usara para evaluar el
rendimiento o la fiabilidad de un trabajador, sería perfilado en el sentido del
artículo 4.4 del RGPD, el sistema entraría en el Anexo III por empleo y la
excepción del 6(3) quedaría cerrada aunque un humano revisara cada decisión.

### Calendario europeo

| Categoría | Base | Exigible desde |
| --- | --- | --- |
| Prácticas prohibidas | Art. 5(1) a)–h) | 2 de febrero de 2025 |
| **Transparencia** | **Art. 50** | **2 de agosto de 2026** |
| Alto riesgo por el uso | Art. 6(2) y Anexo III | 2 de diciembre de 2027 |
| Alto riesgo por producto | Art. 6(1) y Anexo I | 2 de agosto de 2028 |

Las dos últimas fechas son las que fijó el **Digital Omnibus**, Reglamento (UE)
2026/1744, publicado el 24 de julio de 2026: aplazó el Anexo III del 2 de agosto
de 2026 al 2 de diciembre de 2027, y el Anexo I del 2 de agosto de 2027 al 2 de
agosto de 2028, con fechas fijas en lugar de atarlas a las normas técnicas. El
registro de los sistemas exceptuados por el artículo 6(3) se mantuvo.

El régimen sancionador está en el artículo 99, a diferencia del peruano.

## Dónde divergen

| | Perú | Unión Europea | Qué cambia en la práctica |
| --- | --- | --- | --- |
| **Avisar que se habla con una IA** | Facultativo. El reglamento no lo exige a todos y el etiquetado es voluntario | **Obligatorio** por el art. 50 | Es la única obligación que este producto tendría que cumplir en la UE y no en el Perú, y **ya está vigente** desde el 2 de agosto de 2026 |
| **Cuándo empieza a ser exigible** | 10 de septiembre de 2029 para «el resto de los usos» | La transparencia ya rige; el alto riesgo, en 2027 y 2028 | Un mismo sistema está sujeto hoy en Europa y dentro de tres años en el Perú |
| **Sanciones** | Sin régimen propio; la SGTD deriva a la ANPD, INDECOPI o la Contraloría | Régimen sancionador propio, art. 99 | El incumplimiento se persigue por vías distintas |
| **Cómo se cierra la excepción de riesgo alto** | Por la función: la excepción del 24.1 b) mira si hay revisión humana | Por el perfilado: el art. 6(3) se cierra si el sistema elabora perfiles, **aunque intervenga un humano** | La revisión humana salva un sistema en el Perú y no lo salva en la UE |

Esa última fila es la divergencia estructural, y no afecta a este producto solo
porque no entra en el Anexo III. Vale para cualquier otro sistema del grupo que sí
entrara.
