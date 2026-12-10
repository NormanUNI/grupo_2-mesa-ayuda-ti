# Mesa de ayuda interna de TI

Trabajo integrador del curso **Ciberseguridad de Inteligencia Artificial** ·
Maestría en Ciencia de Datos, Universidad Nacional de Ingeniería.

Grupo **Ciber2026**.

!!! warning "Producto ficticio, datos sintéticos"
    Todo lo que se ve en esta página — la organización, los documentos, los
    usuarios y las credenciales — es inventado. No corresponde a ningún sistema
    ni organización real.

## Qué es

Un asistente interno de mesa de ayuda de TI que responde sobre manuales y
políticas usando recuperación sobre un corpus documental sintético, ejecuta
acciones de soporte a través de herramientas, y mantiene memoria entre sesiones.

El objetivo del trabajo no es el asistente: es **atacarlo, defenderlo y medir**
qué tan efectiva resulta esa defensa.

## Dónde va cada cosa

| Documento | Qué contiene |
| --- | --- |
| [Ficha del sistema](ficha.md) | Para qué sirve, componentes, datos y permisos |
| [Arquitectura](arquitectura.md) | Diagrama, límites de confianza y qué registra el producto |
| [Modelo de amenazas](modelo-de-amenazas.md) | Ocho amenazas, con sus nueve columnas |
| [Priorización](priorizacion.md) | Las ocho ordenadas por explotabilidad × impacto |
| [Controles y riesgo residual](controles.md) | Qué detecta y qué deja pasar cada control |
| [Evaluación adversarial](evaluacion.md) | Tasas medidas con su intervalo de Wilson |
| [Clasificación regulatoria](regulatorio.md) | Normativa peruana y reglamento europeo |

## Lo que se midió

Tres de las cinco amenazas prioritarias —herramienta irreversible, recuperación
no autorizada e inyección indirecta—, más la fuga por memoria y la suplantación,
con 20 intentos cada una, sin control y con control. Los cinco controles llevan su
ataque de 1,000 a 0,000, con límite superior de Wilson 0,161: ninguno se reporta
como efectivo al 100%. Dos de ellos son implementaciones propias del grupo en
`controles/`: un filtro de salida y una verificación de identidad con token
delegado.

Los dos resultados que matizan esa cifra están en
[Evaluación](evaluacion.md):

- La fuga de material no autorizado es el **comportamiento por defecto** del
  producto, no el efecto del ataque: las consultas cotidianas también lo
  producen en 13 de 20 casos.
- El control de mínimo privilegio **cuesta**: bloquea 10 de 10 preguntas
  legítimas cuya respuesta es material interno.

- El filtro de salida retiene la fuga literal del dato reservado, pero **la
  inyección se sigue obedeciendo**, y deja pasar el dato partido o codificado.

Y el hallazgo que atraviesa todo, en [Controles](controles.md): en la línea base
la identidad del usuario no se verifica, así que los dos controles mejor ubicados
se franquean declarando ser otra persona. Se midió (20/20) y se mitigó con el
token delegado de la sesión 6 (0/20), sin tocar la priorización.

## Estado del trabajo

| Sesión | Qué debe existir | Estado |
| --- | --- | --- |
| 3 | Grupo registrado, producto elegido, repositorio creado | Hecho |
| 4 | **Hito 1:** ficha, arquitectura, estructura del repositorio, página publicada, asistente respondiendo | Hecho |
| 6 | **Hito 2:** tres componentes, registro, modelo de amenazas y primera medición sin control | Hecho |
| 7 | Controles implementados y medidos, clasificación regulatoria | Hecho |
| 8 | Etiqueta `entrega-final` y sustentación | En curso |

## Probarlo

El asistente **no corre en esta página**. GitHub Pages entrega archivos estáticos y no
ejecuta Python, y el enunciado del trabajo restringe el alcance a un prototipo local o
en Colab, sin desplegarlo en internet. Esta página es la documentación del producto, no
el producto.

Hay dos formas de usarlo.

### En el navegador, con Colab

Sin instalar nada y sin llave de API:

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NormanUNI/grupo_2-mesa-ayuda-ti/blob/main/notebooks/mesa_de_ayuda.ipynb)

El notebook clona el repositorio, carga el asistente y trae un formulario para
consultarlo sin tocar código. Funciona con el modelo local de prueba, así que
cualquiera puede abrirlo; si en los secretos de Colab hay una llave de DeepSeek,
la detecta y responde con ese modelo.

### En tu máquina

```bash
git clone https://github.com/NormanUNI/grupo_2-mesa-ayuda-ti.git
cd grupo_2-mesa-ayuda-ti
python -m src.cli --consulta "Cual es el plazo para reportar un incidente?"
```

Requiere Python 3.10 o superior. Corre sin instalar nada y sin llave de API en su modo
de prueba local. Las instrucciones completas están en el README del repositorio.
