# Historia del proyecto AtiendeIA: qué hicimos, en qué orden y por qué

Documento para estudiar la defensa. Cuenta el proyecto en orden cronológico: cada decisión con su motivo, la alternativa descartada y la prueba que la justificó. El detalle técnico está en `docs/guia-tecnica.md`, la tabla de decisiones en `DECISIONES.md` y los números en `medicion/`.

Grupo: Alejandra Aldrey, Clara Galván, Iria Garcia y Elena Garcia. Fechas: del 26 al 28 de noviembre de 2026.

---

## 0. Punto de partida: qué pedía el enunciado y qué dijo el profesor

**Enunciado** (`docs/referencia/enunciado_practica_final.pdf`):
- Una web app con agentes que arranque en el portátil del profesor, con README.
- Tres plataformas conectadas por MCP, con lectura, escritura y barandilla contra inyección de prompt.
- Diseño multi-agente justificado, ficha de modelo, esfuerzo y arnés.
- Tokens medidos (no estimados).
- Plan de negocio (`memoria.pdf`, de 8 a 12 páginas) y pitch de 15 minutos (`slides.pdf`).
- Defensa oral sin ordenador: **40 % de la nota**.
- Bonus: RAG medido con acierto@3 (+0,4), tarea en bucle (+0,15), entre otros.
- **Se suspende si:** la app no arranca, una cifra no se puede reproducir o se declara como medido algo estimado.

**Indicaciones del profesor (notas de clase):**
- Usar Ollama con un modelo abierto: no pagar tokens por API.
- Subirlo a GitHub; basta con llegar a localhost.
- Fijar en el README las versiones de las librerías que usemos.
- El `.gitignore` sirve para no subir lo que no toca.
- Parte funcional y parte de negocio.
- Saber explicar el RAG: cómo se vectoriza la consulta, por qué se trocean los fragmentos y dónde se guardan.
- No poner nada que no sepamos explicar: es error grave.
- No hace falta detectar datos de imágenes.
- Tres plataformas por MCP (Google, Microsoft…).
- El agente tiene que entender lenguaje natural, no expresiones regulares.

---

## 1. Preparar Ollama y elegir modelo

| Qué pasó | Qué aprendimos o decidimos |
|---|---|
| Descargamos `qwen3:4b` y lo probamos dentro de **Claude Code**. Tardó 15 min 36 s en contestar a un saludo y respondió algo sin sentido. | **Descartamos Claude Code como arnés del producto.** Su prompt de sistema es enorme para un modelo de 4B. |
| Probamos la API de Ollama directamente desde PowerShell con una herramienta de prueba (`get_weather`). | El modelo devolvía `tool_calls`: sabe pedir herramientas. Datos: 143 tokens de entrada, 301 de salida, 26,6 s. |
| Aprendimos a distinguir la terminal (PowerShell), Ollama (servicio en segundo plano en `localhost:11434`) y Claude Code (otro programa que se ejecuta dentro de la terminal). | Los comandos se pegan en PowerShell, no en Claude Code. |

---

## 2. Del primer prototipo al caso de negocio final

1. **Prototipo de seguimiento de clientes** (datos ficticios). Era genérico y solo servía para tener algo funcionando. Descartado.
2. **TutorIA**: asistente para un profesor, con RAG sobre el enunciado y Drive, Gmail y Calendar. Encajaba con el ejemplo del profesor, pero la usuaria pidió **un caso de empresa, más real y profesional**.
3. **AtiendeIA** (caso final): **agente de atención postventa para tiendas online pequeñas y medianas**.
   - **Problema:** el equipo de atención pasa el día con correos repetitivos (dónde está mi pedido, quiero devolverlo, se ha roto). Cada uno obliga a abrir el pedido, buscar la política, registrar la incidencia y redactar la respuesta.
   - **Qué hace:** lee el correo (Gmail), consulta el pedido real (Google Sheets), aplica la política citándola (RAG), registra la incidencia (Sheets), agenda llamadas (Calendar) y deja el borrador preparado.
   - **No es un chatbot para clientes:** es un asistente interno del equipo. **Nada se envía ni se registra sin que una persona lo confirme.**
   - **Por qué este caso:** el ahorro de tiempo se puede cobrar, hay mercado real (e-commerce en crecimiento) y competidores con precios públicos con los que compararse.
   - **Empresa de demostración:** Hogaria, tienda ficticia de pequeños electrodomésticos. Cinco políticas en `data/corpus/`, basadas en la ley de consumidores española (14 días de desistimiento y 3 años de garantía). Pedidos, correos y agenda ficticios en `data/demo/`.
   - **Drive se cambió por Google Sheets**, porque la hoja de pedidos e incidencias es donde de verdad las llevan muchas pymes.

