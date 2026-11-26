"""Credenciales de Google compartidas por los tres servidores MCP (solo en MODO_PLATAFORMAS=google)."""
from config import SECRETOS

# Permisos mínimos: hojas de cálculo (pedidos e incidencias), leer correo y crear borradores, gestionar eventos.
# No se pide permiso para ENVIAR correos: la app no puede enviarlos.
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/calendar.events",
]
CLIENTE = SECRETOS / "credentials.json"
TOKEN = SECRETOS / "token.json"


def credenciales():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    if not TOKEN.exists():
        raise RuntimeError("Falta secretos/token.json. Ejecuta: python autorizar.py")
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return creds


def servicio(nombre, version):
    from googleapiclient.discovery import build

    return build(nombre, version, credentials=credenciales(), cache_discovery=False)
