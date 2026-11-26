# Pruebas con Ollama (pegar la salida real de cada paso)

## 1. Modelos instalados
`ollama pull qwen3:4b-instruct` · `ollama pull nomic-embed-text` · `ollama list`
[pegar]

## 2. Dónde corre el modelo
`ollama ps` (mientras la app responde): procesador GPU/CPU y memoria ocupada → dato para el coste del servidor.
[pegar]

## 3. Llamada a herramienta (criterio de elección del modelo)
Observado el 26-11-2026 con qwen3:4b: la respuesta trae `tool_calls`; `prompt_eval_count` 143, `eval_count` 301, duración total 26,6 s.
Pendiente: `$r.message.tool_calls | ConvertTo-Json -Depth 5` debe mostrar `get_weather` con `city = Madrid`.
[pegar]

## 4. Arranque de la app
`python probar.py` · `python indexar.py` · `python servidor.py`
[pegar la salida de indexar.py: documentos, fragmentos, dimensión, tokens]

## 5. Evaluación del RAG
`python evaluar_rag.py` → acierto@3, abstención correcta y similitudes para calibrar el umbral.
[pegar; el detalle queda en medicion/evaluacion_rag.json]
Primera medición real (26-11-2026, umbral 0,55): acierto@3 = 1,0 sobre 24 preguntas; abstención solo por umbral = 0,0 sobre 6. Similitud mínima con respuesta 0,571; máxima sin respuesta 0,650: se solapan.
Decisión: umbral 0,50 como red de seguridad; la abstención se mide en el sistema completo.

## 5 bis. Abstención con el sistema completo
`python evaluar_rag.py --completo` (usa el modelo; tarda varios minutos) → cobertura y abstención correcta.
**ANULADA, repetir:** medición del 26-11-2026 hecha con qwen3:4b, que resultó ser la variante thinking (ver más abajo), umbral 0.5): cobertura 0.917 sobre 24 preguntas con respuesta; abstención correcta 1.0 sobre 6 preguntas fuera de la documentación. Tokens del investigador y el verificador en las 30 preguntas: {'entrada': 46908, 'salida': 15668}.
Fallos: «¿Cada cuánto hay que descalcificar la cafetera?» y «¿La batidora puede picar hielo?». El buscador recuperó el fragmento correcto (acierto@3 = 1,0), pero el investigador respondió NO_ENCONTRADO: error por exceso de prudencia, no por invención.
Lectura: la abstención la hacen los agentes, no el umbral (0,0 solo con umbral frente a 1,0 con el sistema completo).
Detalle en medicion/evaluacion_rag_completa.json.

## 6. Sesiones de prueba (para el consumo por usuario)
Hacer al menos 20 peticiones variadas en la web (dudas de política, devolución, garantía, pedido que no llega, llamada, fuera de la documentación y el correo M003). Después: `python informe_tokens.py`.
[pegar; el detalle queda en medicion/tokens_ejecucion.json]

## 7. Razonamiento activado frente a desactivado (decisión de esfuerzo)
Cambiar `"think": False` por `True` en app/llm.py, repetir 10 peticiones y comparar tiempo y acierto.
[pegar tabla]

## Prueba previa con Claude Code como arnés (descartado)
Claude Code v2.1.332 con qwen3:4b: «Thought for 15m 36s» para un saludo y respuesta sin sentido.

## Hallazgo: qwen3:4b es la variante «thinking» (26-11-2026)
En la primera sesión real en la web, el investigador y el ejecutor devolvieron su razonamiento interno en inglés en lugar de la respuesta, agotando el tope de 500 tokens de salida; el ejecutor no llegó a llamar a ninguna herramienta (traza: 3834 tokens de entrada, 1226 de salida, 189 s).
Causa: en ollama.com/library/qwen3/tags, `qwen3:4b` tiene el mismo digest (359d7dd4bcda) que `qwen3:4b-thinking`, un modelo que razona siempre e ignora `think: false`.
Decisión: cambiar a `qwen3:4b-instruct` (mismo tamaño, 2,5 GB, pensado para responder directo y usar herramientas) y descartar en `llm.py` cualquier bloque `<think>` que se cuele. Todas las mediciones con el modelo anterior se repiten.


## Sesiones reales en la web con qwen3:4b-instruct (26-11-2026), caso «Devolución» (correo M001)
1.ª prueba: el ejecutor leyó con listar_correos (solo extracto), buscó el pedido, hizo una consulta vaga («política de devoluciones para electrodomésticos») que acabó en abstención y no redactó borrador. Cambio: orden de trabajo explícito en el prompt del ejecutor y preguntas concretas a consultar_politicas.
2.ª prueba (217,9 s; 15.059 tokens de entrada, de ellos 10.638 cacheados; 1.072 de salida): hizo los 6 pasos, pero agotó el límite de 6 pasos sin resumen final, y el borrador inventó una dirección de devolución («Calle Falsa 123»), dijo 15 días de reembolso en lugar de 14 e incluyó notas internas. Cambios: límite a 10 pasos, resumen final automático y verificación del borrador contra las evidencias.
3.ª prueba (248,7 s; 19.176 tokens de entrada, de ellos 14.540 cacheados (76 %); 1.244 de salida; 7 llamadas del ejecutor): leer_correo, buscar_pedido, 2 consultas a políticas, incidencia y borrador, todo correcto en plazos y costes (14 días, 5,95 €, gratis si es defectuoso). El verificador aprobó el borrador a la primera. Fallos que quedaban: procedimiento inventado («envía un correo con el número de seguimiento»), posdata interna con un número de incidencia erróneo y firma «AtiendeIA». Cambios: preguntar siempre por los pasos a seguir, firmar en nombre de la tienda (NOMBRE_TIENDA) y limpieza determinista de posdatas.
4.ª prueba (264,8 s; 23.675 tokens de entrada, de ellos 19.251 cacheados (81 %); 1.285 de salida; 8 llamadas del ejecutor, 3 del investigador, 4 del verificador): 3 consultas a políticas (si se puede devolver, quién paga, cómo se solicita), incidencia y borrador. Borrador correcto frente a la política: 14 días naturales, 5,95 € a cargo del cliente, procedimiento real (escribir con el número de pedido → la tienda envía etiqueta e instrucciones), firmado por el equipo de Hogaria, sin posdatas. Damos el flujo de devolución por bueno.

