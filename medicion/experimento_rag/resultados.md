# Experimento: cómo trocear y cómo buscar (28-11-2026)

Corpus: 8 documentos (5 políticas de Hogaria + 3 de la ley de consumidores, BOE). 62 preguntas anotadas: 50 con respuesta (24 antiguas + 26 nuevas sobre la ley) y 12 sin respuesta. Vectores: `nomic-embed-text` (Ollama, portátil). Reproducible con `embeber.py` y `comparar.py`.

acierto@k = en las 50 preguntas con respuesta, alguno de los k fragmentos recuperados contiene la frase esperada.

| Troceo | Búsqueda | acierto@3 | acierto@5 |
|---|---|---|---|
| V0 · 800 caracteres, sin contexto (el de antes) | solo vectores | 0,60 | 0,66 |
| V0 | solo palabras (BM25) | 0,74 | 0,84 |
| V0 | híbrida (RRF) | 0,66 | 0,70 |
| V1 · igual + título del documento y del apartado | solo vectores | 0,64 | 0,72 |
| V1 | híbrida (RRF) | 0,68 | 0,78 |
| **V2 · por apartados («Artículo 108…») + título** | solo vectores | 0,64 | 0,70 |
| V2 | solo palabras (BM25) | 0,72 | 0,82 |
| **V2** | **híbrida (RRF, c = 60) ← la que usa la app** | **0,72** | 0,80 |

Con el corpus antiguo (5 documentos, ~10 fragmentos) el acierto@3 era 1,0: con tan pocos fragmentos, traer 3 es traer casi un tercio del corpus.

## Qué elegimos y por qué
- **Troceo por apartados (V2):** cada fragmento empieza con el nombre de su apartado o artículo, así un trozo suelto de la ley sigue diciendo de qué trata.
- **Búsqueda híbrida:** los vectores entienden preguntas dichas con otras palabras; BM25 encuentra términos concretos («contra reembolso», «segunda mano», «factura») que `nomic-embed-text` confunde en español jurídico. Combinadas con RRF.
- **k = 3, no 5:** con k = 5 se acierta más (0,80), pero cada respuesta lleva unos 1.000 tokens más de contexto y un 4B se confunde más con más texto. Lo dejamos en 3 para no cambiar el coste medido; es una decisión discutible y la defendemos así.
- **Parámetros estándar, sin ajustar a nuestras preguntas:** probamos pesos y constantes de RRF que daban hasta 0,84, pero elegir el mejor sobre las mismas 62 preguntas sería sobreajustar la evaluación. Usamos c = 60 y el mismo peso para las dos listas, que es lo habitual.
- **Sesgo a declarar:** las preguntas nuevas las escribimos leyendo la ley, así que comparten palabras con ella y eso favorece a BM25. Con preguntas de clientes reales el acierto sería probablemente algo menor.

## Lo que sigue fallando (14 de 50)
Sobre todo preguntas de la ley para las que el buscador trae la política de Hogaria del mismo tema (por ejemplo, «¿puede el cliente elegir entre reparar o cambiar?» trae la garantía de Hogaria en lugar del artículo 118). El investigador responde con la política de la tienda, que es lo que queremos que prime; la medida cuenta esos casos como fallo porque la frase esperada es la de la ley.

## Segunda prueba: un modelo de vectores multilingüe (28-11-2026)
`nomic-embed-text` está entrenado sobre todo en inglés. Probamos `bge-m3` (BAAI, abierto, multilingüe, en Ollama) con el mismo troceo V2 y las mismas 62 preguntas (`embeber_bge.py`).

| Modelo de vectores | Solo vectores, acierto@3 | Híbrida (RRF), acierto@3 | Híbrida, acierto@5 |
|---|---|---|---|
| nomic-embed-text (768 dim., ~270 MB) | 0,64 | 0,72 | 0,80 |
| **bge-m3** (1024 dim., ~1,2 GB) | 0,84 | **0,86** | 0,92 |

También separa mejor las preguntas sin respuesta: la similitud máxima media baja de 0,65 a 0,45, y con el umbral de 0,50 que ya teníamos se abstienen 9 de las 12 antes de llamar al modelo, sin que ninguna pregunta con respuesta quede por debajo (la mínima es 0,56). No hemos cambiado el umbral.

**Decisión:** la app usa `bge-m3` + troceo por apartados + búsqueda híbrida, con k = 3. Coste: un modelo 4 veces más grande que descargar y algo más lento al indexar; a cambio, el buscador pasa de 0,72 a 0,86.
