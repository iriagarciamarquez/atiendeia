# Declaración de trazabilidad de la IA (va al principio de la memoria)

| Herramienta | Modelo | Para qué | Parte |
|---|---|---|---|
| Claude (claude.ai, app de escritorio) | Claude Opus 5.5 y Claude Haiku 5.5 | Generar el código de la app, las políticas de la tienda ficticia, la guía técnica y las plantillas de memoria, pitch y defensa | app/, docs/, plantillas |
| Ollama | qwen3:4b-instruct, bge-m3 (antes nomic-embed-text) | Modelos que lleva el producto | app/ (en ejecución) |
| Claude Code (claude.ai/code) | [indicar modelo] | Análisis de incidencias dentro del producto (`app/analisis.py`, generador del histórico), prueba de fallo de plataformas, modelo financiero como script, TAM/SAM/SOM, memoria, slides y respuestas de la defensa | app/analisis.py, data/demo/generar_historico.py, finanzas/, mercado/, memoria/, pitch/, defensa/ |
| Claude (claude.ai, 28-11-2026) | Claude Opus 5.5 | Arranque multiplataforma: `arrancar.py`, `.bat` y `.command`, Ollama simulado y prueba de arranque, GitHub Actions, comprobaciones al arrancar del servidor, compatibilidad con `mcp` 2.x | arrancar.*, pruebas/, .github/, app/servidor.py, app/plataformas.py, app/rag.py |
| Búsqueda web con IA | — | Fuentes de mercado, competencia, AI Act y DIRCE (cada dato con su enlace) | mercado/ |

El grupo ha revisado, ejecutado y entendido todo el código. Los prompts relevantes están en prompts/.