## Dónde corre el modelo (ollama ps, 26-11-2026)
qwen3:4b-instruct: 3,2 GB, 100 % CPU, contexto 4096 · nomic-embed-text: 389 MB, 100 % CPU, contexto 2048.
Lectura: el portátil no usa GPU (de ahí los ~4 min por caso). Hallazgo: el contexto por defecto de Ollama es 4096 tokens y el ejecutor lo supera en las últimas vueltas del bucle (hasta ~3.000 tokens por llamada y creciendo), con lo que Ollama recorta el principio de la conversación, donde están las instrucciones. Cambio: num_ctx = 8192 (NUM_CTX en config.py). Las sesiones anteriores a este cambio no cuentan para la medición final.

## Primeras sesiones de medición (26-11-2026, contexto 8192): fallo del orquestador
El orquestador reescribía la petición para el ejecutor y perdía datos: «¿En qué estado está el pedido HG-10561?» → «consultar un pedido» (sin número), y el ejecutor pedía un dato que ya se le había dado. En «¿Quién paga el envío…?» escribió una respuesta inventada en el campo de la consulta. Cambio: el orquestador solo clasifica y los trabajadores reciben la petición original. Esas 4 sesiones no cuentan para la medición final (logs/trazas_orquestador_v1.jsonl).

## Batería de 20 casos, 1.ª ejecución (26-11-2026): 16 de 20
Duración total ≈ 20 min. Fallos: (1) no registró la incidencia de devolución; (3) respondió dónde estaba el pedido de Marta pero no preparó el borrador; (4) leyó mal la agenda (reunión de 9:00 a 9:45 → «las 10:00 están ocupadas»); (15) «nos han cobrado dos veces, ¿qué respondo?» se trató como caso y pidió más datos en lugar de consultar la política.
Cambios: regla de proceso de incidencias, recordatorio de borrador, herramienta hueco_libre con cálculo de solapes por código y la hora de fin en el listado de la agenda, y reglas de clasificación para «¿qué respondo si…?». Detalle: medicion/prueba_casos_v1.json.

## Batería de 20 casos, 2.ª ejecución (26-11-2026): 19 de 20, y 20 de 20 tras repetir el caso 4
Caso 4: agendó bien la llamada, pero sin comprobar el hueco (consultó la agenda del 26 al 29 y no vio el día 30). Cambio: el sistema ejecuta hueco_libre siempre antes de proponer un evento. Repetido el caso 4: OK.
Resultado final: 20 de 20 (medicion/prueba_casos.json, reconstruido desde la última traza de cada petición). Consumo: medicion/tokens.md, parte B.

## Evaluación completa con qwen3:4b-instruct (26-11-2026)
### v1: prompt inicial del investigador
Cobertura 0,833 (20 de 24) · abstención correcta 1,0 (6 de 6) · tokens investigador + verificador: 36.178 de entrada y 3.104 de salida (con la variante thinking eran 15.668 de salida).
Fallos:
- Tres respuestas negativas tratadas como «no encontrado»: «¿Enviáis a Canarias?», «¿Se puede pagar contra reembolso?», «¿La garantía cubre el cambio de filtros desgastados?».
- «¿Tenéis tienda física?»: el investigador respondió «Sí» (falso) y el verificador lo bloqueó. Ejemplo real del verificador evitando una respuesta falsa.
Detalle: medicion/evaluacion_rag_completa_v1_prompt_inicial.json

### v2: prompt del investigador con instrucción sobre respuestas negativas
Cambio: se añade al investigador «si un fragmento dice que algo NO se hace… eso también es una respuesta».
Resultado: cobertura 1.0 (24 de 24) · abstención correcta 1.0 (6 de 6) · tokens investigador + verificador: 39921 de entrada y 3338 de salida.
Mejora: cobertura de 0,833 a 1.0 sin perder abstención, con un cambio de una frase en el prompt, medido sobre las mismas 30 preguntas.
Limitación: 30 preguntas redactadas por nosotras sobre 5 documentos cortos; con un corpus real y preguntas de clientes reales la cifra será menor.
Detalle: medicion/evaluacion_rag_completa.json


### v3: versión final del investigador (orden de trabajo, resumen de temas y contexto 8192), 26-11-2026
Cobertura 0.958 (23 de 24) · abstención correcta 1.0 (6 de 6) · tokens investigador + verificador: 40854 de entrada y 3533 de salida.
Único fallo: «¿Cada cuánto hay que cambiar los filtros del robot aspirador?». El investigador respondió bien (cada 3 meses), pero el verificador lo rechazó por literalidad: el fragmento dice «los filtros HEPA» dentro del apartado «Robot aspirador R3», y el verificador exigió que dijera «los filtros del robot aspirador». Comprobado en data/indice/fragmentos.json: el apartado completo del robot está en el mismo fragmento. Es un fallo por exceso de prudencia del verificador, no una invención.
Mejora posible (roadmap): indicar al verificador que acepte paráfrasis y la información del encabezado del apartado; medirlo con evaluar_rag.py --completo.
Esta es la cifra final para la memoria: medicion/evaluacion_rag_completa.json.
