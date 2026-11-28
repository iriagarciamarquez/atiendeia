"""Configuración de AtiendeIA. Lee app/.env si existe; si no, usa los valores por defecto."""
import os
import sys
from pathlib import Path

# En Windows, si la salida no es la consola (redirigida a un archivo), su codificación no admite «✗» o «…»:
# mejor sustituir un carácter que romper el programa.
for _flujo in (sys.stdout, sys.stderr):
    if hasattr(_flujo, "reconfigure"):
        _flujo.reconfigure(errors="replace", line_buffering=True)  # que cada línea salga al momento, también si la salida va a otro programa

APP = Path(__file__).resolve().parent
RAIZ = APP.parent
DATOS = RAIZ / "data"
CORPUS = DATOS / "corpus"      # políticas y documentación de la empresa que se indexan (RAG)
INDICE = DATOS / "indice"      # vectores generados por indexar.py (no se sube a GitHub)
DEMO = DATOS / "demo"          # datos ficticios de las plataformas en modo demo
EVAL = DATOS / "eval"          # preguntas anotadas para medir acierto@3
LOGS = RAIZ / "logs"           # trazas de cada sesión (no se suben a GitHub)
SECRETOS = RAIZ / "secretos"   # credenciales de Google (no se suben a GitHub)


def _cargar_env(ruta):
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


_cargar_env(APP / ".env")

# Solo para la prueba de arranque (pruebas/prueba_arranque.py, con un Ollama simulado): el índice, las trazas y
# las acciones pendientes van a otra carpeta para no mezclarse con los de verdad.
if os.getenv("DIR_TRABAJO"):
    INDICE = Path(os.environ["DIR_TRABAJO"]) / "indice"
    LOGS = Path(os.environ["DIR_TRABAJO"]) / "logs"
PENDIENTES = (Path(os.environ["DIR_TRABAJO"]) if os.getenv("DIR_TRABAJO") else DATOS) / "pendientes.json"

# Modelos abiertos servidos con Ollama en local (sin pagar tokens por API)
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODELO_CHAT = os.getenv("OLLAMA_MODEL", "qwen3:4b-instruct")
MODELO_EMBED = os.getenv("OLLAMA_EMBED_MODEL", "bge-m3")  # multilingüe; antes nomic-embed-text (ver medicion/experimento_rag)
SEMILLA = int(os.getenv("SEMILLA", "42"))
PUERTO = int(os.getenv("PUERTO", "8000"))
NUM_CTX = int(os.getenv("NUM_CTX", "8192"))                # ventana de contexto: Ollama usa 4096 por defecto y recorta en silencio lo que sobra
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "500"))            # tope de tokens de salida por llamada
MAX_TOKENS_JSON = int(os.getenv("MAX_TOKENS_JSON", "200"))  # tope para las salidas JSON (orquestador y verificador)

# RAG
TAM_FRAGMENTO = int(os.getenv("TAM_FRAGMENTO", "800"))   # caracteres por fragmento
SOLAPE = int(os.getenv("SOLAPE", "150"))                 # caracteres compartidos entre fragmentos seguidos
K = int(os.getenv("K", "3"))                             # fragmentos recuperados por consulta
UMBRAL = float(os.getenv("UMBRAL_ABSTENCION", "0.50"))   # red de seguridad: por debajo, ni se llama al modelo

# Plataformas: "demo" (datos locales ficticios) o "google" (Gmail, Sheets y Calendar reales)
NOMBRE_TIENDA = os.getenv("NOMBRE_TIENDA", "Hogaria")  # la tienda cliente: firma los correos en su nombre
# Hoja de Google de la tienda de prueba (pestañas Pedidos e Incidencias). El id no es secreto: sin la cuenta de la
# tienda no da acceso a nada.
SHEET_ID = os.getenv("SHEET_ID") or "1XyTDYmapJs7QV6bE-H-fWIA8oxi15lRfHNASPKqdcw4"
# demo = datos ficticios locales · google = Gmail, Sheets y Calendar reales · auto (por defecto) = google si este
# ordenador ya está autorizado (existe secretos/token.json, que nunca se sube a GitHub) y demo si no. Así el
# profesor arranca en demo sin tocar nada, y quien haya ejecutado autorizar.py queda conectado a Google.
_modo = os.getenv("MODO_PLATAFORMAS", "auto").strip().lower()
if _modo not in ("demo", "google"):
    _modo = "google" if (SECRETOS / "token.json").exists() else "demo"
MODO_PLATAFORMAS = _modo
os.environ["MODO_PLATAFORMAS"] = MODO_PLATAFORMAS  # los servidores MCP (otros procesos) ven el mismo modo

for carpeta in (CORPUS, INDICE, DEMO, EVAL, LOGS, SECRETOS):
    carpeta.mkdir(parents=True, exist_ok=True)
