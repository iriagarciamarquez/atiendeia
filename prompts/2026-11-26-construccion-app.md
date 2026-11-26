# Construcción de la app (26-11-2026)
- Herramienta: Claude (claude.ai, app de escritorio conectada a la carpeta del proyecto)
- Objetivo: construir la app completa del enunciado con Ollama
- Prompt (resumen fiel): «Quiero que hagas este proyecto [enunciado adjunto], queremos sacar un 10. Ten en cuenta que nuestro profesor quiere que utilicemos Ollama, subirlo a GitHub, solo llegar a localhost, poner las versiones de las librerías y el README, .gitignore, funcional y de negocio, saber explicar el RAG (vectorizar la consulta, por qué se trocean los fragmentos, dónde se almacenan), no pagar tokens, usar modelo abierto, no detectar datos de imágenes, tres plataformas por MCP (Google, Microsoft…), lenguaje natural y no expresiones regulares.»
- Resultado: TutorIA (4 agentes, RAG con cita y abstención, MCP a Drive, Gmail y Calendar con modo demo y Google, tarea en bucle). Probada con un Ollama simulado; pendiente de probar con el modelo real.
- Qué cambió al probar: la librería mcp 2.x rompía los servidores → fijada la 1.30.0.

# Cambio de caso de negocio (26-11-2026)
- Prompt: «Cambia el caso de negocio, quiero que sea algo más funcional y más real para una empresa, no lo enfoques a un profesor. Quiero que sea profesional.»
- Resultado: AtiendeIA, agente de atención postventa para tiendas online. Drive sustituido por Google Sheets (pedidos e incidencias); corpus sustituido por las políticas de una tienda ficticia (Hogaria); 30 preguntas anotadas nuevas. Vuelta a probar de punta a punta con Ollama simulado.
