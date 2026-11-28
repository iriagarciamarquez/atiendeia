"""Ollama SIMULADO, solo para comprobar que la app arranca en cualquier ordenador sin descargar los modelos.

Imita la API de Ollama que usa la app (/api/tags, /api/embed, /api/chat, /api/pull) con respuestas fijas:
- embeddings: un vector de 768 números calculado a partir de las palabras del texto (sin inteligencia);
- chat: si se piden herramientas, pide una (buscar_pedido o listar_correos) y luego contesta un texto fijo;
  si se pide JSON, rellena el esquema (el orquestador clasifica como «caso» si hay un HG-… o la palabra correo).

NO sirve para medir nada: las cifras de medicion/ salen siempre del Ollama real.
Uso suelto: python pruebas/ollama_falso.py 11500   (y en app/.env, OLLAMA_HOST=http://127.0.0.1:11500)
"""
import hashlib
import json
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODELOS = ["qwen3:4b-instruct", "nomic-embed-text:latest"]
DIMENSION = 768


def vector(texto):
    v = [0.001] * DIMENSION  # nunca todo ceros: la app normaliza el vector
    for palabra in re.findall(r"\w+", texto.lower()):
        v[int(hashlib.md5(palabra.encode("utf-8")).hexdigest(), 16) % DIMENSION] += 1.0
    return v


def rellenar(esquema, texto_usuario):
    """Devuelve un objeto que cumple el esquema JSON pedido."""
    tipo = esquema.get("type")
    if "enum" in esquema:
        opciones = esquema["enum"]
        if "caso" in opciones:
            return "caso" if re.search(r"HG-\d+|correo|incidencia", texto_usuario, re.I) else "politica"
        return opciones[0]
    if tipo == "object":
        return {k: rellenar(v, texto_usuario) for k, v in esquema.get("properties", {}).items()}
    return {"boolean": True, "array": [], "integer": 0, "number": 0}.get(tipo, "Comprobado en la prueba de arranque")


def responder_chat(cuerpo):
    mensajes = cuerpo.get("messages", [])
    usuario = " ".join(m.get("content") or "" for m in mensajes if m.get("role") == "user")
    mensaje = {"role": "assistant", "content": ""}
    if cuerpo.get("format"):
        mensaje["content"] = json.dumps(rellenar(cuerpo["format"], usuario), ensure_ascii=False)
    elif cuerpo.get("tools") and not any(m.get("role") == "tool" for m in mensajes):
        nombres = {t["function"]["name"] for t in cuerpo["tools"]}
        pedido = re.search(r"HG-\d+", usuario)
        if pedido and "buscar_pedido" in nombres:
            llamada = {"name": "buscar_pedido", "arguments": {"pedido": pedido.group(0)}}
        else:
            llamada = {"name": "listar_correos", "arguments": {"maximo": 3}}
        mensaje["tool_calls"] = [{"function": llamada}]
    elif cuerpo.get("tools"):
        mensaje["content"] = "He consultado las plataformas. (Respuesta fija del Ollama simulado.)"
    else:
        mensaje["content"] = "Según la documentación, esto es una respuesta fija del Ollama simulado [1]."
    return {"model": cuerpo.get("model"), "message": mensaje, "done": True,
            "prompt_eval_count": len(json.dumps(mensajes)) // 4, "eval_count": len(mensaje["content"]) // 4 + 1}


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, datos):
        cuerpo = json.dumps(datos, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path == "/api/tags":
            return self._json({"models": [{"name": m} for m in MODELOS]})
        self.send_error(404)

    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path == "/api/embed":
            textos = cuerpo["input"] if isinstance(cuerpo["input"], list) else [cuerpo["input"]]
            return self._json({"embeddings": [vector(t) for t in textos], "prompt_eval_count": sum(len(t) // 4 for t in textos)})
        if self.path == "/api/chat":
            return self._json(responder_chat(cuerpo))
        if self.path == "/api/pull":
            return self._json({"status": "success"})
        self.send_error(404)


def arrancar(puerto=0):
    """Arranca el Ollama simulado en un hilo. Devuelve (servidor, puerto)."""
    servidor = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, servidor.server_address[1]


if __name__ == "__main__":
    servidor, puerto = arrancar(int(sys.argv[1]) if len(sys.argv) > 1 else 11500)
    print(f"Ollama simulado en http://127.0.0.1:{puerto}  (Ctrl+C para parar)")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
