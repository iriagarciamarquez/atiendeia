# Medición de tokens

Regla: ninguna cifra se estima a ojo. Cada número sale de un registro (usage de la herramienta de desarrollo o registro de Ollama) y se puede reproducir.

## A. Construcción (tokens gastados desarrollando la app) — MEDIDO
Fuente: el registro de uso de cada herramienta, leído por cada una el 28-11-2026 al terminar (capturas guardadas por el grupo). Todas las sesiones usaron **Claude Opus 5.5**. El coste en euros es el de la API (tarifa oficial de Opus 5.5 por millón de tokens: 4 $ entrada, 5 $ escritura en caché, 0,20 $ lectura de caché, 20 $ salida; platform.claude.com/docs/en/about-claude/pricing), pasado a euros a ~1,13 $/€ (comprobad el cambio oficial del BCE del día de entrega).

| Sesión | Herramienta | Fechas | Peticiones | Entrada sin caché | Escritura en caché | Lectura de caché | Salida | Coste |
|---|---|---|---|---|---|---|---|---|
| Construcción de la app | Claude en la app de claude.ai, con acceso a la carpeta | 26–28-11 | 626 | 1.532 | 2.944.141 | 263.851.878 | 618.727 | 79,87 $ ≈ **70,68 €** |
| Parte de negocio (mercado, finanzas) | Claude en claude.ai | 27-11 | 92 | — | — | — | — | **9,20 €** |
| Análisis, modelo financiero, memoria y slides | Claude Code en la web (claude.ai/code), esfuerzo medio | 27–28-11 | — | 15.024 | 449.220 | 12.970.735 | 109.898 | 8,30 $ (dato del registro) ≈ **7,34 €** |
| Arranque, Google, reglas, rediseño y medición final | Chat de claude.ai (plan Pro, 15 €/mes, 1 día) | 28-11 | — | — | — | — | — | **0,50 €** (suscripción prorrateada: ese plan no muestra tokens) |
| **Total** | | | | **16.556** | **3.393.361** | **276.822.613** | **728.625** | **87,72 € ≈ 88 €** |

Comprobación de la primera fila con la tarifa: 1.532 × 4 $ + 2.944.141 × 5 $ + 263.851.878 × 0,20 $ + 618.727 × 20 $ (por millón) = 0,01 + 14,72 + 52,77 + 12,37 = 79,87 $. La segunda fila solo da el coste total en el registro, así que sus tokens no suman en el total. La lectura del 27-11 de la primera conversación (289 peticiones, 38 €) queda sustituida por esta, que es la misma conversación leída al final.

Es lo que costaría a precio de API; en realidad lo pagamos dentro de suscripciones. Frente a una inversión de ~90.000 €, construir la app cuesta menos del 0,1 %. Entra en la inversión inicial como `coste_construccion_eur` = 88 € (`finanzas/supuestos.json`).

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