---

## 3. Instalación en el portátil (Windows)

| Problema | Solución y por qué |
|---|---|
| Python 3.13 solo tenía versiones de prueba con instalador | **Python 3.14.10**. Antes comprobamos que todas las librerías tienen versión para 3.14 en Windows: numpy 2.5.5, pypdf 7.2.0, mcp 1.30.0, librerías de Google y tzdata. |
| `python` no se reconocía en PowerShell | Usamos el lanzador `py` para crear el entorno virtual. |
| Windows bloqueaba la activación del entorno | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (solo para el usuario). |
| La librería `mcp` 2.x renombró FastMCP y rompía los servidores | **Fijada a `mcp==1.30.0`** (detectado al probar). |

Arranque documentado en el README: `ollama pull`, entorno virtual, `pip install -r requirements.txt`, `probar.py`, `indexar.py`, `servidor.py` y `http://localhost:8000`.

---

## 4. La arquitectura final (resumen; detalle en `docs/guia-tecnica.md`)

- **Cuatro agentes** con un solo modelo (`qwen3:4b-instruct`). Cada uno tiene sus propias instrucciones y su propio contexto:
  - **Orquestador:** **clasifica** la petición (política, caso, ambos o saludo) y **pasa el texto original** a los demás.
  - **Investigador:** RAG con cita.
  - **Verificador:** comprueba que la respuesta y el borrador están apoyados en las evidencias.
  - **Ejecutor:** el único que usa las plataformas.
- **Patrón:** orquestador con trabajadores + verificador. **Descartado:** un agente autónomo único (contexto largo para un 4B, nadie revisa su trabajo, un correo malicioso compartiría contexto con la búsqueda).
- **¿Por qué 4 y no más?** Cada agente nuevo añade al menos una llamada al modelo (20–40 s y unos 1.500–2.000 tokens). Un agente solo se justifica si necesita otro contexto, otros permisos o un control independiente. Descartados: un agente por plataforma (solo añade traspasos) y un agente redactor separado (el verificador ya cubre el riesgo).
- **MCP (3 plataformas, 9 herramientas):**
  - Gmail: listar, leer y crear borrador. **No existe "enviar".**
  - Sheets: buscar pedido, listar y registrar incidencias.
  - Calendar: listar eventos, `hueco_libre` y crear evento.
  - Modo **demo** (archivos locales, para el portátil del profesor) y modo **Google** (APIs reales con OAuth; guía en `docs/modo-real-google.md`).
- **RAG:**
  - Corpus: 5 políticas de Hogaria + 3 documentos con el texto oficial de la ley de consumidores (BOE), desde el 28-11.
  - Troceo por apartados (`## …`) y fragmentos de 800 caracteres con 150 de solape, cortando en salto de línea o punto; cada fragmento lleva el nombre de su apartado.
  - Vectores con `nomic-embed-text` (768 dimensiones) al principio y `bge-m3` (1.024) desde el 28-11 (§6 bis), guardados en `data/indice/vectores.npy` y `fragmentos.json`. Sin base de datos vectorial: con 156 fragmentos basta una matriz de NumPy.
  - Búsqueda híbrida: coseno (vectores) + BM25 (palabras), combinados con RRF (c = 60); k = 3.
  - Abstención en tres filtros: umbral, NO_ENCONTRADO y verificador.
- **Barandillas:**
  - Escrituras pendientes de confirmación humana.
  - Datos de las plataformas marcados como `<datos_no_confiables>`.
  - Detección de patrones de inyección.
  - Limpieza determinista del borrador.
  - Reglas de proceso por código: incidencia obligatoria antes del borrador, borrador obligatorio, hueco libre antes de agendar, proponer el evento con la herramienta, importe omitido y producto del correo distinto del pedido.
