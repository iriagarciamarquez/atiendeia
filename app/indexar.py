"""Indexa los documentos de data/corpus. Ejecutar cada vez que se añadan o cambien documentos."""
from rag import indexar

if __name__ == "__main__":
    resumen = indexar()
    print(f"Documentos: {resumen['documentos']} · Fragmentos: {resumen['fragmentos']} · "
          f"Dimensión del vector: {resumen['dimension']} · Tokens de embedding: {resumen['tokens']}")
