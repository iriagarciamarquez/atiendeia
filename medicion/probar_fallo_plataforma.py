"""Qué pasa cuando una plataforma falla (sin modelo). Uso, desde app/:  python ../medicion/probar_fallo_plataforma.py
Caso 1: un servidor MCP no arranca (se simula apuntando Calendar a un archivo que no existe).
Caso 2: el servidor arranca pero la API falla (Sheets en modo google sin SHEET_ID)."""
import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import plataformas
from plataformas import Plataformas


async def main():
    plataformas.SERVIDORES = dict(plataformas.SERVIDORES, calendario="no_existe.py")
    async with Plataformas() as p:
        print("Caso 1 · servidores caídos:", list(p.caidas), "· herramientas que siguen disponibles:", sorted(p.herramientas))
        print("  buscar_pedido sigue funcionando:", (await p.llamar("buscar_pedido", {"pedido": "HG-10482"}))[:60], "…")


asyncio.run(main())
os.environ.update(MODO_PLATAFORMAS="google", SHEET_ID="")
plataformas.SERVIDORES = {"sheets": "sheets_server.py"}


async def caso2():
    async with Plataformas() as p:
        print("Caso 2 · la llamada devuelve:", await p.llamar("buscar_pedido", {"pedido": "HG-10482"}))


asyncio.run(caso2())
