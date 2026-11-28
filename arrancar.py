"""Arranque de AtiendeIA en un solo paso, igual en Windows, macOS y Linux.

    Windows:      py arrancar.py        (o doble clic en arrancar.bat)
    macOS/Linux:  python3 arrancar.py   (o doble clic en arrancar.command en macOS)

Hace, en orden, lo mismo que los pasos del README:
  1. Comprueba que Python es 3.10 o superior.
  2. Crea el entorno virtual app/.venv (solo la primera vez).
  3. Instala app/requirements.txt (solo la primera vez o si cambia).
  4. Comprueba que Ollama responde; si está instalado pero cerrado, lo abre.
  5. Descarga los dos modelos si faltan (solo la primera vez, unos 3 GB).
  6. Arranca app/servidor.py, que crea el índice si hace falta y abre el navegador.

Con --solo-instalar hace solo los pasos 1 a 3 (no necesita Ollama).

Solo usa la biblioteca estándar, así que funciona con el Python del sistema antes de instalar nada.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
APP = RAIZ / "app"
VENV = APP / ".venv"
REQUISITOS = APP / "requirements.txt"
WINDOWS = os.name == "nt"


def paso(texto):
    print(f"\n==> {texto}", flush=True)


def salir(texto):
    print(f"\nNO SE HA PODIDO ARRANCAR: {texto}", flush=True)
    sys.exit(1)


def leer_env():
    """Lee app/.env (si existe) para usar el mismo OLLAMA_HOST y los mismos modelos que la app."""
    valores = {}
    ruta = APP / ".env"
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                valores[clave.strip()] = valor.strip()
    return {**valores, **os.environ}


ENV = leer_env()
OLLAMA_HOST = ENV.get("OLLAMA_HOST", "http://localhost:11434")
MODELOS = [ENV.get("OLLAMA_MODEL", "qwen3:4b-instruct"), ENV.get("OLLAMA_EMBED_MODEL", "nomic-embed-text")]


# ---------- 1. Python ----------
def comprobar_python():
    paso(f"Python {sys.version.split()[0]} ({sys.executable})")
    if sys.version_info < (3, 10):
        salir("hace falta Python 3.10 o superior. Descárgalo de https://www.python.org/downloads/ "
              "(en Windows, marca «Add python.exe to PATH» al instalar).")


# ---------- 2. Entorno virtual ----------
def python_del_venv():
    return VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")


def crear_venv():
    py = python_del_venv()
    if py.exists() and subprocess.run([str(py), "-c", "import sys"], capture_output=True).returncode == 0:
        paso("Entorno virtual app/.venv: ya existe")
        return py
    if VENV.exists():  # copiado de otro ordenador o a medias: no sirve, se rehace
        shutil.rmtree(VENV, ignore_errors=True)
    paso("Creando el entorno virtual app/.venv (solo la primera vez)")
    r = subprocess.run([sys.executable, "-m", "venv", str(VENV)])
    if r.returncode != 0 or not py.exists():
        pista = " En Ubuntu/Debian instala antes: sudo apt install python3-venv" if sys.platform.startswith("linux") else ""
        salir("no se ha podido crear el entorno virtual." + pista)
    return py


# ---------- 3. Dependencias ----------
def instalar(py):
    huella = hashlib.sha256(REQUISITOS.read_bytes() + sys.version.encode()).hexdigest()
    marca = VENV / "instalado.txt"
    if marca.exists() and marca.read_text(encoding="utf-8").strip() == huella:
        paso("Dependencias: ya instaladas")
        return
    paso("Instalando las dependencias de app/requirements.txt (solo la primera vez; necesita internet)")
    subprocess.run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "-q", "--upgrade", "pip"])
    r = subprocess.run([str(py), "-m", "pip", "install", "--disable-pip-version-check", "-r", str(REQUISITOS)])
    if r.returncode != 0:
        salir("pip no ha podido instalar las dependencias (mira el error de arriba). Comprueba la conexión a internet "
              "y vuelve a ejecutar este mismo comando: retoma donde lo dejó.")
    marca.write_text(huella, encoding="utf-8")


# ---------- 4. Ollama ----------
def ollama_tags():
    try:
        with urllib.request.urlopen(f"{OLLAMA_HOST}/api/tags", timeout=5) as r:
            return {m.get("name", "") for m in json.loads(r.read().decode("utf-8")).get("models", [])}
    except Exception:
        return None


def buscar_ollama():
    """El ejecutable de Ollama, aunque no esté en el PATH (rutas por defecto del instalador oficial)."""
    candidatos = [shutil.which("ollama")]
    if WINDOWS:
        candidatos.append(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe")
    elif sys.platform == "darwin":
        candidatos += [Path("/Applications/Ollama.app/Contents/Resources/ollama"), Path("/usr/local/bin/ollama"),
                       Path("/opt/homebrew/bin/ollama")]
    else:
        candidatos += [Path("/usr/local/bin/ollama"), Path("/usr/bin/ollama")]
    return next((str(c) for c in candidatos if c and Path(c).is_file()), None)


def comprobar_ollama():
    paso(f"Ollama en {OLLAMA_HOST}")
    modelos = ollama_tags()
    if modelos is not None:
        print("    responde.")
        return modelos
    ejecutable = buscar_ollama()
    if not ejecutable:
        salir("Ollama no está instalado (o no está abierto). Instálalo desde https://ollama.com/download, "
              "ábrelo y vuelve a ejecutar este comando.")
    print("    está instalado pero cerrado: lo abro en segundo plano…")
    opciones = {"creationflags": subprocess.CREATE_NO_WINDOW} if WINDOWS else {"start_new_session": True}
    subprocess.Popen([ejecutable, "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **opciones)
    for _ in range(30):
        time.sleep(1)
        modelos = ollama_tags()
        if modelos is not None:
            print("    responde.")
            return modelos
    salir("Ollama no responde tras 30 segundos. Ábrelo a mano (aplicación Ollama) y vuelve a ejecutar este comando.")


# ---------- 5. Modelos ----------
def descargar_modelos(disponibles):
    faltan = [m for m in MODELOS if m not in disponibles and f"{m}:latest" not in disponibles]
    if not faltan:
        paso(f"Modelos {', '.join(MODELOS)}: ya descargados")
        return
    for modelo in faltan:
        paso(f"Descargando el modelo {modelo} (solo la primera vez; el de chat ocupa unos 2,5 GB)")
        peticion = urllib.request.Request(f"{OLLAMA_HOST}/api/pull", data=json.dumps({"model": modelo}).encode("utf-8"),
                                          headers={"Content-Type": "application/json"})
        ultimo = -1
        try:
            with urllib.request.urlopen(peticion, timeout=3600) as r:
                for linea in r:  # Ollama envía una línea JSON por cada avance
                    estado = json.loads(linea.decode("utf-8") or "{}")
                    if estado.get("error"):
                        salir(f"Ollama no ha podido descargar {modelo}: {estado['error']}")
                    total, hecho = estado.get("total"), estado.get("completed")
                    if total and hecho:
                        pct = int(hecho * 100 / total)
                        if pct >= ultimo + 10:
                            print(f"    {pct} %", flush=True)
                            ultimo = pct
        except OSError as e:
            salir(f"no se ha podido descargar {modelo} ({e}). Comprueba la conexión o ejecuta: ollama pull {modelo}")
        print("    descargado.")


# ---------- 6. Servidor ----------
def arrancar_servidor(py):
    paso("Arrancando AtiendeIA (crea el índice de documentos si hace falta y abre el navegador)")
    entorno = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    try:
        return subprocess.run([str(py), "servidor.py"], cwd=APP, env=entorno).returncode
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    comprobar_python()
    py = crear_venv()
    instalar(py)
    if "--solo-instalar" in sys.argv:  # lo usa la prueba automática de GitHub (.github/workflows/arranque.yml)
        paso(f"Instalación lista. Python del entorno: {py}")
        sys.exit(0)
    disponibles = comprobar_ollama()
    descargar_modelos(disponibles)
    sys.exit(arrancar_servidor(py))