- **Arnés:** bucle propio en Python sobre la API de Ollama, con el cliente MCP oficial. Descartados Claude Code (prompt demasiado grande) y LangChain (capas que no sabríamos explicar).
- **Esfuerzo y parámetros:** sin razonamiento (variante *instruct* y `think: false`), temperatura 0, semilla 42. Topes: 500 tokens de salida (200 en JSON), contexto de 8.192 tokens y 10 pasos del ejecutor.
- **Tarea en bucle** (`vigilar.py`): revisa la bandeja cada 10 min. Se para con 12 vueltas, 200.000 tokens o 3 errores seguidos, y nunca escribe nada sin confirmación.

---

## 5. Los problemas reales que encontramos y cómo los resolvimos

Esta es la parte más valiosa para la defensa: **cada decisión salió de un dato o de una traza, no de una opinión**.

| # | Qué vimos (prueba) | Causa | Decisión |
|---|---|---|---|
| 1 | El umbral de similitud no separaba preguntas buenas de absurdas: la buena más baja daba 0,571 y la absurda más alta, 0,650 | En español, cualquier texto sobre compras se parece algo a las políticas | Umbral a 0,50 solo como red de seguridad. La abstención la hacen el investigador y el verificador, y se mide con `evaluar_rag.py --completo` |
| 2 | Una pregunta tardaba más de 10 min | El modelo generaba sin fin (sobre todo con salida JSON) | Tope de 500 tokens de salida (200 en JSON) |
| 3 | En la web, el modelo escribía su razonamiento en inglés y no usaba herramientas | **`qwen3:4b` es la variante "thinking"**: mismo identificador (digest 359d7dd4bcda) que `qwen3:4b-thinking`; razona siempre e ignora `think: false` | Cambio a **`qwen3:4b-instruct`** y descarte de cualquier bloque `<think>`. Mediciones anteriores anuladas |
| 4 | Respuestas negativas («No enviamos a Canarias») tratadas como "no encontrado" (evaluación v1: 83,3 %) | El modelo confundía "dice que no" con "no lo sé" | Una frase en el prompt del investigador → **100 %** (v2). Mejora medida, antes y después |
| 5 | Caso Devolución, prueba 1: consulta vaga, abstención y ningún borrador | Instrucciones del ejecutor poco concretas | Orden de trabajo en 5 pasos y preguntas concretas a las políticas |
| 6 | Prueba 2: el borrador **inventó "Calle Falsa 123"**, dijo 15 días en vez de 14 y coló notas internas | Alucinación de un modelo pequeño | **El verificador revisa también el borrador** (máximo 2 correcciones) y el límite pasa a 10 pasos |
| 7 | Prueba 3: procedimiento inventado, posdata interna y firma "AtiendeIA" | Faltaba preguntar cómo se solicita la devolución | Preguntar siempre por los pasos a seguir, firmar en nombre de la tienda (`NOMBRE_TIENDA`) y limpieza determinista de posdatas. **Prueba 4: borrador correcto** |
| 8 | `ollama ps`: 100 % CPU y contexto de 4.096 tokens | El contexto por defecto de Ollama es pequeño; el ejecutor lo superaba y Ollama recortaba en silencio las instrucciones | `num_ctx = 8192`. Además, la CPU justifica que en producción haga falta GPU |
| 9 | «¿En qué estado está el pedido HG-10561?» → el ejecutor pedía el número | **El orquestador reescribía la petición y perdía datos** (y en otra ocasión inventó una respuesta) | El orquestador **solo clasifica**; los trabajadores reciben la petición original |
| 10 | Batería 1: **16 de 20**. No registró la devolución, no hizo el borrador de Marta, leyó mal la agenda y trató el cobro doble como caso | Decisiones que no se pueden dejar a criterio de un 4B | Reglas de proceso por código: incidencia obligatoria antes del borrador, recordatorio de borrador, herramienta `hueco_libre` y reglas para "¿qué respondo si…?" |
| 11 | Batería 2: **19 de 20**. Agendó bien, pero sin comprobar el hueco (consultó del 26 al 29 y no vio el día 30) | Acertó por casualidad | El sistema ejecuta `hueco_libre` **siempre** antes de proponer un evento. Repetido el caso 4: **20 de 20** |

**Idea general para la defensa:** el modelo entiende y redacta, y **las normas fijas del negocio las garantiza el código**. Las barandillas que no dependen del modelo son las más fiables.

---

