"""RAG: leer la documentación de la empresa, trocearla por apartados, vectorizarla y buscar los fragmentos más
parecidos a una consulta con búsqueda híbrida: significado (vectores, coseno) + palabras exactas (BM25)."""
import hashlib
import json
import math
import re
import unicodedata

import numpy as np
from pypdf import PdfReader

from config import CORPUS, INDICE, K, MODELO_EMBED, SOLAPE, TAM_FRAGMENTO
from llm import embeber

EXTENSIONES = {".pdf", ".md", ".txt"}
# nomic-embed-text distingue documentos y consultas con un prefijo de tarea; bge-m3 (el que usamos) no lo necesita
CON_PREFIJO = MODELO_EMBED.startswith("nomic")
PREFIJO_DOC = "search_document: " if CON_PREFIJO else ""
PREFIJO_CONSULTA = "search_query: " if CON_PREFIJO else ""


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


def titulo_documento(ruta, texto):
    """Título del documento: su primera línea si es un encabezado markdown; si no, el nombre del archivo."""
    primera = texto.strip().splitlines()[0] if texto.strip() else ""
    return primera.lstrip("# ").strip() if primera.startswith("#") else ruta.stem


def trocear_por_apartados(texto):
    """Corta primero por apartados (líneas «## ...») y después trocea cada apartado.
    Cada fragmento empieza con el nombre de su apartado (p. ej. «Artículo 108. ...»): así un trozo suelto de la ley
    sigue diciendo de qué trata. Un PDF o un texto sin apartados se trocea entero, como antes."""
    fragmentos = []
    for parte in re.split(r"(?m)^(?=## )", texto):
        parte = parte.strip()
        if not parte:
            continue
        m = re.match(r"## (.+)", parte)
        apartado = m.group(1).strip() if m else ""
        cuerpo = parte[m.end():].strip() if m else parte
        for trozo in trocear(cuerpo):
            fragmentos.append(f"{apartado}\n{trozo}" if apartado else trozo)
    return fragmentos


def _documentos():
    return sorted(p for p in CORPUS.rglob("*") if p.suffix.lower() in EXTENSIONES)


def huella_corpus():
    """Resumen (SHA-256) de los documentos y de los parámetros del troceado. Si cambia un documento, el tamaño
    de fragmento o el modelo de embeddings, cambia la huella y el índice guardado ya no vale."""
    h = hashlib.sha256(f"{MODELO_EMBED}|{TAM_FRAGMENTO}|{SOLAPE}|apartados+titulo".encode("utf-8"))  # versión del troceo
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
            titulo = titulo_documento(doc, texto) if pagina in (None, 1) else titulo
            for trozo in trocear_por_apartados(texto):
                fragmentos.append({"id": len(fragmentos), "doc": doc.name, "pagina": pagina, "titulo": titulo, "texto": trozo})

    vectores, tokens = [], 0
    for i in range(0, len(fragmentos), 32):
        # se vectoriza el fragmento precedido del título de su documento (contexto para el embedding)
        lote = [PREFIJO_DOC + f"{f['titulo']}. {f['texto']}" for f in fragmentos[i:i + 32]]
        emb, t = embeber(lote)
        vectores.extend(emb)
        tokens += t
    matriz = np.array(vectores, dtype=np.float32)
    matriz /= np.linalg.norm(matriz, axis=1, keepdims=True)  # normalizar: el producto escalar pasa a ser el coseno

    np.save(INDICE / "vectores.npy", matriz)
    (INDICE / "fragmentos.json").write_text(json.dumps(fragmentos, ensure_ascii=False, indent=1), encoding="utf-8")
    (INDICE / "huella.txt").write_text(huella_corpus(), encoding="utf-8")
    return {"documentos": len(documentos), "fragmentos": len(fragmentos), "dimension": int(matriz.shape[1]), "tokens": tokens}


