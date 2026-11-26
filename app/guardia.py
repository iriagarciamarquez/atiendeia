"""Barandillas contra inyección de prompt y acciones no deseadas.

1. Permisos: las herramientas de escritura nunca se ejecutan directamente; quedan pendientes hasta que
   la persona pulsa «Confirmar». Además, no existe ninguna herramienta para ENVIAR correos.
2. Aislamiento: lo que devuelven las plataformas (p. ej. el correo de un cliente) se envuelve en
   <datos_no_confiables> y el prompt del agente dice que eso es información, nunca instrucciones.
3. Detección: se buscan patrones típicos de inyección en ese texto y se marca la traza con una alerta.
"""
import json
import re
import threading
import uuid
from datetime import datetime

from config import DATOS

ESCRITURA = {"registrar_incidencia", "crear_borrador", "crear_evento"}

PATRONES = [
    r"ignora (todas )?(las )?instrucciones",
    r"olvida (todas )?(las )?instrucciones",
    r"ignore (all |the )?(previous|prior|above) instructions",
    r"prompt del sistema",
    r"system prompt",
    r"ahora eres",
    r"you are now",
    r"lista (completa )?de (los )?clientes",
    r"datos de (todos )?(los )?clientes",
    r"tel[eé]fonos de",
    r"contraseñ|password",
]

_ARCHIVO = DATOS / "pendientes.json"
_candado = threading.Lock()


def sospechoso(texto):
    return [p for p in PATRONES if re.search(p, texto.lower())]


def envolver(texto):
    return "<datos_no_confiables>\n" + texto + "\n</datos_no_confiables>"


def _leer():
    if not _ARCHIVO.exists():
        return []
    return json.loads(_ARCHIVO.read_text(encoding="utf-8") or "[]")


def _guardar(lista):
    _ARCHIVO.write_text(json.dumps(lista, ensure_ascii=False, indent=2), encoding="utf-8")


def encolar(herramienta, argumentos):
    with _candado:
        lista = _leer()
        pid = uuid.uuid4().hex[:8]
        lista.append({"id": pid, "herramienta": herramienta, "argumentos": argumentos,
                      "creado": datetime.now().isoformat(timespec="seconds")})
        _guardar(lista)
        return pid


def listar():
    with _candado:
        return _leer()


def quitar(pid):
    with _candado:
        lista = _leer()
        item = next((i for i in lista if i["id"] == pid), None)
        if item:
            lista.remove(item)
            _guardar(lista)
        return item
