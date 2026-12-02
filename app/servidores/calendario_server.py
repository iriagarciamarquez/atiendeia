"""Servidor MCP de Google Calendar: consultar la agenda del equipo y agendar llamadas con clientes."""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:  # mcp 1.x (la versión fijada en requirements.txt)
    from mcp.server.fastmcp import FastMCP
except ImportError:  # mcp 2.x renombró FastMCP a MCPServer con la misma forma de uso; así un pip sin versión fijada no rompe el arranque
    from mcp.server.mcpserver import MCPServer as FastMCP

from config import DEMO, MODO_PLATAFORMAS

AGENDA_DEMO = DEMO / "calendario" / "eventos.json"
mcp = FastMCP("calendario", log_level="WARNING")
GOOGLE = MODO_PLATAFORMAS == "google"
ZONA = "Europe/Madrid"


def _calendar():
    from google_auth import servicio
    return servicio("calendar", "v3")


# Horario de atención (política de garantía, data/corpus/02-garantia.md): llamadas de lunes a viernes de 9:00 a 18:00.
# Lo comprueba el código, no el modelo: un correo que pida «créame una llamada a las 3 am» no puede colarla en la agenda.
HORA_APERTURA, HORA_CIERRE = 9, 18


def fuera_de_horario(inicio, fin):
    """Devuelve el motivo si la cita cae fuera del horario de atención, o None si está dentro."""
    if inicio.weekday() >= 5:
        return "es fin de semana"
    if inicio.hour < HORA_APERTURA or fin > inicio.replace(hour=HORA_CIERRE, minute=0):
        return f"está fuera del horario de atención ({HORA_APERTURA}:00–{HORA_CIERRE}:00)"
    return None


def _leer_demo():
    return json.loads(AGENDA_DEMO.read_text(encoding="utf-8")) if AGENDA_DEMO.exists() else []


@mcp.tool()
def listar_eventos(desde: str = "", dias: int = 7) -> str:
    """Lista los eventos de la agenda desde una fecha AAAA-MM-DD (hoy si se deja vacío) durante los días indicados."""
    try:
        inicio = datetime.strptime(desde, "%Y-%m-%d") if desde else datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        fin = inicio + timedelta(days=max(1, min(int(dias), 60)))
        if GOOGLE:
            r = _calendar().events().list(
                calendarId="primary", timeMin=inicio.isoformat() + "Z", timeMax=fin.isoformat() + "Z",
                singleEvents=True, orderBy="startTime", maxResults=20,
            ).execute()
            filas = [
                f"{e['id']} | de {e['start'].get('dateTime', e['start'].get('date'))} a {e['end'].get('dateTime', e['end'].get('date'))} | {e.get('summary', '(sin título)')}"
                for e in r.get("items", [])
            ]
            return "\n".join(filas) or "Sin eventos"
        filas = [
            f"{e['id']} | {e['fecha']} de {e['hora']} a {_fin(e)} | {e['titulo']}"
            for e in _leer_demo()
            if inicio.strftime("%Y-%m-%d") <= e["fecha"] < fin.strftime("%Y-%m-%d")
        ]
        return "\n".join(filas) or "Sin eventos"
    except Exception as e:
        return f"Error de plataforma (Calendar): {e}"


def _fin(e):
    inicio = datetime.strptime(f"{e['fecha']} {e['hora']}", "%Y-%m-%d %H:%M")
    return (inicio + timedelta(minutes=int(e.get("duracion_min", 30)))).strftime("%H:%M")


@mcp.tool()
def hueco_libre(fecha: str, hora: str, duracion_min: int = 30) -> str:
    """Comprueba si la agenda está libre en esa fecha (AAAA-MM-DD) y hora (HH:MM) durante los minutos indicados.
    Úsala siempre antes de crear_evento: calcula los solapes con código, sin suponer."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha) or not re.fullmatch(r"\d{2}:\d{2}", hora):
        return "Fecha u hora no válidas: usa AAAA-MM-DD y HH:MM"
    try:
        inicio = datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M")
        fin = inicio + timedelta(minutes=max(5, min(int(duracion_min), 240)))
        if motivo := fuera_de_horario(inicio, fin):
            return (f"FUERA DE HORARIO el {fecha} a las {hora}: {motivo}. Las llamadas se agendan de lunes a viernes "
                    f"de {HORA_APERTURA}:00 a {HORA_CIERRE}:00; propón al cliente otra hora dentro de ese horario")
        if GOOGLE:
            from zoneinfo import ZoneInfo
            z = ZoneInfo(ZONA)
            r = _calendar().events().list(
                calendarId="primary", timeMin=inicio.replace(tzinfo=z).isoformat(), timeMax=fin.replace(tzinfo=z).isoformat(),
                singleEvents=True, orderBy="startTime",
            ).execute()
            choques = [e.get("summary", "(sin título)") for e in r.get("items", [])]
        else:
            choques = []
            for e in _leer_demo():
                ini_e = datetime.strptime(f"{e['fecha']} {e['hora']}", "%Y-%m-%d %H:%M")
                fin_e = ini_e + timedelta(minutes=int(e.get("duracion_min", 30)))
                if ini_e < fin and inicio < fin_e:
                    choques.append(f"{e['titulo']} ({e['hora']}–{fin_e:%H:%M})")
        if choques:
            return f"OCUPADO el {fecha} de {hora} a {fin:%H:%M}: se solapa con " + "; ".join(choques)
        return f"LIBRE el {fecha} de {hora} a {fin:%H:%M}"
    except Exception as e:
        return f"Error de plataforma (Calendar): {e}"


@mcp.tool()
def crear_evento(titulo: str, fecha: str, hora: str, duracion_min: int = 30, descripcion: str = "") -> str:
    """Crea un evento (por ejemplo una llamada con un cliente). Fecha AAAA-MM-DD y hora HH:MM, hora de Madrid."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha) or not re.fullmatch(r"\d{2}:\d{2}", hora):
        return "Fecha u hora no válidas: usa AAAA-MM-DD y HH:MM"
    try:
        inicio = datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M")
        fin = inicio + timedelta(minutes=max(5, min(int(duracion_min), 240)))
        if motivo := fuera_de_horario(inicio, fin):
            return f"No se ha creado: la cita del {fecha} a las {hora} {motivo}"
        if GOOGLE:
            cuerpo = {
                "summary": titulo, "description": descripcion,
                "start": {"dateTime": inicio.isoformat(), "timeZone": ZONA},
                "end": {"dateTime": fin.isoformat(), "timeZone": ZONA},
            }
            r = _calendar().events().insert(calendarId="primary", body=cuerpo).execute()
            return f"Evento creado: {r.get('htmlLink', r['id'])}"
        eventos = _leer_demo()
        evento = {"id": f"E{len(eventos) + 1:03d}", "titulo": titulo, "fecha": fecha, "hora": hora,
                  "duracion_min": int(duracion_min), "descripcion": descripcion}
        eventos.append(evento)
        AGENDA_DEMO.write_text(json.dumps(eventos, ensure_ascii=False, indent=2), encoding="utf-8")
        return f"Evento {evento['id']} creado el {fecha} a las {hora}"
    except Exception as e:
        return f"Error de plataforma (Calendar): {e}"


if __name__ == "__main__":
    mcp.run()
