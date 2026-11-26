"""Una sesión completa: orquestador → investigador/verificador → ejecutor. Guarda la traza en logs/trazas.jsonl."""
import json
import time
import uuid
from datetime import datetime

from agentes import ejecutar, investigar, orquestar_plan
from config import LOGS, MODELO_CHAT, MODELO_EMBED

AYUDA = ("Puedo responder dudas sobre las políticas de la tienda citando la documentación, consultar pedidos, registrar "
         "incidencias, preparar respuestas a clientes en Gmail y agendar llamadas. ¿Qué necesitas?")


async def atender(peticion, plataformas):
    inicio = time.time()
    traza = {
        "id": uuid.uuid4().hex[:8], "fecha": datetime.now().isoformat(timespec="seconds"),
        "modelo_chat": MODELO_CHAT, "modelo_embed": MODELO_EMBED,
        "peticion": peticion, "agentes": {}, "pasos": [], "recuperacion": [],
        "plataformas_caidas": plataformas.caidas,
    }
    plan = orquestar_plan(peticion, traza)
    traza["plan"] = plan

    partes, politicas = [], None
    if plan["consulta_conocimiento"]:
        politicas = investigar(plan["consulta_conocimiento"], traza)
        partes.append(politicas["respuesta"])
        traza["abstencion"] = politicas["abstencion"]
        traza["motivo_abstencion"] = politicas["motivo"]
        traza["fuentes"] = politicas["fuentes"]
    if plan["accion"]:
        contexto = politicas["respuesta"] if politicas and not politicas["abstencion"] else ""
        partes.append(await ejecutar(plan["accion"], contexto, plataformas, traza))
    if not partes:
        partes.append(AYUDA)

    traza["respuesta"] = "\n\n".join(p for p in partes if p)
    traza["segundos"] = round(time.time() - inicio, 2)
    traza["tokens_totales"] = {
        "entrada": sum(a.get("entrada", 0) for a in traza["agentes"].values()),
        "salida": sum(a.get("salida", 0) for a in traza["agentes"].values()),
        "cacheados": sum(a.get("cacheados", 0) for a in traza["agentes"].values()),
        "embeddings": traza["agentes"].get("embeddings", {}).get("tokens", 0),
    }
    with open(LOGS / "trazas.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(traza, ensure_ascii=False) + "\n")
    return traza
