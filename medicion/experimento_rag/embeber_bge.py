"""Experimento: el mismo troceo que usa la app (V2) vectorizado con bge-m3 (multilingüe) en vez de nomic-embed-text.
bge-m3 no usa prefijos search_document/search_query. Guarda V2_bge.npy y preguntas_bge.npy.
Uso, desde app/ (antes: ollama pull bge-m3):  python ../medicion/experimento_rag/embeber_bge.py"""
import json, os, sys
from pathlib import Path
import numpy as np
os.environ["OLLAMA_EMBED_MODEL"] = "bge-m3"
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app"))
from llm import embeber
AQUI = Path(__file__).resolve().parent
d = json.loads((AQUI / "textos.json").read_text(encoding="utf-8"))
def vect(textos):
    out = []
    for i in range(0, len(textos), 16):
        emb, _ = embeber(textos[i:i + 16]); out.extend(emb)
        print(f"  {min(i + 16, len(textos))}/{len(textos)}", flush=True)
    return np.array(out, dtype=np.float32)
print("V2 con bge-m3"); np.save(AQUI / "V2_bge.npy", vect([f["emb"] for f in d["V2"]]))
print("preguntas"); np.save(AQUI / "preguntas_bge.npy", vect([p["pregunta"] for p in d["preguntas"]]))
print("Listo. Avisa a Claude.")
