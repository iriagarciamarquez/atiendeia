"""RAG: leer la documentación de la empresa, trocearlos, vectorizarlos y buscar los más parecidos a una consulta."""
import hashlib
import json
import re

import numpy as np
from pypdf import PdfReader

from config import CORPUS, INDICE, K, MODELO_EMBED, SOLAPE, TAM_FRAGMENTO
from llm import embeber

EXTENSIONES = {".pdf", ".md", ".txt"}
# nomic-embed-text distingue documentos y consultas con un prefijo de tarea
PREFIJO_DOC = "search_document: "
PREFIJO_CONSULTA = "search_query: "


def leer_documento(ruta):
    """Devuelve una lista de (página, texto). Los PDF se leen página a página para poder citar la página."""
    if ruta.suffix.lower() == ".pdf":
        return [(i + 1, p.extract_text() or "") for i, p in enumerate(PdfReader(ruta).pages)]
    return [(None, ruta.read_text(encoding="utf-8"))]


def trocear(texto, tam=TAM_FRAGMENTO, solape=SOLAPE):
    """Corta el texto en fragmentos de ~tam caracteres, intentando cortar en un salto de línea o un punto,
    y repite los últimos `solape` caracteres al principio del siguiente para no partir una idea por la mitad."""
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto).strip()
    fragmentos, inicio = [], 0
    while inicio < len(texto):
        fin = min(inicio + tam, len(texto))
        if fin < len(texto):
            corte = texto.rfind("\n", inicio + tam // 2, fin)
            if corte == -1:
                corte = texto.rfind(". ", inicio + tam // 2, fin)
            if corte != -1:
                fin = corte + 1
        fragmento = texto[inicio:fin].strip()
        if fragmento:
            fragmentos.append(fragmento)
        if fin >= len(texto):
            break
        inicio = max(fin - solape, inicio + 1)
    return fragmentos


def _documentos():
    return sorted(p for p in CORPUS.rglob("*") if p.suffix.lower() in EXTENSIONES)


def huella_corpus():
    """Resumen (SHA-256) de los documentos y de los parámetros del troceado. Si cambia un documento, el tamaño
    de fragmento o el modelo de embeddings, cambia la huella y el índice guardado ya no vale."""
    h = hashlib.sha256(f"{MODELO_EMBED}|{TAM_FRAGMENTO}|{SOLAPE}".encode("utf-8"))
    for doc in _documentos():
        h.update(doc.relative_to(CORPUS).as_posix().encode("utf-8"))
        h.update(doc.read_bytes().replace(b"\r\n", b"\n"))  # mismo resultado en Windows (CRLF) y en Mac/Linux (LF)
    return h.hexdigest()


def indexar():
    """Construye el índice: fragmentos en data/indice/fragmentos.json y vectores en data/indice/vectores.npy."""
    documentos = _documentos()
    if not documentos:
        raise RuntimeError(f"No hay documentos en {CORPUS}")
    fragmentos = []
    for doc in documentos:
        for pagina, texto in leer_documento(doc):
            for trozo in trocear(texto):
                fragmentos.append({"id": len(fragmentos), "doc": doc.name, "pagina": pagina, "texto": trozo})

    vectores, tokens = [], 0
    for i in range(0, len(fragmentos), 32):
        lote = [PREFIJO_DOC + f["texto"] for f in fragmentos[i:i + 32]]
        emb, t = embeber(lote)
        vectores.extend(emb)
        tokens += t
    matriz = np.array(vectores, dtype=np.float32)
    matriz /= np.linalg.norm(matriz, axis=1, keepdims=True)  # normalizar: el producto escalar pasa a ser el coseno

    np.save(INDICE / "vectores.npy", matriz)
    (INDICE / "fragmentos.json").write_text(json.dumps(fragmentos, ensure_ascii=False, indent=1), encoding="utf-8")
    (INDICE / "huella.txt").write_text(huella_corpus(), encoding="utf-8")
    return {"documentos": len(documentos), "fragmentos": len(fragmentos), "dimension": int(matriz.shape[1]), "tokens": tokens}


def indice_listo():
    return (INDICE / "vectores.npy").exists() and (INDICE / "fragmentos.json").exists()


def indice_actualizado():
    """El índice existe y se hizo con los documentos y parámetros actuales."""
    archivo = INDICE / "huella.txt"
    return indice_listo() and archivo.exists() and archivo.read_text(encoding="utf-8").strip() == huella_corpus()


def buscar(consulta, k=K):
    """Devuelve los k fragmentos más parecidos a la consulta (similitud del coseno) y los tokens gastados."""
    if not indice_listo():
        raise RuntimeError("El índice no existe. Ejecuta: python indexar.py")
    matriz = np.load(INDICE / "vectores.npy")
    fragmentos = json.loads((INDICE / "fragmentos.json").read_text(encoding="utf-8"))
    emb, tokens = embeber([PREFIJO_CONSULTA + consulta])
    q = np.array(emb[0], dtype=np.float32)
    q /= np.linalg.norm(q)
    similitudes = matriz @ q
    mejores = np.argsort(-similitudes)[:k]
    return [{**fragmentos[i], "similitud": round(float(similitudes[i]), 4)} for i in mejores], tokens
