# Medición de tokens

Regla: ninguna cifra se estima a ojo. Cada número sale de un registro (usage de la herramienta de desarrollo o registro de Ollama) y se puede reproducir.

## A. Construcción (tokens gastados desarrollando la app) — MEDIDO
Fuente: registro de uso de la conversación de Claude (claude.ai, app de escritorio) en la que se construyó la app, leído el 27-11-2026 con la herramienta de uso de la propia sesión. Incluye el 26 y el 27 de noviembre hasta esa lectura.

| Concepto | Tokens |
|---|---|
| Peticiones al modelo | 289 |
| Entrada sin caché | 732 |
| Escritura en caché | 1.941.789 |
| Lectura de caché | 127.107.230 |
| Salida | 389.599 |

Modelos: Claude Haiku 5.5 al principio y Claude Opus 5.5 después. El registro da el total de la conversación, no el reparto por modelo.

**Paso a euros** (tarifa oficial por millón de tokens, platform.claude.com/docs/en/about-claude/pricing, consultada el 27-11-2026). Como no sabemos el reparto entre modelos, damos una horquilla [ESTIMACIÓN del reparto, tokens MEDIDOS]:

| Supuesto | Entrada | Escritura caché | Lectura caché | Salida | Total |
|---|---|---|---|---|---|
| Todo con Opus 5.5 (4 $ / 5 $ / 0,20 $ / 20 $) — techo | 0,00 $ | 9,71 $ | 25,42 $ | 7,79 $ | **42,93 $** |
| Todo con Haiku 5.5, tramo > 100.000 tokens (0,50 $ / 0,625 $ / 0,05 $ / 2,50 $) — suelo | 0,00 $ | 1,21 $ | 6,36 $ | 0,97 $ | **8,54 $** |

Usamos el techo (prudente): **≈ 43 $ ≈ 38 € a ~1,13 $/€** (comprobad el cambio oficial del BCE del día de entrega). Es lo que costaría a precio de API; en realidad lo pagamos dentro de una suscripción. Frente a una inversión de ~90.000 €, el coste de construir la app es despreciable (< 0,05 %).

Pendiente: sumar los tokens de las sesiones de las demás compañeras (por ejemplo, la que preparó la memoria y las diapositivas), leídos con `/cost` en Claude Code o con la página de uso.

**Cómo leerlo en otras herramientas (no estimarlo):**
- **Claude Code** (terminal): el comando `/cost` muestra los tokens y el coste de la sesión; `/usage` el uso del plan. Hacer una captura de cada sesión y guardarla en `medicion/usage/`.
- **Claude Code en la web (claude.ai/code)** o **claude.ai / app de escritorio** con suscripción: la página de uso muestra el consumo del plan, no siempre los tokens. En ese caso el coste en euros es **lo que se ha pagado de suscripción** durante el proyecto (factura), prorrateado si se usa para más cosas, y los tokens se cuentan exportando las conversaciones (Ajustes → Privacidad → Exportar datos) y contando con la API de recuento de tokens o con el tokenizador. Indicad en la tabla qué método habéis usado.
- **API de Anthropic** (si se usó): la consola (console.anthropic.com → Usage) da entrada, salida y caché por día.

## B. Ejecución del producto (Ollama) — MEDIDO
Fuente: `medicion/trazas_medicion.jsonl` (las trazas de la última ejecución de cada una de las 20 peticiones de `app/probar_casos.py`, 28-11-2026, qwen3:4b-instruct + bge-m3, num_ctx 8192, portátil sin GPU; copiadas de `logs/trazas.jsonl`, que no se sube a GitHub). Resultado de las comprobaciones: 19 de 20 (`medicion/prueba_casos.json`). Para reproducirlo: `cd app` y `python informe_tokens.py ../medicion/trazas_medicion.jsonl`. Resumen → `medicion/tokens_ejecucion.json`. La medición anterior (corpus pequeño, nomic-embed-text, 26-11) está en `trazas_medicion_v1_corpus_pequeno.jsonl` y `tokens_ejecucion_v1_corpus_pequeno.json`.

| Tipo de tarea | Sesiones | Entrada | Salida | Cacheados | Fracción cacheada | Segundos (CPU portátil) |
|---|---|---|---|---|---|---|
| Gestión de un correo de cliente (casos 1–5) | 5 | 19.866 | 884 | 18.415 | 0.93 | 146 |
| Consultas a plataformas (6–10) | 5 | 5.039 | 134 | 4.886 | 0.97 | 24 |
| Dudas de política (11–17) | 7 | 1.446 | 234 | 945 | 0.65 | 35 |
| Fuera de la documentación (18–20) | 3 | 259 | 13 | 244 | 0.94 | 6 |
| Las 20 (media) | 20 | 6.771 | 338 | 6.193 | 0.91 | 55 |

Notas para la memoria:
- La tarea que vende el producto (gestionar un correo de cliente de principio a fin) es la cara: unos 19.900 tokens de entrada y 900 de salida por caso, pero el 93 % de la entrada ya está en la caché de Ollama, porque el ejecutor repite la conversación en cada vuelta del bucle.
- Frente a la medición del 26-11 sube algo el correo (más fragmentos de la ley en el contexto y las reglas de proceso nuevas) y bajan mucho las preguntas fuera de la documentación: con bge-m3 el umbral las descarta sin llamar al modelo de chat.
- La media de las 20 depende de la mezcla de tareas elegida por nosotras: para el coste por tienda hay que usar el número de casos de cada tipo al mes, y esa mezcla es una ESTIMACIÓN.
- Los segundos son de un portátil sin GPU: sirven para saber que hace falta GPU en producción, no para el coste.

## C (calculado). Consumo por tienda y mes
Lo calcula `finanzas/modelo_financiero.py` (resultado en `finanzas/resultados.json`): tokens MEDIDOS por tipo de sesión × mezcla ESTIMADA (300 correos, 100 consultas a plataformas, 100 dudas de política, 20 fuera de la documentación) = **520 sesiones, 6.613.480 tokens de entrada, 302.260 de salida, 92 % en caché**. Como el modelo es abierto no hay precio por token: el coste es el servidor (1,73 h de GPU por tienda y mes → 3,06 € por tienda con el servidor lleno).

## B (plantilla anterior)
Fuente: campos `prompt_eval_count` (entrada) y `eval_count` (salida) de cada respuesta de Ollama.

| Fecha | Caso de prueba | Entrada | Salida | Duración total | Herramientas llamadas | Resultado |
|---|---|---|---|---|---|---|
| | | | | | | ok / fallo |

Media por sesión: entrada [ ] · salida [ ] · sesiones de prueba [ ]
