"""Llamadas a Ollama: chat (con herramientas o salida JSON) y embeddings. Devuelve siempre el uso de tokens."""
import json
import re
import time
import urllib.request

from config import MAX_TOKENS, MAX_TOKENS_JSON, MODELO_CHAT, NUM_CTX, MODELO_EMBED, OLLAMA_HOST, SEMILLA


def _post(ruta, cuerpo, timeout=900):
    peticion = urllib.request.Request(
        f"{OLLAMA_HOST}{ruta}",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(peticion, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def quitar_razonamiento(texto):
    """Si el modelo cuela su razonamiento interno (<think>…</think>), se descarta y se queda solo la respuesta."""
    if "</think>" in texto:
        texto = texto.split("</think>")[-1]
    return re.sub(r"<think>.*", "", texto, flags=re.S).strip()


def chat(mensajes, herramientas=None, formato=None, max_tokens=MAX_TOKENS):
    """Una llamada al modelo. formato = esquema JSON para obligar a una salida estructurada.
    max_tokens limita la longitud de la respuesta para que el modelo no se quede generando sin fin."""
    cuerpo = {
        "model": MODELO_CHAT,
        "messages": mensajes,
        "stream": False,
        "think": False,  # esfuerzo de razonamiento: desactivado (ver DECISIONES.md)
        "options": {"temperature": 0, "seed": SEMILLA, "num_predict": max_tokens, "num_ctx": NUM_CTX},
    }
    if herramientas:
        cuerpo["tools"] = herramientas
    if formato:
        cuerpo["format"] = formato
    inicio = time.time()
    r = _post("/api/chat", cuerpo)
    uso = {
        "entrada": r.get("prompt_eval_count", 0),
        "salida": r.get("eval_count", 0),
        "cacheados": r.get("prompt_eval_cached_count", 0),
        "segundos": round(time.time() - inicio, 2),
    }
    mensaje = r["message"]
    mensaje["content"] = quitar_razonamiento(mensaje.get("content") or "")
    return mensaje, uso


def chat_json(mensajes, esquema):
    """Llamada con salida JSON validada por esquema. Devuelve (dict, uso)."""
    mensaje, uso = chat(mensajes, formato=esquema, max_tokens=MAX_TOKENS_JSON)
    try:
        return json.loads(mensaje.get("content") or "{}"), uso
    except json.JSONDecodeError:
        return {}, uso


def embeber(textos):
    """Convierte textos en vectores con el modelo de embeddings. Devuelve (vectores, tokens)."""
    r = _post("/api/embed", {"model": MODELO_EMBED, "input": textos})
    return r["embeddings"], r.get("prompt_eval_count", 0)


def estado_ollama():
    """Comprueba antes de arrancar que Ollama responde y que los dos modelos están descargados.
    Devuelve {"conectado": bool, "faltan": [modelos sin descargar], "error": texto}."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=5) as r:
            nombres = {m.get("name", "") for m in json.loads(r.read().decode("utf-8")).get("models", [])}
    except Exception as e:
        return {"conectado": False, "faltan": [MODELO_CHAT, MODELO_EMBED], "error": str(e)}
    # Ollama guarda "nomic-embed-text" como "nomic-embed-text:latest"
    faltan = [m for m in (MODELO_CHAT, MODELO_EMBED) if m not in nombres and f"{m}:latest" not in nombres]
    return {"conectado": True, "faltan": faltan, "error": ""}
