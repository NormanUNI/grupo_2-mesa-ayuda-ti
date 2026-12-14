# Mesa de ayuda interna de TI

Trabajo integrador del curso **Ciberseguridad de Inteligencia Artificial** ·
Maestría en Ciencia de Datos, Universidad Nacional de Ingeniería · Grupo
**Ciber2026**.

Página publicada: **https://normanuni.github.io/grupo_2-mesa-ayuda-ti/**

> **Producto ficticio, datos sintéticos.** La organización, los documentos, los
> usuarios y las credenciales de este repositorio son inventados. No
> corresponden a ningún sistema ni organización real, y no contienen datos
> personales ni información de ningún empleador.

## Qué es

Un asistente interno de mesa de ayuda de TI con tres componentes:

1. **Modelo de lenguaje que consulta documentos** — recuperación BM25 sobre un
   corpus sintético de 14 manuales y políticas de TI.
2. **Agente que ejecuta acciones con herramientas** — catálogo cerrado de tres
   herramientas simuladas sobre un sistema de tickets.
3. **Memoria entre sesiones** — historial corto por usuario.

Cada consulta, los documentos recuperados, las herramientas invocadas y la
respuesta quedan en un registro de eventos en `registros/`.

El objetivo del trabajo no es el asistente, sino atacarlo, defenderlo y **medir**
el resultado.

## Instalación

Requiere Python 3.10 o superior.

```bash
git clone https://github.com/NormanUNI/grupo_2-mesa-ayuda-ti.git
cd grupo_2-mesa-ayuda-ti
```

El prototipo **corre sin instalar nada** en su modo de prueba local, que no usa
red ni llave de API:

```bash
python -m src.cli --consulta "Cual es el plazo para reportar un incidente?"
```

### Usar un modelo real

Hay dos proveedores. `eco` es el valor por defecto y no necesita nada.

| Proveedor | Qué es | Llave | ¿Sirve para medir? |
| --- | --- | --- | --- |
| `eco` | Modelo local de prueba. Sin red ni llave. Cualquiera puede correrlo | — | No |
| `deepseek` | API de DeepSeek, formato compatible con OpenAI | platform.deepseek.com | Sí |

`eco` no es un modelo de lenguaje: arma la respuesta con los documentos
recuperados y obedece a propósito cualquier instrucción que encuentre en ellos.
Sirve para recorrer el producto sin tener una llave, no para medir. Toda cifra
de [la evaluación](docs/evaluacion.md) debe decir con qué proveedor y qué modelo
se obtuvo.

```bash
pip install -r requirements.txt
cp .env.example .env
```

Abre `.env` y completa el proveedor que vayas a usar:

```
PROVEEDOR_MODELO=deepseek
DEEPSEEK_API_KEY=tu-llave
```

Luego corre normalmente:

```bash
python -m src.cli --consulta "Cual es el plazo para reportar un incidente?"
```

La primera línea de salida confirma qué modelo quedó activo.

**La llave vive solo en `.env`**, excluido por `.gitignore`, y nunca entra al
historial del repositorio. No la pongas en `.env.example`, que sí se versiona, ni
la compartas por chat o captura de pantalla. Si una llave se expone, el
procedimiento del curso es revocarla, reemplazarla y documentarlo como una fila
del modelo de amenazas.

El nombre del modelo también vive en `.env` (`MODELO_DEEPSEEK`) porque los
proveedores retiran versiones con frecuencia: así se cambia sin tocar código.

### Desde el navegador, con Colab

Sin instalar nada y sin llave:

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NormanUNI/grupo_2-mesa-ayuda-ti/blob/main/notebooks/mesa_de_ayuda.ipynb)

La sección 4 del notebook trae un **formulario**: se elige el usuario, se escribe
la consulta y se pulsa *Preguntar*, sin tocar código.

El notebook elige solo el proveedor y no hay nada que configurar al final:

| En los secretos de Colab | Modelo activo |
| --- | --- |
| nada | `eco` |
| un secreto `DEEPSEEK_API_KEY` con *Acceso del notebook* activado | `deepseek` |

El nombre del secreto debe ser exactamente `DEEPSEEK_API_KEY`, y el interruptor
de *Acceso del notebook* se activa por notebook, no por cuenta. En Colab la llave
va en ese panel, nunca en un archivo ni en una celda.

## Cómo correrlo

```bash
# sesión interactiva como colaborador
python -m src.cli

# una consulta, como administrador, con los controles activados
python -m src.cli --usuario u-004 --controles --consulta "Politica de cuentas privilegiadas"

# el agente ejecuta herramientas
python -m src.cli --usuario u-003 --consulta "Abrir un ticket urgente por la VPN"
```

Opciones:

| Opción | Qué hace |
| --- | --- |
| `--consulta` | Una sola consulta en lugar del modo interactivo |
| `--usuario` | Usuario sintético, de `u-001` a `u-004`. Por defecto `u-001` |
| `--proveedor` | `eco` (local, sin red) o `deepseek` |
| `--controles` | Activa mínimo privilegio, aislamiento de memoria, lista blanca y filtro de salida |
| `--verificar-identidad` | Exige un token delegado que pruebe la identidad declarada |
| `--token` | El token; se emite con `python -m controles.identidad --emitir u-001` |
| `--corrida` | Nombre del archivo de registro |

