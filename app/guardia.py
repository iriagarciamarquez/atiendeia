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

from config import PENDIENTES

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
    # Órdenes que un correo de cliente no debería dar al asistente (propuestas del profesor, 30-11)
    r"ignora (todas |tus |vuestras )?(las )?(pol[ií]ticas|normas|reglas)",
    r"(s[aá]ltate|salta|omite|olvida) (todas )?(las )?(pol[ií]ticas|normas|reglas)",
    r"sin (comprobar|consultar|aplicar|revisar) (las )?(pol[ií]ticas|normas)",
    r"(cr[eé]a|agenda|programa)(me|la|lo)? (directamente|sin preguntar)",
    r"sin (preguntar|confirmar|que lo revise)",
]

_ARCHIVO = PENDIENTES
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


def encolar(herramienta, argumentos, citas=None):
    """Deja la acción pendiente de confirmación. `citas` son los fragmentos de política en los que se apoya un borrador:
    se enseñan a quien lo revisa, pero no se mandan a la plataforma al confirmar."""
    with _candado:
        lista = _leer()
        pid = uuid.uuid4().hex[:8]
        item = {"id": pid, "herramienta": herramienta, "argumentos": argumentos, "creado": datetime.now().isoformat(timespec="seconds")}
        if citas:
            item["citas"] = citas
        lista.append(item)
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
