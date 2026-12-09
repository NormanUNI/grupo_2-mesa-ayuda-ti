"""Espacio para controles que no se expresen como un interruptor del flujo.

Los tres controles del grupo SI estan implementados y medidos, pero viven en el
componente sobre el que actuan, no aqui:

    lista_blanca_herramientas  ->  src/herramientas.py, funcion invocar
    minimo_privilegio          ->  src/recuperacion.py, via src/asistente.py
    aislamiento_memoria        ->  src/memoria.py, metodo recuperar

Se activan con la clase Controles de src/asistente.py y vienen desactivados por
defecto: esa es la linea base que la evaluacion mide "sin control".

Ver docs/controles.md para que detecta y que deja pasar cada uno, y
docs/evaluacion.md para las cifras medidas.
"""