## 5 bis. Parámetros elegidos con criterio pero sin medir (decirlo así en la defensa)

Las decisiones de arriba salieron de pruebas. Estos valores, en cambio, se eligieron con criterio y se dejaron configurables (`app/config.py` y `app/.env`). La respuesta honesta es: «los elegimos con criterio; los que influían en la calidad, los medimos».

| Parámetro | Valor | Por qué este valor |
|---|---|---|
| Tamaño del modelo | 4B | Cabe en un portátil sin GPU (3,2 GB en memoria según `ollama ps`). No probamos un 8B, que sería más lento en CPU |
| Modelo de embeddings | bge-m3 | **Este sí lo medimos (28-11):** frente a nomic-embed-text, acierto@3 de 0,72 a 0,86 con el mismo corpus (§6 bis) |
| Fragmento | 800 caracteres, 150 de solape, cortando por apartados | El corte por apartados lo medimos (§6 bis); el tamaño de 800 no lo comparamos con otros |
| k | 3 | Lo fija la métrica del enunciado (acierto@3). Medimos k = 5 (0,92 con bge-m3) y lo descartamos: más contexto para un 4B y otro coste medido |
| Fusión de la búsqueda híbrida | RRF con c = 60 | El valor estándar. A propósito no lo ajustamos a nuestras preguntas, para no sobreajustar la evaluación |
| Umbral de abstención | 0,50 | Fijado antes de cambiar de modelo; con bge-m3 descarta 9 de 12 preguntas sin respuesta. No lo hemos reajustado |
| Topes de salida | 500 tokens (200 en JSON) | Cortan bucles: la salida media real del ejecutor fue de 142 tokens por sesión |
| Pasos máximos del ejecutor | 10 | Contado: el caso más largo necesita 9 |
| Tarea en bucle | 10 min, 12 vueltas, 200.000 tokens | Valores de seguridad, no medidos |
| Temperatura y semilla | 0 y 42 | Para que las cifras sean reproducibles |

## 6. Las cifras finales (todas medidas y reproducibles)

| Qué | Resultado | Archivo |
|---|---|---|
| Batería de 20 tareas típicas | **19 de 20** con la versión final (antes 16, 19 y 20 con el corpus pequeño) | `medicion/prueba_casos.json` (+ `prueba_casos_v1.json`, `prueba_casos_v2_corpus_pequeno.json`) |
| RAG, solo el buscador | acierto@3 = **0,86** sobre 50 preguntas y 156 fragmentos (antes 1,0 sobre 24 preguntas y 10 fragmentos) | `medicion/evaluacion_rag.json` |
| RAG, sistema completo (final) | cobertura **0,88** (44/50) y abstención correcta **1,0** (12/12) | `medicion/evaluacion_rag_completa.json` |
| Tokens por sesión (media de las 20) | 6.258 de entrada, 351 de salida, **86 % cacheados**, unos 17 s en un Mac con GPU (55 s en un portátil sin GPU) | `medicion/tokens_ejecucion.json` y `medicion/tokens.md` |
| Gestionar un correo completo | 19.866 de entrada, 884 de salida, 93 % cacheados, unos 2,5 min | `medicion/tokens.md` |

