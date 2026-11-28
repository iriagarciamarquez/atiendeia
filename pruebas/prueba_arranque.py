"""Prueba de arranque: comprueba, SIN descargar los modelos, que la app arranca y responde en este ordenador.

Usa un Ollama simulado (pruebas/ollama_falso.py), así que comprueba la instalación, las tres plataformas MCP,
el índice, el servidor web y el recorrido de una petición por los agentes; NO la calidad de las respuestas.
Lo ejecuta GitHub Actions en Windows, macOS y Linux con Python 3.10 a 3.14 (.github/workflows/arranque.yml).

Uso, con el entorno de la app activado (o con app/.venv/…/python):
    python pruebas/prueba_arranque.py
"""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
APP = RAIZ / "app"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ollama_falso  # noqa: E402

fallos = []


def comprobar(condicion, texto, detalle=""):
    print(("  OK     " if condicion else "  FALLO  ") + texto, flush=True)
    if not condicion:
        fallos.append(texto)
        if detalle:
            print("         " + str(detalle)[-1500:].replace("\n", "\n         "))
    return condicion


def puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def pedir(url, datos=None, timeout=120):
    cuerpo = json.dumps(datos).encode("utf-8") if datos is not None else None
    peticion = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(peticion, timeout=timeout) as r:
        contenido = r.read().decode("utf-8")
        return r.status, (json.loads(contenido) if "json" in r.headers.get("Content-Type", "") else contenido)


def main():
    print(f"Prueba de arranque · Python {sys.version.split()[0]} · {sys.platform}", flush=True)
    _, puerto_ollama = ollama_falso.arrancar()
    trabajo = tempfile.mkdtemp(prefix="atiendeia_prueba_")
    entorno = dict(os.environ, OLLAMA_HOST=f"http://127.0.0.1:{puerto_ollama}", DIR_TRABAJO=trabajo,
                   ABRIR_NAVEGADOR="0", MODO_PLATAFORMAS="demo", PYTHONUTF8="1", PYTHONIOENCODING="utf-8")

    print("\n1. Dependencias")
    for modulo in ("mcp", "numpy", "pypdf"):
        r = subprocess.run([sys.executable, "-c", f"import {modulo}"], capture_output=True, text=True)
        comprobar(r.returncode == 0, f"import {modulo}", r.stderr)

    print("\n2. Plataformas MCP (probar.py)")
    r = subprocess.run([sys.executable, "probar.py"], cwd=APP, env=entorno, capture_output=True, text=True,
                       encoding="utf-8", timeout=180)
    salida = r.stdout + r.stderr
    comprobar(r.returncode == 0 and "CAÍDA" not in salida, "las tres plataformas arrancan", salida)
    for herramienta in ("buscar_pedido", "listar_correos", "listar_eventos"):
        comprobar(f"- {herramienta}" in salida, f"herramienta {herramienta} disponible", salida)
    comprobar("HG-10482 | Freidora" in salida, "Sheets devuelve el pedido HG-10482", salida)

    print("\n3. Mensaje claro si Ollama está cerrado (indexar.py)")
    cerrado = dict(entorno, OLLAMA_HOST=f"http://127.0.0.1:{puerto_libre()}")
    r = subprocess.run([sys.executable, "indexar.py"], cwd=APP, env=cerrado, capture_output=True, text=True,
                       encoding="utf-8", timeout=60)
    comprobar(r.returncode != 0 and "No puedo conectar con Ollama" in r.stderr, "avisa sin volcar un error de Python",
              r.stdout + r.stderr)

    print("\n4. Servidor web (con el puerto configurado ocupado a propósito)")
    ocupado = socket.socket()
    ocupado.bind(("127.0.0.1", 0))
    ocupado.listen()
    puerto = ocupado.getsockname()[1]
    proceso = subprocess.Popen([sys.executable, "servidor.py"], cwd=APP, env=dict(entorno, PUERTO=str(puerto)),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    lineas = []
    threading.Thread(target=lambda: [lineas.append(l) for l in proceso.stdout], daemon=True).start()
    url = None
    for _ in range(240):
        encontrada = next((m.group(1) for l in lineas for m in [re.search(r"(http://localhost:\d+)", l)] if m), None)
        if encontrada or proceso.poll() is not None:
            url = encontrada
            break
        time.sleep(0.5)
    registro = "".join(lineas)
    try:
        if not comprobar(url is not None, "el servidor arranca", registro):
            return
        comprobar(url != f"http://localhost:{puerto}", "con el puerto ocupado, usa el siguiente", registro)
        comprobar("Índice listo" in registro, "crea el índice solo al arrancar", registro)
        estado, pagina = pedir(url + "/")
        comprobar(estado == 200 and "AtiendeIA" in pagina, "la página principal carga")
        estado, datos = pedir(url + "/api/estado")
        comprobar(datos.get("indice") and datos.get("ollama") and not datos.get("modelos_faltan"),
                  "estado: índice listo, Ollama conectado, modelos presentes", datos)
        estado, datos = pedir(url + "/api/analisis")
        comprobar(estado == 200 and "error" not in datos, "el botón «Analizar» funciona", datos)
        estado, datos = pedir(url + "/api/preguntar", {"pregunta": "¿Cuánto cuesta devolver un producto?"})
        comprobar(estado == 200 and datos.get("respuesta"), "duda de política: pasa por orquestador, RAG y verificador", datos)
        estado, datos = pedir(url + "/api/preguntar", {"pregunta": "¿En qué estado está el pedido HG-10533?"})
        herramientas = [p.get("herramienta") for p in datos.get("pasos", [])]
        comprobar(estado == 200 and "buscar_pedido" in herramientas, "caso: el ejecutor llama a Sheets por MCP", datos)
        trazas = Path(trabajo) / "logs" / "trazas.jsonl"
        comprobar(trazas.exists() and len(trazas.read_text(encoding="utf-8").splitlines()) == 2,
                  "guarda la traza de cada sesión (en la carpeta de prueba, no en logs/)")
    except Exception as e:
        comprobar(False, f"petición al servidor: {e}", "".join(lineas))
    finally:
        proceso.terminate()
        try:
            proceso.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proceso.kill()
        ocupado.close()


if __name__ == "__main__":
    main()
    print("\nRESULTADO: " + ("TODO BIEN" if not fallos else f"{len(fallos)} FALLO(S): " + "; ".join(fallos)))
    sys.exit(1 if fallos else 0)
