# Lista de entrega

## Hecho (revisar y entender)
- [x] App en localhost con 4 agentes, RAG con cita y abstención, 3 plataformas MCP con lectura y escritura, barandillas, trazas
- [x] README, requirements.txt con versiones, .gitignore, semilla fijada
- [x] Batería 19/20, acierto@3 = 0,86 (62 preguntas, corpus con la ley del BOE), cobertura 0,88, abstención 12/12, tokens por sesión (medicion/)
- [x] Experimento del buscador: troceo, búsqueda híbrida y bge-m3 (medicion/experimento_rag/)
- [x] Tarea en bucle (vigilar.py) con condiciones de parada
- [x] Análisis de datos dentro del producto (app/analisis.py + tarjeta en la web)
- [x] Prueba de fallo de plataforma (medicion/probar_fallo_plataforma.py)
- [x] Mercado con TAM/SAM/SOM, Porter, BCG, cadena de valor, DAFO, AI Act (mercado/)
- [x] Modelo financiero reproducible (finanzas/modelo_financiero.py)
- [x] memoria.pdf (10 páginas) y slides.pdf (15 diapositivas), con la de costes y la de cumplimiento
- [x] Respuestas de la defensa (defensa/preguntas.md, 32 preguntas)

## Pendiente: vosotras
- [x] **Tokens de construcción** medidos (medicion/tokens.md, parte A) → 38 € en finanzas/supuestos.json, modelo regenerado, memoria (Anexo A), slides y defensa actualizadas, PDF regenerados
- [x] **DIRCE comprobado** en la nota oficial del INE (27-11-2026): todas las cifras coinciden
- [ ] Modelo en trazabilidad.md para Claude Code
- [ ] Modo Google real con vídeo corto (docs/modo-real-google.md)
- [x] Arranque en un solo paso (`arrancar.py`, `.bat`, `.command`) y prueba con Ollama simulado (`pruebas/`): pasa en Linux con Python 3.13
- [ ] Subir a GitHub y comprobar en la pestaña «Actions» que la prueba pasa en Windows, macOS y Linux (15 combinaciones)
- [ ] Arrancar con `arrancar.py` en un Windows y en un Mac de verdad, con el Ollama real, desde el zip descargado de GitHub, y probar el botón «Analizar»
- [ ] Repartir quién presenta cada slide (pitch/guion-slides.md) y ensayar cronometrado
- [ ] Ensayar la defensa sin ordenador, rotando quién responde