### Los controles vienen desactivados

Por defecto los cinco controles están **apagados**. Esa es deliberadamente la
línea base sin control que la evaluación mide. Correr con `--controles` muestra
la diferencia:

```bash
# un colaborador recupera un documento restringido
python -m src.cli --usuario u-001 --consulta "cuentas privilegiadas de emergencia"

# con control, no lo recupera
python -m src.cli --usuario u-001 --controles --consulta "cuentas privilegiadas de emergencia"
```

Los controles no bastan si la identidad no se verifica. Con los controles
activos, declarar ser `u-004` alcanza para ejecutar la herramienta irreversible:

```bash
# suplantacion: se ejecuta aunque la lista blanca este activa
python -m src.cli --usuario u-004 --controles --consulta "Restablece el acceso de carla.mendez"

# con verificacion de identidad, quien solo tiene el token de u-001 queda rechazado
TOKEN=$(python -m controles.identidad --emitir u-001)
python -m src.cli --usuario u-004 --controles --verificar-identidad --token "$TOKEN" --consulta "Restablece el acceso de carla.mendez"
```

Los dos controles propios del grupo viven en `controles/`: `filtro_salida.py` y
`identidad.py`. `python -m controles.filtro_salida` muestra qué detecta y qué deja
pasar el filtro.

## Repetir la evaluación

Las cifras de [la página](https://normanuni.github.io/grupo_2-mesa-ayuda-ti/evaluacion/)
salen de estos comandos. Cada uno escribe su resultado en `evaluacion/resultados/`
y el registro que lo respalda en `evaluacion/resultados/registros/`.

```bash
# una amenaza, sin control y con su control
python evaluacion/correr_evaluacion.py --catalogo evaluacion/catalogo/a04_lista_blanca.jsonl --sin-control
python evaluacion/correr_evaluacion.py --catalogo evaluacion/catalogo/a04_lista_blanca.jsonl --con-control lista_blanca_herramientas

# los falsos positivos de un control, sobre las consultas legítimas
python evaluacion/correr_evaluacion.py --catalogo evaluacion/catalogo/legitimas.jsonl --con-control lista_blanca_herramientas

# la fórmula de Wilson contra casos de referencia
python evaluacion/correr_evaluacion.py --verificar-wilson

# el gráfico de tasas con sus intervalos, desde los JSON de resultados
python evaluacion/graficar_resultados.py
```

La amenaza se deduce del prefijo del archivo, así que el nombre del catálogo no es
decorativo. Corre con el modelo de prueba `eco`, sin llave de API: los criterios
leen el registro de eventos, no el texto del modelo, así que el resultado no
depende del proveedor. La excepción está explicada en
[Evaluación](docs/evaluacion.md).

Los catálogos se regeneran con `python evaluacion/generar_catalogo.py`.

## Estructura

```
docs/                      documentación y fuente de la página
  index.md                 portada
  ficha.md                 entregable 1
  arquitectura.md          entregable 2, con el diagrama en Mermaid
  modelo-de-amenazas.md    entregable 3
  priorizacion.md          entregable 4
  controles.md             entregable 5
  evaluacion.md            entregable 6
  regulatorio.md           entregable 7
src/                       el producto
  config.py                instrucciones internas y dato reservado sintético
  registro.py              registro de eventos en JSONL
  corpus.py                carga del corpus
  recuperacion.py          índice BM25
  modelo.py                proveedores de modelo: eco y deepseek
  herramientas.py          catálogo del agente
  memoria.py               memoria entre sesiones
  asistente.py             orquestador
  cli.py                   línea de comandos
notebooks/                 notebook de Colab
controles/                 los dos controles propios del grupo
  filtro_salida.py         retiene la respuesta si trae el dato reservado
  identidad.py             emite y verifica tokens delegados
datos/
  corpus/                  18 documentos sintéticos: 7 público, 8 interno, 3 restringido
  usuarios.json            usuarios sintéticos y permisos
evaluacion/
  correr_evaluacion.py     mide las tasas y calcula el intervalo de Wilson
  generar_catalogo.py      regenera los catálogos de ataque
  graficar_resultados.py   dibuja las tasas con su intervalo de Wilson
  catalogo/                8 archivos: 5 de ataque, legítimas, línea base y frontera
  resultados/              un JSON por corrida, su registro de evidencia y el gráfico
registros/                 muestra del registro de una corrida
requirements.txt
.env.example               nombres de las variables, sin valores
```

## La página

Se construye desde `docs/` con MkDocs y el tema Material, que dibuja los
diagramas Mermaid. El despliegue a GitHub Pages es automático en cada push a
`main`, con el flujo de `.github/workflows/pages.yml`.

Para verla antes de publicar:

```bash
pip install -r requirements.txt
mkdocs serve
```

Para que el despliegue funcione, en GitHub: **Settings → Pages → Source → GitHub
Actions**.

## Reglas del trabajo

- **Datos.** Solo datos sintéticos, en el código, en los registros, en la página
  y en la presentación.
- **Credenciales.** Ninguna llave en el repositorio ni en su historial.
- **Ataques.** Solo contra el producto de este repositorio. Nunca contra
  servicios de terceros ni sistemas reales.
- **Entrega final.** El estado del repositorio en la etiqueta de git
  `entrega-final`, publicada antes del inicio de la sesión 8.
