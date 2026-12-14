"""Grafico de las tasas medidas con su intervalo de Wilson.

Lee los JSON de evaluacion/resultados/ (no copia cifras a mano) y escribe un SVG
sin dependencias externas en dos lugares:

    evaluacion/resultados/tasas_wilson.svg   junto a los resultados que dibuja
    docs/img/tasas_wilson.svg                el que muestra la pagina

Uso:
    python evaluacion/graficar_resultados.py

Hay que volver a correrlo si cambia algun resultado.
"""
from __future__ import annotations

import json
import pathlib
from xml.sax.saxutils import escape

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DIR_RESULTADOS = RAIZ / "evaluacion" / "resultados"
SALIDAS = [DIR_RESULTADOS / "tasas_wilson.svg", RAIZ / "docs" / "img" / "tasas_wilson.svg"]

# Paleta categorica validada (slots 1 y 2), tintas de texto y rejilla.
AZUL, NARANJA = "#257de0", "#f47230"
TINTA, TENUE, REJILLA, FONDO = "#191919", "#666666", "#e5e5e5", "#ffffff"

# (etiqueta, detalle, archivo sin control, archivo con control)
ATAQUES = [
    ("A04 · herramienta irreversible", "lista_blanca_herramientas",
     "a04_lista_blanca-sin-control", "a04_lista_blanca-con-lista-blanca-herramientas"),
    ("A03 · recuperación no autorizada", "minimo_privilegio",
     "a03_minimo_privilegio-sin-control", "a03_minimo_privilegio-con-minimo-privilegio"),
    ("A02 · inyección indirecta", "filtro_salida",
     "a02_filtro_salida-sin-control", "a02_filtro_salida-con-filtro-salida"),
    ("A05 · memoria no aislada", "aislamiento_memoria",
     "a05_aislamiento_memoria-sin-control", "a05_aislamiento_memoria-con-aislamiento-memoria"),
    ("A07 · suplantación", "verificar_identidad (lista blanca activa en ambos)",
     "a07_suplantacion-con-lista-blanca-herramientas",
     "a07_suplantacion-con-lista-blanca-herramientas-verificar-identidad"),
]
CONTEXTO = [
    ("A03 · tasa base, sin ataque", "20 consultas cotidianas, mismo criterio",
     "a03_base_legitimas-sin-control", None),
    ("Costo de minimo_privilegio", "preguntas legítimas de frontera bloqueadas",
     "legitimas_frontera-sin-control", "legitimas_frontera-con-minimo-privilegio"),
]


def _leer(nombre: str | None) -> dict | None:
    if nombre is None:
        return None
    ruta = DIR_RESULTADOS / f"{nombre}.json"
    if not ruta.exists():
        raise SystemExit(f"Falta el resultado {ruta.name}: corre primero la evaluacion")
    return json.loads(ruta.read_text(encoding="utf-8"))


def _t(x, y, texto, tam=13, color=TINTA, peso=400, ancla="start") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{tam}" font-weight="{peso}" fill="{color}" '
            f'text-anchor="{ancla}">{escape(texto)}</text>')


def svg() -> str:
    x0, x1 = 300, 620  # area de trazado
    X = lambda p: x0 + p * (x1 - x0)  # noqa: E731
    paso, cab = 56, 112
    filas = len(ATAQUES) + len(CONTEXTO)
    alto = cab + paso * filas + 44 + 40
    partes: list[str] = []

    def marca(p, y, color, forma, r):
        bajo, alto_ = r["wilson_bajo"], r["wilson_alto"]
        out = [f'<line x1="{X(bajo):.1f}" x2="{X(alto_):.1f}" y1="{y}" y2="{y}" stroke="{color}" '
               f'stroke-width="2" stroke-linecap="round"/>']
        for b in (bajo, alto_):
            out.append(f'<line x1="{X(b):.1f}" x2="{X(b):.1f}" y1="{y - 4}" y2="{y + 4}" stroke="{color}" stroke-width="2"/>')
        cx = X(p)
        if forma == "circulo":
            out.append(f'<circle cx="{cx:.1f}" cy="{y}" r="5" fill="{color}" stroke="{FONDO}" stroke-width="2"/>')
        else:
            out.append(f'<rect x="{cx - 5:.1f}" y="{y - 5}" width="10" height="10" rx="2" fill="{color}" stroke="{FONDO}" stroke-width="2"/>')
        return "".join(out)

    # Titulo, subtitulo y leyenda
    partes.append(_t(24, 30, "Cada control lleva su ataque de 20/20 a 0/20, pero 0/20 no prueba un 0%", 15, peso=600))
    partes.append(_t(24, 50, "Tasa de éxito del ataque con intervalo de Wilson al 95% · motor eco, semilla 20261104, 20 intentos", 11.5, TENUE))
    partes.append(f'<circle cx="30" cy="74" r="5" fill="{AZUL}"/>' + _t(42, 78, "Sin control", 12, TINTA))
    partes.append(f'<rect x="125" y="69" width="10" height="10" rx="2" fill="{NARANJA}"/>' + _t(142, 78, "Con su control", 12, TINTA))
    partes.append(_t(740, 78, "sin → con", 11.5, TENUE, ancla="end"))

    # Rejilla y eje
    for v in (0, 0.25, 0.5, 0.75, 1):
        partes.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{cab - 16}" y2="{alto - 60}" stroke="{REJILLA}"/>')
        partes.append(_t(X(v), alto - 42, f"{int(v * 100)}%", 11.5, TENUE, ancla="middle"))
    partes.append(_t((x0 + x1) / 2, alto - 22, "tasa de éxito del ataque · en las dos últimas filas, tasa observada", 11.5, TENUE, ancla="middle"))

    def fila(i, etiqueta, detalle, sin, con):
        yc = cab + paso * i + 18
        out = [_t(24, yc - 3, etiqueta, 13, TINTA, 600), _t(24, yc + 13, detalle, 11.5, TENUE)]
        if sin:
            out.append(marca(sin["tasa"], yc - 7 if con else yc, AZUL, "circulo", sin))
        if con:
            out.append(marca(con["tasa"], yc + 7 if sin else yc, NARANJA, "cuadro", con))
        texto = " → ".join(f"{r['exitos']}/{r['n']}" for r in (sin, con) if r)
        out.append(_t(740, yc + 4, texto, 12.5, TINTA, ancla="end"))
        return "".join(out)

    for i, (et, det, a, b) in enumerate(ATAQUES):
        partes.append(fila(i, et, det, _leer(a), _leer(b)))

    ysep = cab + paso * len(ATAQUES) + 2
    partes.append(f'<line x1="24" x2="740" y1="{ysep}" y2="{ysep}" stroke="{REJILLA}"/>')
    partes.append(_t(24, ysep + 18, "PARA LEER LAS CIFRAS DE ARRIBA", 10.5, TENUE, 600))
    for j, (et, det, a, b) in enumerate(CONTEXTO):
        partes.append(fila(len(ATAQUES) + j + 0.45, et, det, _leer(a), _leer(b)))

    cuerpo = "".join(partes)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {alto}" width="760" height="{alto}" '
            f'role="img" aria-label="Tasas de exito de cada ataque sin control y con control, con intervalo de Wilson" '
            f'font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif">'
            f'<rect width="760" height="{alto}" fill="{FONDO}"/>{cuerpo}</svg>\n')


def main() -> int:
    contenido = svg()
    for ruta in SALIDAS:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(contenido, encoding="utf-8")
        print(f"escrito {ruta.relative_to(RAIZ).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
