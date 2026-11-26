"""Tarea en bucle: cada cierto tiempo revisa la bandeja de atención al cliente y prepara cada caso nuevo.

- Qué se repite: listar correos y, por cada correo no procesado, una sesión completa de agentes.
- Cada cuánto: INTERVALO_MIN minutos (por defecto 10).
- Condición de parada: MAX_VUELTAS vueltas, o PRESUPUESTO_TOKENS gastados, o 3 errores seguidos, o Ctrl+C.
- Incidencias y borradores quedan PENDIENTES de confirmar en la web: el bucle nunca escribe nada por su cuenta.
Uso: python vigilar.py   ·   prueba rápida: python vigilar.py --una
"""
import asyncio
import json
import os
import sys
import time

from config import DATOS
from plataformas import Plataformas
from sesion import atender

INTERVALO_MIN = float(os.getenv("INTERVALO_MIN", "10"))
MAX_VUELTAS = int(os.getenv("MAX_VUELTAS", "12"))
PRESUPUESTO_TOKENS = int(os.getenv("PRESUPUESTO_TOKENS", "200000"))
PROCESADOS = DATOS / "procesados.json"


def _cargar():
    return set(json.loads(PROCESADOS.read_text(encoding="utf-8"))) if PROCESADOS.exists() else set()


async def vuelta(procesados):
    gastados = 0
    async with Plataformas() as p:
        if "listar_correos" not in p.herramientas:
            raise RuntimeError("Gmail no está disponible")
        lista = await p.llamar("listar_correos", {"maximo": 10})
        ids = [l.split(" | ")[0] for l in lista.splitlines() if " | " in l]
        for correo_id in ids:
            if correo_id in procesados:
                continue
            traza = await atender(f"Lee el correo {correo_id}, consulta el pedido, registra la incidencia si hace falta y prepara un borrador de respuesta al cliente.", p)
            gastados += traza["tokens_totales"]["entrada"] + traza["tokens_totales"]["salida"]
            procesados.add(correo_id)
            PROCESADOS.write_text(json.dumps(sorted(procesados)), encoding="utf-8")
            print(f"  {correo_id}: {traza['respuesta'][:100]}…")
    return gastados


if __name__ == "__main__":
    una = "--una" in sys.argv
    procesados, total, errores = _cargar(), 0, 0
    for n in range(1, (1 if una else MAX_VUELTAS) + 1):
        print(f"Vuelta {n} · tokens gastados hasta ahora: {total}")
        try:
            gastado = asyncio.run(vuelta(procesados))
            total += gastado
            errores = 0
            print(f"  tokens de esta vuelta: {gastado}")
        except Exception as e:
            errores += 1
            print(f"  error: {e}")
            if errores >= 3:
                print("Parada: 3 errores seguidos.")
                break
        if total >= PRESUPUESTO_TOKENS:
            print(f"Parada: presupuesto de {PRESUPUESTO_TOKENS} tokens alcanzado.")
            break
        if not una and n < MAX_VUELTAS:
            time.sleep(INTERVALO_MIN * 60)
    print(f"Fin. Tokens totales: {total}")