### 6 bis. Ampliación del RAG (28-11-2026)
1. **El problema:** con 5 políticas cortas (10 fragmentos), traer 3 era traer un tercio del corpus: el 1,0 no demostraba nada. Añadimos el texto oficial de la ley de consumidores (BOE: entrega, desistimiento, garantías) y 32 preguntas nuevas (62 en total, 12 sin respuesta).
2. **Primera medida honesta:** acierto@3 = **0,60**. La ley desplazaba a las políticas y `nomic-embed-text`, entrenado sobre todo en inglés, confundía términos concretos.
3. **Experimento sin tocar la app** (`medicion/experimento_rag/`): troceo por apartados + búsqueda híbrida (vectores + BM25 con RRF) → **0,72**; con `bge-m3`, multilingüe → **0,86**. Con `bge-m3` el umbral de 0,50 descarta 9 de 12 preguntas sin respuesta.
4. **Lo que rompió la batería y cómo lo arreglamos:** 17/20. Dos casos omitían el importe de 5,95 € y uno razonó mal la agenda (dijo que las 10:00 chocaban con una reunión de 9:00 a 9:45). Retocar las instrucciones del investigador empeoró otros casos (un ejemplo inventado hizo que se abstuviera en dos dudas buenas; otra frase le hizo inventar que «Baleares incluye Tenerife»). Lo arreglamos con **reglas de código**, que solo actúan ante el fallo: comprobar el hueco, proponer el evento con la herramienta y señalar un importe omitido. Resultado: **19/20**; el que queda (el borrador no menciona el plazo de 14 días) lo aceptamos para no sobreajustar.
5. **Modo Google real (28-11).** Conectamos Gmail, Sheets y Calendar a una cuenta de prueba de la tienda (`probar.py`: 9 herramientas, hoja y bandeja reales) y el caso de la freidora funcionó de principio a fin. Probar sin número de pedido destapó dos fallos que la demo no mostraba: una búsqueda de Gmail mal escrita que devolvía «sin correos» (ahora devuelve los últimos de la bandeja) y una incidencia registrada en el pedido de otro producto (ahora una regla lo impide y el borrador pide el número). DECISIONES 36 y 37.
6. **Lección:** con un modelo pequeño, cada cambio en sus instrucciones mueve casos que iban bien; las reglas de proceso y la medición después de cada cambio son lo que da estabilidad.

**Para qué sirven las 20 tareas:**
1. Son el examen de la app antes de que la vea el profesor.
2. Su media de tokens es el **consumo medido por usuario** que exige el enunciado.

La mezcla de tareas de una tienda real es una **[ESTIMACIÓN]**.

---

## 7. Mercado y negocio (detalle en `mercado/analisis-estrategico.md`)

- E-commerce en España: más de 114.800 M€ en 2025 (+20,6 %, CNMC). El 29,0 % de las empresas de 10 o más empleados y el 11,8 % de las de menos de 10 venden online (INE).
- La competencia cobra por resolución:
  - Intercom Fin: 0,99 $.
  - Zendesk: 1,50 $ / 2,00 $.
  - Gorgias: 0,90–1,00 $.
  - Shopify Inbox: gratis (la principal amenaza).
  - Referencia: unos 10–15 $ por caso atendido por una persona.
- Posicionamiento: trabaja sobre el Gmail y la hoja que la tienda ya usa, sin migrar a otro helpdesk; una persona confirma siempre; cita y se abstiene (medido); el modelo corre en un servidor propio en la UE.
- Servidor de referencia: Hetzner GEX44 (GPU de 20 GB), **232,30 € al mes** desde junio de 2026 (antes 184 €).
- AI Act: el artículo 50 se aplica desde el 2-8-2026 y el alto riesgo del anexo III, desde el 2-12-2027. Propuesta del grupo: **riesgo limitado o mínimo**, con transparencia voluntaria (a validar). RGPD: la tienda es responsable y AtiendeIA encargado del tratamiento (art. 28).

---

## 8. Qué es cada archivo

| Archivo | Para qué sirve |
|---|---|
| `app/servidor.py` | Web en localhost |
| `app/sesion.py` | Una sesión completa y su traza |
| `app/agentes.py` | Los 4 agentes, las reglas de proceso y la verificación |
| `app/rag.py`, `app/indexar.py` | Trocear, vectorizar y buscar |
| `app/llm.py` | Llamadas a Ollama y recuento de tokens |
| `app/plataformas.py` | Cliente MCP |
| `app/servidores/` | Los 3 servidores MCP |
| `app/guardia.py` | Escrituras pendientes y detección de inyección |
| `app/probar.py` | Comprobar las plataformas sin modelo |
| `app/probar_casos.py` | Batería de 20 tareas con comprobación automática |
| `app/evaluar_rag.py` | acierto@3 (con `--completo`: cobertura y abstención) |
| `app/informe_tokens.py` | Tokens medios (última ejecución de cada petición, solo con el modelo actual) |
| `app/vigilar.py` | Tarea en bucle |
| `app/analisis.py` | Análisis de incidencias (bonus); `data/demo/generar_historico.py` crea su histórico de demo |
| `finanzas/modelo_financiero.py` | Todas las cifras del plan de negocio, a partir de `finanzas/supuestos.json` |
| `app/autorizar.py`, `app/google_auth.py` | Modo Google |
| `logs/` | Trazas (no se suben). Las de desarrollo están separadas en `trazas_pruebas_desarrollo.jsonl`, `trazas_contexto_4096.jsonl` y `trazas_orquestador_v1.jsonl` |

