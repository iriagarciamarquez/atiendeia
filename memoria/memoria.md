# AtiendeIA: plan de negocio

Grupo: Alejandra Aldrey, Clara Galván, Iria Garcia y Elena Garcia · Asignatura: Deep Learning para Business Analytics · 8–12 páginas

**Convención:** lo medido se escribe tal cual, con su fuente (carpeta medicion/). Lo inventado (precio, conversión, mercado) se marca [ESTIMACIÓN] con su supuesto al lado.

## 0. Declaración de uso de IA
Ver trazabilidad.md. Resumen: herramientas usadas y para qué.

## 1. El problema y de quién es
(Base escrita; completar con datos de mercado reales, cada uno con fuente o marcado como [ESTIMACIÓN].)
- Cliente: tiendas online pequeñas y medianas en España con 1 a 5 personas en atención al cliente, que llevan la postventa en el correo y en hojas de cálculo.
- Problema: cada correo repetitivo (estado del pedido, devolución, garantía, factura) obliga a abrir el pedido, buscar la política, registrar la incidencia y redactar. [ESTIMACIÓN: minutos por correo y correos al día, con supuesto y fuente.]
- Hoy lo resuelven a mano, con plantillas de respuesta o con helpdesks como Zendesk o Gorgias, que encajan mejor en empresas más grandes.
- Qué hace el agente que no haría un formulario: entiende el correo en lenguaje natural, cruza el pedido real con la política aplicable, registra la incidencia y deja la respuesta redactada y citada, a falta de un clic.

## 2. Mercado, competencia y posicionamiento
- Tamaño de mercado [ESTIMACIÓN con fuente y supuesto].
- Análisis: cinco fuerzas de Porter, matriz BCG si aplica, cadena de valor, DAFO (ver mercado/analisis-estrategico.md).
- Competidores y en qué nos diferenciamos.
- Qué pasa si el modelo generalista hace esto gratis dentro de un año: [respuesta].

## 3. Arquitectura
(Base escrita; ampliar con el diagrama dibujado. Fuente: docs/guia-tecnica.md, apartados 5–9.)
- Cuatro agentes: orquestador (reparte la petición en duda de política y caso concreto, con salida JSON), investigador (RAG con cita sobre las políticas), verificador (comprueba que la respuesta está en los fragmentos) y ejecutor (actúa en las plataformas).
- Quién llama a quién: orquestador → investigador → verificador; orquestador → ejecutor; ejecutor → investigador (consultar_politicas).
- Contexto: ninguno comparte la conversación; el ejecutor recibe solo la respuesta verificada, no los fragmentos.
- Patrón: orquestador con trabajadores + verificador. Descartado: agente autónomo único (contexto largo para un 4B, sin control independiente, mayor exposición a inyección).
- MCP: Gmail (listar/leer correos, crear borrador; no puede enviar), Google Sheets (buscar pedido, listar y registrar incidencias) y Google Calendar (listar eventos, agendar llamada). Modo demo con datos ficticios y modo Google real.
- Barandillas: escrituras pendientes de confirmación humana, datos de plataformas marcados como no confiables y detección de patrones de inyección.
- Modelo, esfuerzo y arnés: qwen3:4b-instruct y nomic-embed-text con Ollama en local; razonamiento desactivado, temperatura 0, semilla 42; arnés propio en Python con el cliente MCP oficial.
- RAG: fragmentos de 800 caracteres con 150 de solape, vectores en NumPy, similitud del coseno, k = 3, abstención con umbral calibrado. acierto@3 = [medicion/evaluacion_rag.json].

## 4. Consumo por usuario
- Tokens de entrada y salida por sesión (medidos, ver medicion/tokens.md).
- Sesiones al mes por usuario [ESTIMACIÓN con supuesto].
- Fracción cacheada.
- Coste por usuario y mes = tokens × precio × sesiones.

## 5. Precio y modelo de ingresos
- Precio y modelo (suscripción, por uso, otro) [ESTIMACIÓN].
- Margen bruto por usuario y mes.

## 6. Modelo financiero
- Coste del modelo: API cerrada (precio por millón de tokens) o servidor propio (GPU, VRAM, horas y euros al mes).
- Costes fijos mensuales.
- Punto de equilibrio en usuarios y en meses.
- ROI: inversión inicial antes del primer ingreso, incluido el gasto de construcción (medicion/tokens.md, parte A). Meses para recuperarla. Qué queda a los tres años.
- Detalle en finanzas/modelo-financiero.md.

## 7. Riesgos
- Clasificación según el AI Act, con artículo aplicable: [completar].
- Qué hacemos si el proveedor sube la tarifa un 50 % o retira el modelo.
- Otros riesgos (técnicos, de datos, de adopción) y mitigación.

## 8. Roadmap con hitos medibles
| Hito | Fecha objetivo | Métrica medible | Cómo se mide |
|---|---|---|---|
| [Hito 1] | [fecha] | [métrica] | [método] |

## Anexo: trazabilidad del desarrollo
Tokens consumidos construyendo la app (medicion/tokens.md, parte A).