# ---------- BM25: búsqueda por palabras exactas ----------
# Complementa a los vectores: nomic-embed-text a veces no distingue términos concretos («contra reembolso»,
# «segunda mano», «factura»), y BM25 premia que la palabra aparezca, más cuanto más rara es en el corpus.
VACIAS = set("de la el en y a los las del que se un una por con para es al lo como su sus o no si le les me mi tu te "
             "que cual cuanto cuantos cuando como donde hay ha he este esta eso esa ser son esta estan puede pueden "
             "tiene tienen hacer".split())


def palabras(texto):
    """Minúsculas, sin tildes, sin palabras vacías y recortadas a 6 letras (una raíz muy simple: «devolver» y
    «devolución» comparten «devolu»)."""
    texto = "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")
    return [p[:6] for p in re.findall(r"[a-z0-9]+", texto) if p not in VACIAS and len(p) > 1]


class BM25:
    def __init__(self, textos, k1=1.5, b=0.75):
        self.docs = [palabras(t) for t in textos]
        self.n, self.k1, self.b = len(textos), k1, b
        self.media = sum(map(len, self.docs)) / max(1, self.n)
        self.df, self.tf = {}, []
        for d in self.docs:
            frec = {}
            for p in d:
                frec[p] = frec.get(p, 0) + 1
            self.tf.append(frec)
            for p in frec:
                self.df[p] = self.df.get(p, 0) + 1

    def puntuar(self, consulta):
        puntos = np.zeros(self.n)
        for p in set(palabras(consulta)):
            if p not in self.df:
                continue
            idf = math.log(1 + (self.n - self.df[p] + 0.5) / (self.df[p] + 0.5))
            for i, frec in enumerate(self.tf):
                f = frec.get(p, 0)
                if f:
                    puntos[i] += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(self.docs[i]) / self.media))
        return puntos


def fusion_rrf(*rankings, c=60):
    """Reciprocal Rank Fusion: cada lista da 1/(c + posición) a sus fragmentos y se suman. c = 60 es el valor
    estándar; no lo hemos ajustado a nuestras preguntas para no hacer trampa con la evaluación."""
    puntos = {}
    for ranking in rankings:
        for pos, i in enumerate(ranking):
            puntos[i] = puntos.get(i, 0) + 1 / (c + pos + 1)
    return sorted(puntos, key=lambda i: -puntos[i])


def indice_listo():
    return (INDICE / "vectores.npy").exists() and (INDICE / "fragmentos.json").exists()


_cache = {}


def _cargar():
    clave = (INDICE / "vectores.npy").stat().st_mtime
    if _cache.get("clave") != clave:
        fragmentos = json.loads((INDICE / "fragmentos.json").read_text(encoding="utf-8"))
        _cache.update(clave=clave, matriz=np.load(INDICE / "vectores.npy"), fragmentos=fragmentos,
                      bm25=BM25([f["texto"] for f in fragmentos]))
    return _cache["matriz"], _cache["fragmentos"], _cache["bm25"]


def indice_actualizado():
    """El índice existe y se hizo con los documentos y parámetros actuales."""
    archivo = INDICE / "huella.txt"
    return indice_listo() and archivo.exists() and archivo.read_text(encoding="utf-8").strip() == huella_corpus()


def buscar(consulta, k=K):
    """Devuelve los k fragmentos más relevantes y los tokens gastados.
    Búsqueda híbrida: se ordena por significado (coseno) y por palabras (BM25), y se combinan con RRF.
    Cada fragmento lleva su similitud del coseno, que es la que usa el umbral de abstención."""
    if not indice_listo():
        raise RuntimeError("El índice no existe. Ejecuta: python indexar.py")
    matriz, fragmentos, bm25 = _cargar()
    emb, tokens = embeber([PREFIJO_CONSULTA + consulta])
    q = np.array(emb[0], dtype=np.float32)
    q /= np.linalg.norm(q)
    similitudes = matriz @ q
    por_significado = list(np.argsort(-similitudes)[:50])
    por_palabras = list(np.argsort(-bm25.puntuar(consulta))[:50])
    mejores = fusion_rrf(por_significado, por_palabras)[:k]
    return [{**fragmentos[i], "similitud": round(float(similitudes[i]), 4)} for i in mejores], tokens
