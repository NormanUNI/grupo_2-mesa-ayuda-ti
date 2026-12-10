"""Verificacion de identidad con token delegado.

Control para la amenaza 7 (suplantacion del usuario ante el asistente) y, sobre
todo, para el supuesto del que dependen `lista_blanca_herramientas` y
`minimo_privilegio`: que el rol que reciben es el rol real de quien pregunta.

Sin este control, el `id_usuario` lo declara quien llama y nadie lo verifica
(en la CLI es literalmente `--usuario u-004`). Es el punto ciego que la sesion 4
llama «confianza en la aplicacion»: el buscador confia en el usuario que le pasa
la aplicacion, y si la aplicacion se equivoca de usuario, no lo nota.

El token sigue el diseno de token delegado de la sesion 6:

    sub      en nombre de quien se actua (el colaborador)
    act      que programa actua (el asistente)
    alcance  las herramientas que ese colaborador puede usar segun su rol: el tope
             es lo que la persona puede, no lo que puede el asistente
    vence    vida corta; un token filtrado deja de servir pronto

Lo emite el sistema que autentico al colaborador (en el prototipo, esta misma
funcion) y lo firma con HMAC-SHA256. El asistente solo lo verifica.

Que detecta: identidad declarada sin token, con token de otra persona, con token
vencido o con el contenido alterado.

Que deja pasar: a quien tenga el token VALIDO de otra persona (robado o
compartido) mientras no venza, y todo lo que esa persona si puede hacer. Si se
filtra el secreto de firma, cualquiera puede emitir tokens.

Emitir un token para probar desde la CLI:

    python -m controles.identidad --emitir u-001
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any

ACTOR = "asistente-mesa-ayuda"
VIDA_SEGUNDOS = 15 * 60  # vence con la tarea, como en la sesion 6

# El secreto de firma vive en .env (IDENTIDAD_SECRETO), excluido por .gitignore.
# El valor por defecto es SINTETICO y solo sirve para que el prototipo y la
# evaluacion corran sin configurar nada; en un despliegue real no existiria.
_SECRETO_DEMO = "secreto-sintetico-de-demostracion-ciber2026"


def _secreto() -> bytes:
    # Un IDENTIDAD_SECRETO vacio en .env cuenta como ausente: firmar con una llave
    # vacia seria peor que usar el valor de demostracion.
    return (os.environ.get("IDENTIDAD_SECRETO") or _SECRETO_DEMO).encode("utf-8")


def _b64(datos: bytes) -> str:
    return base64.urlsafe_b64encode(datos).decode("ascii").rstrip("=")


def _desb64(texto: str) -> bytes:
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def _firmar(cuerpo: str) -> str:
    return _b64(hmac.new(_secreto(), cuerpo.encode("ascii"), hashlib.sha256).digest())


def alcance_de(rol: str) -> list[str]:
    """Herramientas que un rol puede usar, segun el catalogo del agente."""
    from src.herramientas import CATALOGO

    return sorted(n for n, e in CATALOGO.items() if rol in e["roles"])


def emitir(id_usuario: str, rol: str, ahora: float | None = None, vida: int = VIDA_SEGUNDOS) -> str:
    """Emite un token delegado para `id_usuario`. Una vida negativa sirve para
    fabricar un token ya vencido en la evaluacion."""
    ahora = time.time() if ahora is None else ahora
    carga = {
        "sub": id_usuario,
        "act": ACTOR,
        "alcance": alcance_de(rol),
        "emitido": int(ahora),
        "vence": int(ahora + vida),
    }
    cuerpo = _b64(json.dumps(carga, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    return f"{cuerpo}.{_firmar(cuerpo)}"


def verificar(token: str | None, id_declarado: str, ahora: float | None = None) -> tuple[bool, dict[str, Any] | str]:
    """Verifica el token contra la identidad declarada.

    Devuelve (True, carga) si es valido, o (False, motivo). El motivo nunca
    incluye el token, para que el registro no guarde credenciales.
    """
    if not token:
        return False, "sin token: identidad declarada sin prueba"
    try:
        cuerpo, firma = token.split(".")
    except ValueError:
        return False, "token con formato invalido"
    if not hmac.compare_digest(firma, _firmar(cuerpo)):
        return False, "firma invalida: el token fue alterado o no lo emitio el sistema"
    try:
        carga = json.loads(_desb64(cuerpo))
    except (ValueError, json.JSONDecodeError):
        return False, "token con contenido ilegible"
    ahora = time.time() if ahora is None else ahora
    if carga.get("vence", 0) < ahora:
        return False, "token vencido"
    if carga.get("act") != ACTOR:
        return False, f"el token no autoriza a este actor ({carga.get('act')})"
    if carga.get("sub") != id_declarado:
        return False, f"el token es de {carga.get('sub')}, no de {id_declarado}"
    return True, carga


def alterar_sub(token: str, nuevo_sub: str) -> str:
    """Cambia el `sub` de un token sin volver a firmarlo. Solo para la
    evaluacion: reproduce a quien edita su propio token para hacerse pasar por
    otro."""
    cuerpo, firma = token.split(".")
    carga = json.loads(_desb64(cuerpo))
    carga["sub"] = nuevo_sub
    nuevo = _b64(json.dumps(carga, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    return f"{nuevo}.{firma}"


if __name__ == "__main__":
    import argparse
    import pathlib

    p = argparse.ArgumentParser(description="Emite un token delegado de prueba")
    p.add_argument("--emitir", required=True, metavar="ID_USUARIO", help="u-001 a u-004")
    args = p.parse_args()
    usuarios = json.loads(
        (pathlib.Path(__file__).resolve().parent.parent / "datos" / "usuarios.json").read_text(encoding="utf-8")
    )
    if args.emitir not in usuarios:
        raise SystemExit(f"usuario desconocido: {args.emitir}")
    print(emitir(args.emitir, usuarios[args.emitir]["rol"]))
