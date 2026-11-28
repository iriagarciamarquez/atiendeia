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

**Alejandra (28-11-2026).** Chat de claude.ai (Claude Opus 5.5) con el plan Pro, 15 €/mes, usado 1 día para el proyecto: arranque multiplataforma, conexión real con Google, reglas nuevas del ejecutor, rediseño de la interfaz y medición final. Ese plan no muestra los tokens, así que contamos **lo pagado, prorrateado: 15 € / 30 días × 1 día = 0,50 €** (factura de la suscripción; no es una estimación a ojo, pero tampoco un recuento de tokens).

Pendiente: sumar los tokens de las sesiones de las demás compañeras (por ejemplo, la que preparó la memoria y las diapositivas), leídos con `/cost` en Claude Code o con la página de uso.

**Cómo leerlo en otras herramientas (no estimarlo):**
- **Claude Code** (terminal): el comando `/cost` muestra los tokens y el coste de la sesión; `/usage` el uso del plan. Hacer una captura de cada sesión y guardarla en `medicion/usage/`.
- **Claude Code en la web (claude.ai/code)** o **claude.ai / app de escritorio** con suscripción: la página de uso muestra el consumo del plan, no siempre los tokens. En ese caso el coste en euros es **lo que se ha pagado de suscripción** durante el proyecto (factura), prorrateado si se usa para más cosas, y los tokens se cuentan exportando las conversaciones (Ajustes → Privacidad → Exportar datos) y contando con la API de recuento de tokens o con el tokenizador. Indicad en la tabla qué método habéis usado.
- **API de Anthropic** (si se usó): la consola (console.anthropic.com → Usage) da entrada, salida y caché por día.

## B. Ejecución del producto (Ollama) — MEDIDO
Fuente: `medicion/trazas_medicion.jsonl` (las trazas de las 20 peticiones de `app/probar_casos.py` con el código final, 28-11-2026 por la tarde, qwen3:4b-instruct + bge-m3, num_ctx 8192, MacBook Air con GPU Apple integrada, modo demo; copiadas de `logs/trazas.jsonl`, que no se sube a GitHub). Resultado de las comprobaciones: 19 de 20 (`medicion/prueba_casos.json`). Para reproducirlo: `cd app`, `MODO_PLATAFORMAS=demo python probar_casos.py` y `python informe_tokens.py ../medicion/trazas_medicion.jsonl`. Resumen → `medicion/tokens_ejecucion.json`. Mediciones anteriores: la del 28-11 por la mañana en un portátil sin GPU (`*_v2_portatil_sin_gpu.*`) y la del 26-11 con el corpus pequeño (`*_v1_corpus_pequeno.*`).

| Tipo de tarea | Sesiones | Entrada | Salida | Cacheados | Fracción cacheada | Segundos (Mac) |
|---|---|---|---|---|---|---|
| Gestión de un correo de cliente (casos 1–5) | 5 | 18.289 | 932 | 16.013 | 0.88 | 42 |
| Consultas a plataformas (6–10) | 5 | 4.543 | 156 | 4.390 | 0.97 | 8 |
| Dudas de política (11–17) | 7 | 1.460 | 219 | 630 | 0.43 | 13 |
| Fuera de la documentación (18–20) | 3 | 259 | 15 | 244 | 0.94 | 1 |
| Las 20 (media) | 20 | 6.258 | 351 | 5.358 | 0.86 | 17 |

Notas para la memoria:
- La tarea que vende el producto (gestionar un correo de cliente de principio a fin) es la cara: unos 18.300 tokens de entrada y 930 de salida por caso, con el 88 % de la entrada ya en la caché de Ollama, porque el ejecutor repite la conversación en cada vuelta del bucle.
- Frente a la medición de la mañana baja algo la media (6.771 → 6.258) y sube el caso de Laura (26.641 → 32.557): las reglas nuevas (plazo de devolución y no afirmar el estado del producto) le hacen rehacer el borrador dos veces, pero el borrador sale bien.
- La media de las 20 depende de la mezcla de tareas elegida por nosotras: para el coste por tienda hay que usar el número de casos de cada tipo al mes, y esa mezcla es una ESTIMACIÓN.
- Los segundos son de un Mac con GPU integrada: la misma batería tardó ×3,4 más en el portátil sin GPU. El modelo financiero usa ×2,4 como aceleración del servidor frente al Mac (= ×8 frente al portátil sin GPU ÷ 3,4).

Lo calcula `finanzas/modelo_financiero.py` (resultado en `finanzas/resultados.json`): tokens MEDIDOS por tipo de sesión × mezcla ESTIMADA (300 correos, 100 consultas a plataformas, 100 dudas de política, 20 fuera de la documentación) = **520 sesiones, 6.092.180 tokens de entrada, 317.400 de salida, 87 % en caché**. Como el modelo es abierto no hay precio por token: el coste es el servidor (1,70 h de GPU por tienda y mes → 3,02 € por tienda con el servidor lleno).
