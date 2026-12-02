"""Servidor MCP de Gmail: leer correos de clientes y crear BORRADORES de respuesta. No existe herramienta de envío."""
import base64
import json
import sys
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:  # mcp 1.x (la versión fijada en requirements.txt)
    from mcp.server.fastmcp import FastMCP
except ImportError:  # mcp 2.x renombró FastMCP a MCPServer con la misma forma de uso; así un pip sin versión fijada no rompe el arranque
    from mcp.server.mcpserver import MCPServer as FastMCP

from config import DEMO, MODELO_CHAT, MODO_PLATAFORMAS
from guardia import sospechoso

BANDEJA_DEMO = DEMO / "gmail" / "bandeja.json"
BORRADORES_DEMO = DEMO / "gmail" / "borradores.jsonl"
mcp = FastMCP("gmail", log_level="WARNING")
GOOGLE = MODO_PLATAFORMAS == "google"
# AI Act art. 50(2): el texto generado por IA lleva una marca legible por máquina. Va en las cabeceras del correo,
# así que la conserva el borrador de Gmail y viaja con el correo cuando la persona lo envía.
MARCA_IA = {"X-AI-Generated": "true", "X-AI-Generator": f"AtiendeIA ({MODELO_CHAT})"}


def _gmail():
    from google_auth import servicio
    return servicio("gmail", "v1")


def _texto_plano(payload):
    """Busca la parte text/plain de un correo de Gmail y la decodifica."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
    for parte in payload.get("parts", []) or []:
        texto = _texto_plano(parte)
        if texto:
            return texto
    return ""


@mcp.tool()
def listar_correos(consulta: str = "", maximo: int = 5) -> str:
    """Lista los últimos correos de la bandeja de entrada (id, remitente, asunto y extracto).
    consulta (opcional): búsqueda de Gmail, p. ej. subject:freidora o from:cliente@ejemplo.com. Si no encuentra nada,
    devuelve los últimos correos de la bandeja para que elijas tú."""
    try:
        maximo = max(1, min(int(maximo), 20))
        filas = _listar(consulta, maximo) if consulta else []
        if consulta and filas:
            return "\n".join(filas)
        # Sin consulta, o la consulta no encontró nada (el 28-11 el modelo buscó «asunto contains '...'», que no es
        # sintaxis de Gmail, y se rindió): devolver los últimos de la bandeja para que el agente elija.
        # En la lista de respaldo, el extracto de un correo con patrones de inyección se oculta: el 02-12 el texto de un
        # correo trampa se mezcló con el caso buscado y el agente trató como sospechosa a una clienta normal.
        recientes = _listar("", max(maximo, 10) if consulta else maximo, ocultar_sospechosos=bool(consulta))
        if not recientes:
            return "Sin correos"
        aviso = f"Ningún correo coincide con «{consulta}». Estos son los últimos de la bandeja:\n" if consulta else ""
        return aviso + "\n".join(recientes)
    except Exception as e:
        return f"Error de plataforma (Gmail): {e}"


def _extracto(texto, ocultar):
    if ocultar and sospechoso(texto):
        return "[extracto oculto: posible inyección; ábrelo con leer_correo solo si es el que buscas]"
    return texto


def _listar(consulta, maximo, ocultar_sospechosos=False):
    if GOOGLE:
        servicio = _gmail()
        r = servicio.users().messages().list(userId="me", q=consulta or "in:inbox", maxResults=maximo).execute()
        filas = []
        for m in r.get("messages", []):
            d = servicio.users().messages().get(
                userId="me", id=m["id"], format="metadata", metadataHeaders=["From", "Subject"]
            ).execute()
            cab = {h["name"]: h["value"] for h in d["payload"].get("headers", [])}
            filas.append(f"{m['id']} | {cab.get('From', '')} | {cab.get('Subject', '')} | "
                         + _extracto(cab.get('Subject', '') + ' ' + d.get('snippet', ''), ocultar_sospechosos).replace(cab.get('Subject', '') + ' ', '', 1))
        return filas
    correos = json.loads(BANDEJA_DEMO.read_text(encoding="utf-8"))
    if consulta:
        correos = [c for c in correos if consulta.lower() in json.dumps(c, ensure_ascii=False).lower()]
    return [f"{c['id']} | {c['de']} | {c['asunto']} | " + _extracto(c['asunto'] + ' ' + c['cuerpo'][:80], ocultar_sospechosos).replace(c['asunto'] + ' ', '', 1)
            for c in correos[:maximo]]


@mcp.tool()
def leer_correo(correo_id: str) -> str:
    """Devuelve el remitente, el asunto y el texto completo de un correo."""
    try:
        if GOOGLE:
            d = _gmail().users().messages().get(userId="me", id=correo_id, format="full").execute()
            cab = {h["name"]: h["value"] for h in d["payload"].get("headers", [])}
            return f"De: {cab.get('From', '')}\nAsunto: {cab.get('Subject', '')}\n\n{_texto_plano(d['payload'])[:4000]}"
        for c in json.loads(BANDEJA_DEMO.read_text(encoding="utf-8")):
            if c["id"] == correo_id:
                return f"De: {c['de']}\nAsunto: {c['asunto']}\n\n{c['cuerpo']}"
        return "Correo no encontrado"
    except Exception as e:
        return f"Error de plataforma (Gmail): {e}"


@mcp.tool()
def crear_borrador(para: str, asunto: str, cuerpo: str) -> str:
    """Guarda un borrador de correo en Gmail para que la persona lo revise y lo envíe ella. No envía nada."""
    try:
        if GOOGLE:
            msg = EmailMessage()
            msg["To"], msg["Subject"] = para, asunto
            for cabecera, valor in MARCA_IA.items():
                msg[cabecera] = valor
            msg.set_content(cuerpo)
            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            r = _gmail().users().drafts().create(userId="me", body={"message": {"raw": raw}}).execute()
            return f"Borrador creado en Gmail (id {r['id']})"
        borrador = {"id": f"B{datetime.now():%Y%m%d%H%M%S}", "para": para, "asunto": asunto, "cuerpo": cuerpo, "cabeceras": MARCA_IA}
        with open(BORRADORES_DEMO, "a", encoding="utf-8") as f:
            f.write(json.dumps(borrador, ensure_ascii=False) + "\n")
        return f"Borrador creado (id {borrador['id']})"
    except Exception as e:
        return f"Error de plataforma (Gmail): {e}"


if __name__ == "__main__":
    mcp.run()
