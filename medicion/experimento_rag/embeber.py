"""Experimento del RAG (una vez): vectoriza con nomic-embed-text dos formas de trocear el corpus y las 62 preguntas,
para comparar sin tocar la app. Uso, desde app/:  python ../medicion/experimento_rag/embeber.py   (tarda 2-5 min)"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app"))
from llm import embeber
AQUI = Path(__file__).resolve().parent
d = json.loads((AQUI / "textos.json").read_text(encoding="utf-8"))
def vect(textos, prefijo):
    out = []
    for i in range(0, len(textos), 32):
        emb, _ = embeber([prefijo + t for t in textos[i:i + 32]]); out.extend(emb)
        print(f"  {min(i + 32, len(textos))}/{len(textos)}", flush=True)
    return np.array(out, dtype=np.float32)
for v in ("V1", "V2"):
    print(v); np.save(AQUI / f"{v}.npy", vect([f["emb"] for f in d[v]], "search_document: "))
print("preguntas"); np.save(AQUI / "preguntas.npy", vect([p["pregunta"] for p in d["preguntas"]], "search_query: "))
print("Listo. Avisa a Claude.")
