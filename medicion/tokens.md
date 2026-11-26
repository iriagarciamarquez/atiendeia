# Medición de tokens

Regla: ninguna cifra se estima a ojo. Cada número sale de un registro (usage de la herramienta de desarrollo o registro de Ollama) y se puede reproducir.

## A. Construcción (tokens gastados desarrollando la app)
Fuente: usage de la herramienta de desarrollo, sesión por sesión.

| Fecha | Sesión / tarea | Entrada | Salida | Cacheados | Coste (€) | Notas |
|---|---|---|---|---|---|---|
| | | | | | | |
| **Total** | | | | | | |

Coste total de construcción (para la inversión inicial del §6): [€]

## B. Ejecución del producto (Ollama) — MEDIDO
Fuente: `medicion/trazas_medicion.jsonl` (copia de `logs/trazas.jsonl`, que no se sube a GitHub) (última ejecución de cada una de las 20 peticiones de `app/probar_casos.py`, 26-11-2026, qwen3:4b-instruct, num_ctx 8192, portátil sin GPU). Resultado de las comprobaciones: 20 de 20 (`medicion/prueba_casos.json`). Para reproducirlo: `cd app` y `python informe_tokens.py ../medicion/trazas_medicion.jsonl`. Resumen calculado por `app/informe_tokens.py` → `medicion/tokens_ejecucion.json`.

| Tipo de tarea | Sesiones | Entrada | Salida | Cacheados | Fracción cacheada | Segundos (CPU portátil) |
|---|---|---|---|---|---|---|
| Gestión de un correo de cliente (casos 1–5) | 5 | 16.850 | 700 | 14.407 | 0.86 | 191 |
| Consultas a plataformas (6–10) | 5 | 5.043 | 139 | 4.888 | 0.97 | 34 |
| Dudas de política (11–17) | 7 | 1.839 | 227 | 798 | 0.43 | 56 |
| Fuera de la documentación (18–20) | 3 | 989 | 19 | 336 | 0.34 | 15 |
| Las 20 (media) | 20 | 6.265 | 292 | 5.153 | 0.82 | 78 |

Notas para la memoria:
- La tarea que vende el producto (gestionar un correo de cliente de principio a fin) es la cara: unos 16.850 tokens de entrada y 700 de salida por caso, pero el 86 % de la entrada ya está en la caché de Ollama, porque el ejecutor repite la conversación en cada vuelta del bucle.
- La media de las 20 depende de la mezcla de tareas elegida por nosotras: para el coste por tienda hay que usar el número de casos de cada tipo al mes, y esa mezcla es una ESTIMACIÓN.
- Los segundos son de un portátil sin GPU: sirven para saber que hace falta GPU en producción, no para el coste.

## B (plantilla anterior)
Fuente: campos `prompt_eval_count` (entrada) y `eval_count` (salida) de cada respuesta de Ollama.

| Fecha | Caso de prueba | Entrada | Salida | Duración total | Herramientas llamadas | Resultado |
|---|---|---|---|---|---|---|
| | | | | | | ok / fallo |

Media por sesión: entrada [ ] · salida [ ] · sesiones de prueba [ ]

## C. Consumo por usuario y mes
- Tokens de entrada por sesión: [medido, de B]
- Tokens de salida por sesión: [medido, de B]
- Fracción cacheada: [medida]
- Sesiones por usuario y mes: [ESTIMACIÓN, con supuesto]
- Precio por millón de tokens (entrada / salida / cacheado): [de la tarifa del proveedor, con fecha y enlace]

Coste por usuario y mes = (entrada × precio_entrada + salida × precio_salida + cacheada × precio_cacheado) × sesiones / 1.000.000