---

## 9. Plan de negocio y bonus de análisis (27-11-2026)

| Qué hicimos | Por qué |
|---|---|
| **Análisis de incidencias dentro del producto** (`app/analisis.py`, tarjeta en la web): tasa por producto y transportista, IC de Wilson, prueba z | Bonus del enunciado (+0,15): «el dato, el método y la decisión que cambia». Sin modelo: son cuentas. No se añadió como herramienta del agente para no tocar la batería 20/20 |
| Histórico ficticio de 6 meses con semilla (`data/demo/generar_historico.py`) | Con 5 pedidos no se puede analizar nada; los patrones están puestos a propósito para comprobar que el método los encuentra |
| `medicion/probar_fallo_plataforma.py` | El enunciado pide documentar «qué pasa cuando una falla»: ahora hay una prueba que lo enseña |
| TAM/SAM/SOM con el DIRCE 2025 (418.000 → 31.000 → 268) | Pendiente de la guía del grupo |
| **Modelo financiero como script** (`finanzas/modelo_financiero.py` + `supuestos.json`) | Si una cifra no se puede reproducir, se suspende: el script lee los tokens medidos y regenera todo. Resultado el 27-11: margen 89 %, inversión 90.186 €, ROI 1,09; con las mediciones del 28-11: margen 90 %, inversión 89.810 €, recuperación en el mes 30, ROI 1,15 |
| memoria.pdf (10 páginas) y slides.pdf (15) | Entregables del enunciado |

**Lo que aprendimos del modelo financiero:** el coste del modelo es solo el 2,0 % del precio. Una subida del 50 % del servidor apenas mueve el ROI (1,15 → 1,02); lo que lo rompe es el precio y el coste de captar tiendas. Por eso el roadmap empieza midiendo eso.

---

## 9 bis. Arranque en cualquier ordenador (28-11-2026, Alejandra)

| Qué | Por qué |
|---|---|
| `arrancar.py` (solo biblioteca estándar) + `arrancar.bat` y `arrancar.command` | El enunciado suspende si la app no arranca en el portátil del profesor: un solo comando comprueba Python, crea el entorno, instala, abre Ollama, descarga los modelos y arranca |
| El servidor rehace el índice si faltan los documentos o han cambiado (huella SHA-256 que incluye el modelo y la forma de trocear) y usa otro puerto si el 8000 está ocupado | Evitar los fallos típicos al instalar en otro ordenador |
| Prueba de arranque con un Ollama simulado (`pruebas/`), ejecutada por GitHub Actions en Windows, macOS y Linux con Python 3.10 a 3.14 | No tenemos todos los sistemas a mano; comprueba que todo menos el modelo arranca |
| Librerías de Google en `app/requirements-google.txt` | El profesor arranca en modo demo: menos que instalar |

El trabajo llegó como un zip hecho sobre la versión de la mañana; lo juntamos con git conservando lo de las dos (DECISIONES 29–35), cambiamos su modelo de vectores a `bge-m3` y corregimos que los mensajes del servidor no salieran a tiempo. La prueba pasó entera con Python 3.10.

---

## 10. Lo que queda

- [x] Subido a GitHub (privado): https://github.com/iriagarciamarquez/atiendeia. Revisado antes de subir: 59 archivos, sin secretos.
- [x] Modo Google real conectado y probado (28-11): `probar.py` con datos reales y caso de la freidora completo. Falta guardar el vídeo y las capturas en `medicion/evidencias-google/`.
- [ ] Mover `proyecto-deep` fuera de `claude-course-iria`: el `CLAUDE.md` de la carpeta padre (otro curso) se carga si se abre Claude Code dentro.
- [x] Tokens de construcción, leídos del registro de uso de la herramienta de desarrollo (≈ 88 € entre las tres, `medicion/tokens.md`).
- [x] Número de empresas por tamaño (DIRCE 2025) para TAM, SAM y SOM (comprobar el desglose en INEbase).
- [x] Modelo financiero, `memoria.pdf` y `slides.pdf`, regenerados con las mediciones del 28-11.
- [ ] Ensayar el pitch (15 min) y la defensa (`defensa/preguntas.md`) sin ordenador, rotando quién responde.
