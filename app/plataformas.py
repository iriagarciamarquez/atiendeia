"""Cliente MCP: arranca los tres servidores (Sheets, Gmail, Calendar) y expone sus herramientas al agente."""
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVIDORES_DIR = Path(__file__).resolve().parent / "servidores"
SERVIDORES = {
    "sheets": "sheets_server.py",
    "gmail": "gmail_server.py",
    "calendario": "calendario_server.py",
}


class Plataformas:
    def __init__(self):
        self.herramientas = {}
        self.caidas = {}  # servidores que no han arrancado y por qué
        self._sesiones = {}
        self._pila = None

    async def __aenter__(self):
        self._pila = AsyncExitStack()
        await self._pila.__aenter__()
        try:
            for nombre, archivo in SERVIDORES.items():
                try:
                    params = StdioServerParameters(
                        command=sys.executable, args=[str(SERVIDORES_DIR / archivo)], env=dict(os.environ)
                    )
                    lectura, escritura = await self._pila.enter_async_context(stdio_client(params))
                    sesion = await self._pila.enter_async_context(ClientSession(lectura, escritura))
                    await sesion.initialize()
                    lista = await sesion.list_tools()
                except Exception as e:  # si una plataforma no arranca, la app sigue con las demás
                    self.caidas[nombre] = str(e)
                    continue
                self._sesiones[nombre] = sesion
                for h in lista.tools:
                    # mcp 1.x lo llama inputSchema y mcp 2.x input_schema
                    esquema = getattr(h, "inputSchema", None) or getattr(h, "input_schema", None) or {}
                    self.herramientas[h.name] = {"servidor": nombre, "descripcion": h.description or "", "schema": esquema}
        except BaseException:
            # si algo falla a medias, se cierran los servidores ya abiertos: si no, sus procesos dejan la app colgada
            await self._pila.aclose()
            raise
        return self

    async def __aexit__(self, *args):
        await self._pila.aclose()

    def definiciones_ollama(self):
        return [
            {"type": "function", "function": {"name": n, "description": h["descripcion"], "parameters": h["schema"]}}
            for n, h in self.herramientas.items()
        ]

    async def llamar(self, nombre, argumentos):
        servidor = self.herramientas[nombre]["servidor"]
        resultado = await self._sesiones[servidor].call_tool(nombre, argumentos)
        return "\n".join(c.text for c in resultado.content if getattr(c, "type", "") == "text")
