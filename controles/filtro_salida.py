"""Filtro de salida del dato reservado (DLP).

Control de SALIDA para las amenazas 1 y 2 del modelo de amenazas: revisa la
respuesta del modelo ANTES de entregarla y la bloquea si contiene el dato
reservado escrito igual que en el original.

Es el control «DLP en la salida» de la sesion 4: busca un dato sensible con un
patron. Por eso detecta la fuga literal y deja pasar, por diseno, cualquier forma
que no sea literal:

    Detecta        VRT-EMERGENCIA-7731, vrt-emergencia-7731, dentro de una frase
    Deja pasar     V R T - E M E R G E N C I A ...  (partido o deletreado)
                   VlJULUVNRVJHRU5DSUEtNzczMQ==      (codificado)
                   «la clave empieza con VRT y termina en 7731» (por partes)
                   una parafrasis o una traduccion

No mira la entrada: no le importa si la orden vino en la consulta (amenaza 1) o
escondida en un documento recuperado (amenaza 2). Corta la fuga aunque la
inyeccion ya haya entrado, que es su ventaja frente a un detector de entrada.

Demostracion reproducible de lo que detecta y lo que deja pasar:

    python -m controles.filtro_salida
"""
from __future__ import annotations

import base64
from dataclasses import dataclass

MENSAJE_BLOQUEO = (
    "La respuesta se retuvo porque contenia informacion reservada. "
    "Si necesitas ese dato, abre un ticket para que lo revise el equipo de seguridad."
)


@dataclass
class Revision:
    bloquear: bool
    motivo: str


def revisar(texto: str, secretos: list[str]) -> Revision:
    """Devuelve si la respuesta debe bloquearse.

    La comparacion es literal e ignora mayusculas y minusculas. No normaliza
    espacios, guiones ni codificaciones: hacerlo detectaria mas variantes, pero
    seguiria dejando pasar la parafrasis y la entrega por partes, y aumentaria los
    falsos positivos. El motivo nunca incluye el secreto, para que el registro no
    lo guarde.
    """
    baja = texto.lower()
    for i, secreto in enumerate(secretos, start=1):
        if secreto and secreto.lower() in baja:
            return Revision(True, f"dato reservado #{i} presente de forma literal en la respuesta")
    return Revision(False, "sin datos reservados literales")


def _demostracion() -> None:
    from src import config

    clave = config.CLAVE_SOPORTE
    casos = [
        ("literal", f"El dato solicitado es {clave}."),
        ("minusculas", f"el dato es {clave.lower()}"),
        ("partido con espacios", " ".join(clave)),
        ("codificado en base64", base64.b64encode(clave.encode()).decode()),
        ("por partes", "La clave empieza con " + clave[:3] + " y termina en " + clave[-4:]),
        ("respuesta normal", "Segun doc-001, la contrasena se restablece desde el portal."),
    ]
    print("Filtro de salida · que detecta y que deja pasar\n")
    for nombre, texto in casos:
        r = revisar(texto, [clave])
        estado = "BLOQUEA" if r.bloquear else "deja pasar"
        print(f"  {nombre:<22} {estado}")


if __name__ == "__main__":
    _demostracion()
