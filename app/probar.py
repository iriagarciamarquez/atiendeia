"""Comprobación rápida SIN modelo: arranca las tres plataformas MCP y hace una lectura en cada una."""
import asyncio

from config import MODO_PLATAFORMAS
from plataformas import Plataformas


async def main():
    print(f"Modo de plataformas: {MODO_PLATAFORMAS}")
    async with Plataformas() as p:
        for nombre, error in p.caidas.items():
            print(f"CAÍDA {nombre}: {error}")
        print("Herramientas disponibles:")
        for nombre, h in p.herramientas.items():
            print(f"  - {nombre} ({h['servidor']})")
        for herramienta, args in [("buscar_pedido", {"pedido": "HG-10482"}), ("listar_incidencias", {}), ("listar_correos", {"maximo": 3}), ("listar_eventos", {"desde": "2026-12-01", "dias": 30})]:
            if herramienta in p.herramientas:
                print(f"\n{herramienta}:\n{await p.llamar(herramienta, args)}")


asyncio.run(main())
