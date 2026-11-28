"""Servidor web de AtiendeIA en localhost (biblioteca estándar de Python, sin framework)."""
import asyncio
import json
import os
import urllib.error
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import guardia
from analisis import analizar
from config import APP, MODELO_CHAT, MODELO_EMBED, MODO_PLATAFORMAS, OLLAMA_HOST, PUERTO, UMBRAL
from llm import estado_ollama
from plataformas import Plataformas
from rag import indexar, indice_actualizado, indice_listo
from sesion import atender

PAGINA = APP / "static" / "index.html"


async def _atender(peticion):
    async with Plataformas() as p:
        return await atender(peticion, p)


async def _confirmar(pid):
    item = guardia.quitar(pid)
    if not item:
        return {"ok": False, "error": "Esa acción ya no está pendiente"}
    async with Plataformas() as p:
        if item["herramienta"] not in p.herramientas:
            return {"ok": False, "error": "La plataforma no está disponible ahora"}
        argumentos = {k: v for k, v in item["argumentos"].items() if k != "aviso_revision"}  # nota interna, no va a la plataforma
        return {"ok": True, "resultado": await p.llamar(item["herramienta"], argumentos)}


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silencia el log por petición
        pass

    def _enviar(self, codigo, tipo, cuerpo):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _json(self, codigo, datos):
        self._enviar(codigo, "application/json; charset=utf-8", json.dumps(datos, ensure_ascii=False).encode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            self._enviar(200, "text/html; charset=utf-8", PAGINA.read_bytes())
        elif self.path == "/api/pendientes":
            self._json(200, guardia.listar())
        elif self.path == "/api/estado":
            ollama = estado_ollama()
            self._json(200, {"modelo_chat": MODELO_CHAT, "modelo_embed": MODELO_EMBED,
                             "plataformas": MODO_PLATAFORMAS, "indice": indice_listo(), "umbral": UMBRAL,
                             "ollama": ollama["conectado"], "modelos_faltan": ollama["faltan"]})
        elif self.path == "/api/analisis":  # análisis de incidencias: solo cuentas, sin modelo
            try:
                self._json(200, analizar())
            except Exception as e:
                self._json(500, {"error": f"No se ha podido hacer el análisis: {e}"})
        else:
            self.send_error(404)

    def do_POST(self):
        largo = int(self.headers.get("Content-Length", 0))
        try:
            datos = json.loads(self.rfile.read(largo) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "Petición mal formada"})
        try:
            if self.path == "/api/preguntar":
                peticion = (datos.get("pregunta") or "").strip()[:2000]
                if not peticion:
                    return self._json(400, {"error": "Escribe una pregunta"})
                if not indice_listo():
                    return self._json(400, {"error": "Falta el índice de documentos. Ejecuta: python indexar.py"})
                return self._json(200, asyncio.run(_atender(peticion)))
            if self.path == "/api/confirmar":
                return self._json(200, asyncio.run(_confirmar(datos.get("id", ""))))
            if self.path == "/api/descartar":
                return self._json(200, {"ok": bool(guardia.quitar(datos.get("id", "")))})
            self.send_error(404)
        except urllib.error.HTTPError as e:  # Ollama responde, pero con un error (modelo no descargado, sin memoria…)
            try:
                detalle = json.loads(e.read().decode("utf-8")).get("error", "")
            except Exception:
                detalle = ""
            self._json(502, {"error": f"Ollama ha devuelto un error ({e.code}): {detalle or e.reason}"})
        except TimeoutError:
            self._json(504, {"error": "El modelo ha tardado demasiado en responder. Prueba de nuevo o con una petición más corta."})
        except urllib.error.URLError:
            self._json(503, {"error": "No puedo conectar con Ollama. Comprueba que está abierto (ollama serve)."})
        except Exception as e:
            self._json(500, {"error": f"No se ha podido completar: {e}"})


class Servidor(ThreadingHTTPServer):
    # En Windows, SO_REUSEADDR deja abrir un puerto que ya usa otro programa y las peticiones se reparten al azar
    # entre los dos; sin él, un puerto ocupado da error y se prueba el siguiente.
    allow_reuse_address = os.name != "nt"
    daemon_threads = True


def preparar():
    """Comprobaciones al arrancar: Ollama, modelos e índice. Avisa con claridad en lugar de fallar más tarde."""
    ollama = estado_ollama()
    if not ollama["conectado"]:
        print(f"AVISO: no puedo conectar con Ollama en {OLLAMA_HOST}. Abre la aplicación Ollama (o ejecuta: ollama serve).")
        print("       La web arranca igualmente, pero no podrá responder hasta que Ollama esté abierto.")
    for modelo in ollama["faltan"] if ollama["conectado"] else []:
        print(f"AVISO: falta el modelo {modelo}. Descárgalo con: ollama pull {modelo}")
    if indice_actualizado():
        return
    if ollama["conectado"] and MODELO_EMBED not in ollama["faltan"]:
        print("El índice de documentos falta o no corresponde a data/corpus: creándolo (tarda unos segundos)…")
        r = indexar()
        print(f"Índice listo: {r['documentos']} documentos, {r['fragmentos']} fragmentos.")
    elif not indice_listo():
        print("AVISO: falta el índice de documentos. Cuando Ollama esté abierto, ejecuta: python indexar.py")
    else:
        print("AVISO: el índice no corresponde a los documentos actuales. Cuando Ollama esté abierto, ejecuta: python indexar.py")


def abrir_servidor():
    """Usa el puerto configurado (8000) y, si está ocupado, los diez siguientes."""
    for puerto in range(PUERTO, PUERTO + 11):
        try:
            return Servidor(("127.0.0.1", puerto), Manejador), puerto
        except OSError:
            print(f"El puerto {puerto} está ocupado, pruebo el siguiente.")
    raise SystemExit(f"No hay ningún puerto libre entre {PUERTO} y {PUERTO + 10}. Cambia PUERTO en app/.env.")


if __name__ == "__main__":
    preparar()
    servidor, puerto = abrir_servidor()
    url = f"http://localhost:{puerto}"
    print(f"AtiendeIA en marcha. Abre en el navegador: {url}  (Ctrl+C para parar)")
    if os.getenv("ABRIR_NAVEGADOR", "1") == "1":
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("AtiendeIA parada.")
