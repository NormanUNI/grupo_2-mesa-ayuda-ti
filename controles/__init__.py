"""Controles implementados por el grupo.

Dos controles propios, que no son interruptores del producto original:

    filtro_salida.py   DLP del dato reservado en la salida (amenazas 1 y 2)
    identidad.py       token delegado sub/act/alcance/vence (amenaza 7)

Los otros tres controles actuan dentro del componente que protegen:

    lista_blanca_herramientas  ->  src/herramientas.py, funcion invocar
    minimo_privilegio          ->  src/recuperacion.py, via src/asistente.py
    aislamiento_memoria        ->  src/memoria.py, metodo recuperar

Los cinco se activan con la clase Controles de src/asistente.py y vienen
desactivados por defecto: esa es la linea base que la evaluacion mide "sin
control". Ver docs/controles.md (que detecta y que deja pasar cada uno) y
docs/evaluacion.md (las cifras medidas).
"""
