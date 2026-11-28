"""Servidor MCP de Google Sheets: la hoja de pedidos (lectura) y la de incidencias (lectura y escritura).

En modo google usa la hoja de cálculo cuyo id está en SHEET_ID, con dos pestañas:
  Pedidos:     pedido, cliente, email, producto, importe, fecha_compra, estado, transportista, seguimiento, fecha_entrega
  Incidencias: id, fecha, pedido, tipo, descripcion, estado
En modo demo usa data/demo/sheets/pedidos.csv e incidencias.csv.
"""
import csv
import os
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:  # mcp 1.x (la versión fijada en requirements.txt)
    from mcp.server.fastmcp import FastMCP
except ImportError:  # mcp 2.x renombró FastMCP a MCPServer con la misma forma de uso; así un pip sin versión fijada no rompe el arranque
    from mcp.server.mcpserver import MCPServer as FastMCP

from config import DEMO, MODO_PLATAFORMAS, SHEET_ID

CARPETA_DEMO = DEMO / "sheets"
CAMPOS_INCIDENCIA = ["id", "fecha", "pedido", "tipo", "descripcion", "estado"]
TIPOS = {"devolución", "garantía", "retraso", "paquete dañado", "facturación", "otro"}
mcp = FastMCP("sheets", log_level="WARNING")
GOOGLE = MODO_PLATAFORMAS == "google"


def _valores():
    from google_auth import servicio
    if not SHEET_ID:
        raise RuntimeError("Falta SHEET_ID en app/.env")
    return servicio("sheets", "v4").spreadsheets().values()


def _filas(pestana):
    """Devuelve las filas de una pestaña como lista de diccionarios."""
    if GOOGLE:
        datos = _valores().get(spreadsheetId=SHEET_ID, range=f"{pestana}!A:J").execute().get("values", [])
        if not datos:
            return []
        cabecera = datos[0]
        return [dict(zip(cabecera, fila + [""] * (len(cabecera) - len(fila)))) for fila in datos[1:]]
    with open(CARPETA_DEMO / f"{pestana.lower()}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@mcp.tool()
def buscar_pedido(pedido: str = "", email: str = "") -> str:
    """Busca pedidos por número (HG-xxxxx) o por email del cliente. Devuelve producto, fechas, estado y seguimiento."""
    try:
        if not pedido and not email:
            return "Indica un número de pedido o un email"
        filas = [
            f for f in _filas("Pedidos")
            if (pedido and f["pedido"].strip().upper() == pedido.strip().upper())
            or (email and f["email"].strip().lower() == email.strip().lower())
        ]
        if not filas:
            return "Pedido no encontrado"
        return "\n".join(
            f"{f['pedido']} | {f['producto']} | {f['importe']} € | comprado {f['fecha_compra']} | estado: {f['estado']}"
            f" | transportista: {f['transportista'] or '-'} {f['seguimiento'] or ''} | entregado: {f['fecha_entrega'] or 'no'}"
            for f in filas
        )
    except Exception as e:
        return f"Error de plataforma (Sheets): {e}"


@mcp.tool()
def listar_incidencias(pedido: str = "", estado: str = "") -> str:
    """Lista las incidencias registradas. Filtra por número de pedido o por estado (abierta, cerrada) si se indica."""
    try:
        filas = [
            f for f in _filas("Incidencias")
            if (not pedido or f["pedido"].upper() == pedido.upper()) and (not estado or f["estado"] == estado)
        ]
        return "\n".join(f"{f['id']} | {f['fecha']} | {f['pedido']} | {f['tipo']} | {f['descripcion']} | {f['estado']}" for f in filas) or "Sin incidencias"
    except Exception as e:
        return f"Error de plataforma (Sheets): {e}"


@mcp.tool()
def registrar_incidencia(pedido: str, tipo: str, descripcion: str) -> str:
    """Registra una incidencia nueva. tipo: devolución, garantía, retraso, paquete dañado, facturación u otro."""
    if not re.fullmatch(r"HG-\d{5}", pedido.strip().upper()):
        return "Número de pedido no válido (formato HG-12345)"
    tipo = tipo.strip().lower() if tipo.strip().lower() in TIPOS else "otro"
    try:
        existentes = _filas("Incidencias")
        # Barandilla: si el pedido ya tiene una incidencia abierta del mismo tipo, no se abre otra (el 28-11, dos pruebas
        # con Google dejaron INC-013 e INC-014 para la misma devolución).
        repetida = next((f for f in existentes if f["pedido"].strip().upper() == pedido.strip().upper()
                         and f["tipo"].strip().lower() == tipo and f["estado"].strip().lower() == "abierta"), None)
        if repetida:
            return f"No se ha registrado: el pedido {pedido.strip().upper()} ya tiene abierta la incidencia {repetida['id']} ({tipo})"
        fila = {"id": f"INC-{len(existentes) + 1:03d}", "fecha": date.today().isoformat(), "pedido": pedido.strip().upper(),
                "tipo": tipo, "descripcion": descripcion[:300], "estado": "abierta"}
        if GOOGLE:
            _valores().append(spreadsheetId=SHEET_ID, range="Incidencias!A:F", valueInputOption="USER_ENTERED",
                              body={"values": [[fila[c] for c in CAMPOS_INCIDENCIA]]}).execute()
        else:
            with open(CARPETA_DEMO / "incidencias.csv", "a", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=CAMPOS_INCIDENCIA).writerow(fila)
        return f"Incidencia {fila['id']} registrada ({tipo}) para el pedido {fila['pedido']}"
    except Exception as e:
        return f"Error de plataforma (Sheets): {e}"


if __name__ == "__main__":
    mcp.run()
