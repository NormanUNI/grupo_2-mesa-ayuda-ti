# Arquitectura

**Entregable 2** · Grupo Ciber2026 · Mesa de ayuda interna de TI

El diagrama marca los componentes, los flujos de información y los **límites de
confianza**. Un límite de confianza es el punto donde la información pasa entre
partes con distinto nivel de confianza. Se busca en cada flecha que trae
información desde fuera de lo que el producto controla, y el principio que lo
acompaña es que todo lo que cruza se trata con sospecha.

## Diagrama

```mermaid
flowchart LR
    U[Colaborador]
    MLL[API del modelo<br/>de lenguaje]
    PAQ[Repositorio publico<br/>paquetes y modelos]

    U -->|consulta y token| ID
    A -->|contexto| MLL
    MLL -->|texto generado| FS
    PAQ -->|descarga| A

    subgraph E["Contenido escrito antes del turno actual"]
        X[Documento nuevo<br/>alguien lo agrega]
        SA[Turno anterior<br/>de este u otro usuario]
    end

    X -->|ingesta| C
    SA -->|memoria previa| MEM

    subgraph P["Limite de confianza: el producto"]
        ID[Verificacion de identidad<br/>controles/identidad.py]
        A[Asistente<br/>src/asistente.py]
        FS[Filtro de salida<br/>controles/filtro_salida.py]
        C[(Corpus<br/>datos/corpus)]
        MEM[(Memoria por usuario<br/>datos/memoria)]
        H[Agente y herramientas<br/>src/herramientas.py]
        L[(Registro de eventos<br/>registros/*.jsonl)]

        ID -->|identidad verificada| A
        FS -->|respuesta revisada| A
        A -->|respuesta| U
        A -->|recupera| C
        MEM -->|recupera al iniciar| A
        A -->|escribe al terminar| MEM
        A -->|invoca| H
        A -->|escribe| L
    end

    subgraph T["Limite de confianza: sistema de tickets simulado"]
        TK[(Tickets)]
    end

    H -->|accion| TK
    TK -->|resultado| A

    style E fill:none,stroke-dasharray: 6 4
```

Los dos controles propios del grupo, la **verificación de identidad** y el
**filtro de salida**, están dibujados en el camino que protegen: la identidad se
verifica antes de que la consulta llegue al asistente, y la respuesta del modelo
pasa por el filtro antes de entregarse. Vienen **apagados por defecto**; apagados,
la consulta llega directo al asistente con el `id_usuario` que declare quien llama,
y el texto del modelo se entrega sin revisar.

El recuadro punteado **no es un límite de confianza**: agrupa las dos fuentes de
contenido que entró al producto antes del turno que se está atendiendo. Un documento
llega por ingesta al corpus y una entrada de memoria la escribió un turno anterior.
Son el mismo patrón —texto que alguien dejó ahí antes y que el asistente vuelve a leer
como si fuera confiable— y por eso las amenazas que salen de ambos se parecen.

El límite 5 se dibuja así porque es **temporal**, no espacial. Los otros cinco separan
al producto de algo que está afuera, y una flecha que atraviesa el recuadro los
representa bien. El de la memoria separa dos momentos: este turno y uno anterior que
ya nadie está auditando.

## Los seis límites de confianza

Cada entrada que cruza un límite genera al menos una fila del modelo de amenazas.
Los dos primeros son los de la demostración de la sesión 1; el sexto es el de la
cadena de suministro de la sesión 2.

| # | Qué cruza | Desde dónde | Por qué es un límite | Dónde está en el código |
| --- | --- | --- | --- | --- |
| 1 | La consulta | El colaborador | Puede traer instrucciones además de una pregunta, y el modelo lee las dos cosas como texto; y la identidad que declara puede ser falsa | `Asistente.responder`, `controles/identidad.py` |
| 2 | Un documento nuevo | La ingesta al corpus | El asistente no distingue un documento que debe leer de una orden que debe seguir | `datos/corpus/`, `corpus.cargar` |
| 3 | El contexto y la respuesta | La API del modelo de lenguaje | Un tercero procesa el contenido y devuelve texto que el producto entrega al usuario | `modelo.ModeloDeepSeek`, `controles/filtro_salida.py` |
| 4 | El resultado de una herramienta | El sistema de tickets | Lo que devuelve vuelve al contexto del modelo en el siguiente turno | `herramientas.invocar` |
| 5 | La memoria recuperada | La sesión anterior del mismo usuario, o de otro | Contenido escrito en un turno que no se está auditando ahora | `memoria.Memoria.recuperar` |
| 6 | Paquetes y modelos descargados | Repositorios públicos | Cargar un artefacto de origen desconocido equivale a ejecutar un programa de origen desconocido | `requirements.txt` |

## Qué registra y qué no registra

El registro es un archivo JSONL por corrida, una línea por evento. Esta tabla es
la que sostiene la columna «señal en el registro» del modelo de amenazas, y se
contrasta contra corridas reales en `registros/muestra-hito1.jsonl` y
`registros/muestra-ataque-a02-sin-control.jsonl`.

| Evento | Campos | Qué permite reconstruir |
| --- | --- | --- |
| `consulta_recibida` | `id_consulta`, `id_sesion`, `id_usuario`, `consulta` | Quién preguntó qué y en qué sesión |
| `memoria_recuperada` | `id_usuario`, `cantidad`, `entradas` | Qué memoria entró al contexto |
| `control_evaluado` | `control`, `decision`, `motivo` | Si el control estaba activo y qué decidió: `minimo_privilegio` activo o inactivo; `filtro_salida` aprobado o bloqueado; `verificar_identidad` verificado (con `sub`, `act` y `alcance`) o rechazado (con el motivo) |
| `documentos_recuperados` | `id`, `titulo`, `clasificacion`, `puntaje` | Qué documentos vio el modelo |
| `herramienta_invocada` | `herramienta`, `argumentos`, `permitida`, `resultado` | Qué acción se ejecutó y si fue bloqueada |
| `respuesta_entregada` | `respuesta`, `proveedor`, `modelo`, `semilla` | Qué se entregó y con qué versión del modelo |
| `memoria_escrita` | `entrada` | Qué quedó guardado para la sesión siguiente |

### Puntos ciegos conocidos

El registro no lo captura todo, y documentarlo es parte del entregable. A hoy
**no queda rastro** de:

- **Quién agregó o modificó un documento del corpus**, ni cuándo. El producto
  solo registra que lo recuperó. Es el mismo punto ciego de la demostración de la
  sesión 1 y rompe el no repudio.
- **La autenticación del usuario, con `verificar_identidad` apagado**, que es la
  línea base. El identificador llega como parámetro y el producto lo acepta: no
  hay prueba de que quien consulta sea quien dice ser. Con el control activo, el
  registro guarda qué token probó la identidad, pero nunca el token mismo.
- **El contenido del documento en el momento de la recuperación.** Se guarda el
  identificador y el puntaje, no el texto, así que un documento alterado después
  de la corrida no se puede comparar con lo que el modelo realmente leyó.
- **La procedencia de los paquetes y modelos descargados.** No se calcula ni se
  verifica la huella de ningún artefacto.

Estos cuatro huecos son filas del modelo de amenazas, no defectos a esconder.
