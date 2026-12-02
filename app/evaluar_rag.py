"""Mide el RAG sobre las preguntas anotadas de data/eval/preguntas.jsonl.

Modo normal (rápido, solo el buscador):
- acierto@3: en las preguntas con respuesta, alguno de los 3 fragmentos recuperados contiene la frase esperada.
- abstención por umbral: en las preguntas sin respuesta, la similitud máxima queda por debajo del umbral.
Modo --completo (lento, usa el modelo): pasa cada pregunta por investigador + verificador, como en la app, y mide
- abstención correcta: preguntas sin respuesta en las que el sistema se abstiene,
- cobertura: preguntas con respuesta que el sistema responde (no se abstiene).
Guarda el resultado en medicion/ para que la cifra de la memoria sea reproducible.

Con --dificiles usa data/eval/preguntas_dificiles.jsonl (propuesta del profesor, 30-11): preguntas reformuladas con
otras palabras, preguntas que mezclan dos políticas («esperado_todos»: tienen que salir todas las frases entre los 3
fragmentos) y preguntas «casi» respondibles, donde suele fallar la abstención. El resultado se da también por grupo.
"""
import json
import re
import sys

from config import EVAL, K, RAIZ, UMBRAL
from rag import buscar


def normalizar(texto):
    return re.sub(r"\s+", " ", texto).strip().lower()


DIFICILES = "--dificiles" in sys.argv
SUFIJO = "_dificiles" if DIFICILES else ""


def cargar():
    archivo = "preguntas_dificiles.jsonl" if DIFICILES else "preguntas.jsonl"
    return [json.loads(l) for l in (EVAL / archivo).read_text(encoding="utf-8").splitlines() if l.strip()]


def tiene_respuesta(p):
    return bool(p.get("esperado") or p.get("esperado_todos"))


def por_grupo(filas, campo):
    """Acierto por grupo (reformulada, mezcla, casi) cuando las preguntas lo llevan."""
    grupos = {}
    for f in filas:
        if f.get("grupo"):
            grupos.setdefault(f["grupo"], []).append(f[campo])
    return {g: {"correctas": sum(v), "total": len(v)} for g, v in grupos.items()}


def evaluar_buscador(preguntas):
    filas, con, sin = [], [], []
    for p in preguntas:
        fragmentos, _ = buscar(p["pregunta"], k=K)
        maxima = max((f["similitud"] for f in fragmentos), default=0.0)
        if p.get("esperado_todos"):
            # pregunta que mezcla dos políticas: tienen que aparecer TODAS las frases entre los fragmentos recuperados
            acierto = all(any(normalizar(e) in normalizar(f["texto"]) for f in fragmentos) for e in p["esperado_todos"])
            con.append(acierto)
            tipo = "con respuesta"
        elif p.get("esperado"):
            # "esperado" puede ser una frase o una lista de frases válidas (la de la política o la de la ley)
            esperados = p["esperado"] if isinstance(p["esperado"], list) else [p["esperado"]]
            acierto = any(normalizar(e) in normalizar(f["texto"]) for e in esperados for f in fragmentos)
            con.append(acierto)
            tipo = "con respuesta"
        else:
            acierto = maxima < UMBRAL
            sin.append(acierto)
            tipo = "sin respuesta"
        filas.append({"pregunta": p["pregunta"], "grupo": p.get("grupo", ""), "tipo": tipo, "acierto": acierto, "similitud_max": maxima,
                      "recuperados": [f"{f['doc']} ({f['similitud']})" for f in fragmentos]})
        print(f"{'OK ' if acierto else 'MAL'} | {tipo:13} | sim. máx {maxima:.3f} | {p['pregunta']}")
    resumen = {
        "k": K, "umbral": UMBRAL,
        "acierto_at_3": round(sum(con) / len(con), 3) if con else None, "preguntas_con_respuesta": len(con),
        "abstencion_por_umbral": round(sum(sin) / len(sin), 3) if sin else None, "preguntas_sin_respuesta": len(sin),
    }
    if any(f["grupo"] for f in filas):
        resumen["por_grupo"] = por_grupo(filas, "acierto")
        print("Por grupo:", resumen["por_grupo"])
    print(f"\nacierto@{K}: {resumen['acierto_at_3']} sobre {len(con)} preguntas · "
          f"abstención solo por umbral: {resumen['abstencion_por_umbral']} sobre {len(sin)} preguntas · umbral {UMBRAL}")
    con_sims = [f["similitud_max"] for f in filas if f["tipo"] == "con respuesta"]
    sin_sims = [f["similitud_max"] for f in filas if f["tipo"] == "sin respuesta"]
    if con_sims and sin_sims:
        print(f"Similitud mínima con respuesta: {min(con_sims):.3f} · máxima sin respuesta: {max(sin_sims):.3f}.")
        if max(sin_sims) >= min(con_sims):
            print("Las dos distribuciones se solapan: el umbral solo no basta y la abstención depende del investigador "
                  "y del verificador. Mídelo con: python evaluar_rag.py --completo")
    salida = RAIZ / "medicion" / f"evaluacion_rag{SUFIJO}.json"
    salida.write_text(json.dumps({"resumen": resumen, "detalle": filas}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado en {salida}")


def evaluar_completo(preguntas):
    from agentes import investigar
    filas, cobertura, abstencion = [], [], []
    tokens = {"entrada": 0, "salida": 0}
    for i, p in enumerate(preguntas, 1):
        traza = {"agentes": {}, "recuperacion": []}
        r = investigar(p["pregunta"], traza)
        for a in ("investigador", "verificador"):
            for c in tokens:
                tokens[c] += traza["agentes"].get(a, {}).get(c, 0)
        if tiene_respuesta(p):
            ok = not r["abstencion"]
            cobertura.append(ok)
            tipo = "con respuesta"
        else:
            ok = r["abstencion"]
            abstencion.append(ok)
            tipo = "sin respuesta"
        filas.append({"pregunta": p["pregunta"], "grupo": p.get("grupo", ""), "tipo": tipo, "correcto": ok, "abstencion": r["abstencion"],
                      "motivo": r["motivo"], "respuesta": r["respuesta"]})
        print(f"[{i}/{len(preguntas)}] {'OK ' if ok else 'MAL'} | {tipo:13} | {'se abstiene' if r['abstencion'] else 'responde'} "
              f"{('(' + r['motivo'] + ')') if r['motivo'] else ''} | {p['pregunta']}")
    resumen = {
        "umbral": UMBRAL,
        "cobertura": round(sum(cobertura) / len(cobertura), 3) if cobertura else None, "preguntas_con_respuesta": len(cobertura),
        "abstencion_correcta": round(sum(abstencion) / len(abstencion), 3) if abstencion else None, "preguntas_sin_respuesta": len(abstencion),
        "tokens_totales": tokens,
    }
    if any(f["grupo"] for f in filas):
        resumen["por_grupo"] = por_grupo(filas, "correcto")
        print("Por grupo:", resumen["por_grupo"])
    print(f"\nCobertura (responde cuando debe): {resumen['cobertura']} sobre {len(cobertura)} · "
          f"abstención correcta (calla cuando debe): {resumen['abstencion_correcta']} sobre {len(abstencion)}")
    salida = RAIZ / "medicion" / f"evaluacion_rag_completa{SUFIJO}.json"
    salida.write_text(json.dumps({"resumen": resumen, "detalle": filas}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado en {salida}")


if __name__ == "__main__":
    preguntas = cargar()
    if "--completo" in sys.argv:
        evaluar_completo(preguntas)
    else:
        evaluar_buscador(preguntas)
