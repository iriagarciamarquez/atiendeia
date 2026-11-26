"""Resume las trazas de logs/trazas.jsonl: tokens medios por sesión y por agente.
Es la fuente de las cifras de consumo por usuario de la memoria. Guarda medicion/tokens_ejecucion.json."""
import json
import sys
from pathlib import Path
from statistics import mean

from config import LOGS, MODELO_CHAT, RAIZ

if __name__ == "__main__":
    # por defecto, las trazas de la app; también se puede indicar otro archivo, p. ej. las de la medición entregada:
    #   python informe_tokens.py ../medicion/trazas_medicion.jsonl
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else LOGS / "trazas.jsonl"
    if not ruta.exists():
        raise SystemExit("Aún no hay trazas: usa la app y vuelve a ejecutar este script.")
    trazas = [json.loads(l) for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]
    # solo las sesiones hechas con el modelo actual (las de modelos anteriores no sirven para la memoria)
    trazas = [t for t in trazas if t.get("modelo_chat") == MODELO_CHAT]
    # si una petición se repitió (p. ej. tras corregir un fallo), cuenta solo su última ejecución
    ultimas = {}
    for t in trazas:
        ultimas[t["peticion"]] = t
    trazas = list(ultimas.values())
    if not trazas:
        raise SystemExit(f"No hay trazas con el modelo {MODELO_CHAT}: usa la app y vuelve a ejecutar este script.")
    agentes = sorted({a for t in trazas for a in t["agentes"] if a != "embeddings"})
    resumen = {"modelo": MODELO_CHAT, "sesiones": len(trazas), "por_sesion": {}, "por_agente": {}}
    for clave in ("entrada", "salida", "cacheados", "embeddings"):
        resumen["por_sesion"][clave] = round(mean(t["tokens_totales"].get(clave, 0) for t in trazas), 1)
    resumen["por_sesion"]["segundos"] = round(mean(t["segundos"] for t in trazas), 1)
    for a in agentes:
        resumen["por_agente"][a] = {
            clave: round(mean(t["agentes"].get(a, {}).get(clave, 0) for t in trazas), 1)
            for clave in ("llamadas", "entrada", "salida", "cacheados")
        }
    entrada = resumen["por_sesion"]["entrada"]
    resumen["fraccion_cacheada"] = round(resumen["por_sesion"]["cacheados"] / entrada, 3) if entrada else 0
    print(json.dumps(resumen, ensure_ascii=False, indent=2))
    salida = RAIZ / "medicion" / "tokens_ejecucion.json"
    salida.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado en {salida}")
