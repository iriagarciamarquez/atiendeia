"""Indexa los documentos de data/corpus. Ejecutar cada vez que se añadan o cambien documentos
(servidor.py y arrancar.py lo hacen solos si el índice falta o está desactualizado)."""
import sys
import urllib.error

from config import MODELO_EMBED, OLLAMA_HOST
from rag import indexar

if __name__ == "__main__":
    try:
        resumen = indexar()
    except urllib.error.HTTPError as e:  # Ollama responde, pero el modelo de embeddings no está descargado
        sys.exit(f"Ollama ha devuelto un error ({e.code}). ¿Está descargado el modelo? Ejecuta: ollama pull {MODELO_EMBED}")
    except urllib.error.URLError:
        sys.exit(f"No puedo conectar con Ollama en {OLLAMA_HOST}. Abre la aplicación Ollama (o ejecuta: ollama serve) y repite.")
    print(f"Documentos: {resumen['documentos']} · Fragmentos: {resumen['fragmentos']} · "
          f"Dimensión del vector: {resumen['dimension']} · Tokens de embedding: {resumen['tokens']}")
