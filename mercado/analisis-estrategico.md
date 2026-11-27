# Análisis estratégico y de mercado de AtiendeIA

Investigación hecha el 26-11-2026. Cada dato lleva su fuente (lista al final, numerada). Lo que no tiene fuente está marcado como **[ESTIMACIÓN]** con su supuesto. Revisad cada fuente antes de copiar nada en la memoria: varias son blogs de empresas competidoras (marcadas con ⚠), útiles para conocer precios pero con interés comercial.

---

## 1. Tamaño del mercado

**Datos medidos (fuentes oficiales):**
- El comercio electrónico en España facturó **más de 114.800 millones de euros en 2025**, un 20,6 % más que en 2024 [1].
- En el primer trimestre de 2026 facturó **29.643 millones de euros**, un 15,1 % más interanual, con **más de 549 millones de transacciones** (+16 %) [2].
- El **29,0 %** de las empresas españolas con 10 o más empleados vendió por comercio electrónico en 2025 [3].
- Entre las empresas de **menos de 10 empleados**, el porcentaje fue del **11,8 %** [3].
- En España había **3.310.824 empresas activas** a 1 de enero de 2025 [4], y **1.203.242 unidades legales empleadoras** a principios de 2026 [5].

**Empresas activas por número de asalariados (INE, DIRCE a 1-1-2025)** [4], [23]:

| Asalariados | Empresas |
|---|---|
| Sin asalariados | 1.800.443 (= total − resto; 54,4 % del total según el INE) |
| 1 a 2 | 901.955 |
| 3 a 5 | 314.941 |
| 6 a 9 | 132.013 |
| 10 a 19 | 85.467 |
| 20 o más | 76.005 |
| **Total** | **3.310.824** |

✔ Desglose comprobado el 27-11-2026 en la nota de prensa oficial del INE (DIRCE a 1-1-2025, tabla «Empresas activas según sector económico, por intervalo de asalariados», https://ine.es/dyngs/Prensa/DIRCE2025.pdf): total 3.310.824; 1.800.443 sin asalariados; 901.955 (1-2); 314.941 (3-5); 132.013 (6-9); 85.467 (10-19); 76.005 (20 o más). Coinciden todas las cifras: el TAM y el SAM no cambian.

**Cálculo del mercado (reproducible: los porcentajes de venta online son del INE [3]):**

| Nivel | Definición | Cálculo | Empresas | En € al año (×149 €×12) |
|---|---|---|---|---|
| **TAM** | Empresas en España que venden online | (1.800.443 + 1.348.909) × 11,8 % + (85.467 + 76.005) × 29,0 % = 371.624 + 46.827 | **≈ 418.000** | ≈ 748 M€ |
| **SAM** | Venden online, con un equipo de atención de 1 a 5 personas (3 a 19 asalariados) y que venden producto físico a consumidor final con postventa por correo | (314.941 + 132.013) × 11,8 % + 85.467 × 29,0 % = 77.526 → × 40 % [ESTIMACIÓN: parte B2C de producto físico] | **≈ 31.000** | ≈ 55 M€ |
| **SOM (año 3)** | Tiendas que captamos según el modelo financiero | 268 tiendas (finanzas/resultados.json) | **268 (0,9 % del SAM)** | ≈ 0,48 M€ de ingresos recurrentes anuales |

Supuestos y límites: el INE da el % de venta online para «menos de 10» y «10 o más» empleados; aplicar el 29,0 % al tramo de 10 a 19 lo sobrestima (las grandes venden más online). El 40 % de B2C con producto físico es una ESTIMACIÓN del grupo (excluye servicios, B2B y venta solo en marketplaces). El SOM no se fija a mano: sale de la curva de altas y bajas del modelo financiero.

---

## 2. Competencia (precios verificados en noviembre de 2026)

La competencia ya cobra por **resultado** (por conversación resuelta por la IA), no por usuario:

| Competidor | Qué hace | Precio de la IA | Fuente |
|---|---|---|---|
| **Intercom Fin** | Agente de IA para chat y correo, también sobre otros helpdesks | 0,99 $ por resolución; 1,99 $ por resolución en voz | [6], [7] |
| **Zendesk AI agents** | Agentes de IA dentro del helpdesk de Zendesk | 1,50 $ por resolución automatizada con volumen comprometido, 2,00 $ sin compromiso; más asientos desde 19 $ por agente y mes y Copilot a 50 $ por agente y mes | [8] ⚠, [9] ⚠ |
| **Gorgias AI Agent** | Helpdesk para e-commerce (sobre todo Shopify) con agente de IA | 0,90 $ por resolución con pago anual y 1,00 $ mensual; cada resolución cuenta además como ticket facturable del plan | [10] ⚠ |
| **Shopify Inbox** | Chat con agente de IA para tiendas Shopify | **Gratis** | [11] |
| eesel AI, Richpanel, etc. | Agentes de IA sobre helpdesks existentes | Desde 299 $ al mes, tarifa fija | [10] ⚠ |

**Referencia de valor:** los análisis del sector sitúan la resolución por IA en **0,99–1,50 $**, frente a unos **10–15 $ por caso atendido por una persona** [12].

**Coste del trabajo que sustituimos (España):**
- Salario medio en atención al cliente: **19.834 € al año** (Indeed, julio de 2026) [13].
- Según la encuesta de Paylab, el 80 % cobra entre **1.253 y 2.684 € brutos al mes** [14].

**Lo que NO hacen bien los competidores, según sus propios usuarios** (útil para el posicionamiento):
- Las reseñas de Shopify Inbox señalan respuestas en el idioma equivocado, enlaces inventados y respuestas distintas según cómo se formule la pregunta [15].
- Otros piden poder responder por correo o pasar la conversación a una persona [11], [16].

---

## 3. Posicionamiento de AtiendeIA

**Nuestra propuesta en una frase:** el agente que prepara el caso completo de postventa (consulta el pedido, aplica tu política citándola, registra la incidencia y redacta la respuesta) en el correo y la hoja de cálculo que la tienda ya usa, con un modelo que corre en un servidor europeo propio y nunca envía nada sin que una persona lo confirme.

Las diferencias frente a la competencia:

| | Intercom / Zendesk / Gorgias | Shopify Inbox | **AtiendeIA** |
|---|---|---|---|
| Canal | Su propio helpdesk o chat | Chat de la tienda | **El Gmail y la hoja que ya usa la tienda** |
| ¿Hay que migrar a otro helpdesk? | Sí (salvo Fin sobre otros) | Solo Shopify | **No** |
| Responde al cliente | Sola | Sola | **Propone; una persona confirma** |
| ¿Inventa políticas? | Riesgo según configuración | Reseñas de enlaces inventados [15] | **Cita la política y se abstiene si no está (100 % de abstención correcta medida)** |
| Dónde se procesan los datos | Nube del proveedor (EE. UU. en muchos casos) | Shopify | **Modelo abierto en servidor propio en la UE** |
| Precio | 0,90–2,00 $ por resolución + plan | Gratis | [ESTIMACIÓN] ver finanzas |

**¿Qué pasa si el modelo generalista hace esto gratis dentro de un año?** (pregunta obligatoria del enunciado)
- **Ya ha pasado en parte:** Shopify Inbox es gratis [11]. La amenaza es real y hay que reconocerla.
- **Nuestra defensa:**
  1. Trabajamos sobre el correo y la hoja que ya usa la tienda, sin que tenga que estar en Shopify ni cambiar de helpdesk.
  2. Nuestro valor está en el **proceso** (incidencia registrada, verificación, reglas fijas del negocio), no en el modelo. Si sale un modelo abierto mejor, lo cambiamos en una línea (`OLLAMA_MODEL`) y lo volvemos a medir con nuestras pruebas.
  3. Los datos no salen a un proveedor de IA externo.
- **Riesgo que hay que decir:** si Gmail o Google Workspace integran un agente equivalente de forma gratuita, la ventaja se reduce a la privacidad y a la especialización en postventa.

---

## 4. Las cinco fuerzas de Porter

| Fuerza | Intensidad | Por qué |
|---|---|---|
| **Rivalidad entre competidores** | Alta | Grandes del helpdesk (Zendesk, Intercom) y especialistas en e-commerce (Gorgias) ya venden agentes de IA, y todos convergen en precio por resolución [6], [8], [10] |
| **Amenaza de nuevos entrantes** | Alta | Construir un agente es barato (este proyecto lo demuestra con modelos abiertos). La barrera está en la fiabilidad medida y en las integraciones, no en la tecnología |
| **Amenaza de sustitutivos** | Alta | Plataformas que lo incluyen gratis (Shopify Inbox [11]), plantillas de respuesta o un empleado más (unos 19.800 € al año [13]) |
| **Poder de negociación de los clientes** | Medio-alto | Las pymes son muy sensibles al precio y pueden cambiar de herramienta con facilidad. Las protege que AtiendeIA no les obliga a migrar sus datos |
| **Poder de negociación de los proveedores** | Bajo-medio | El modelo es abierto: no dependemos de la tarifa de ningún proveedor de IA. Sí dependemos de Google (API de Gmail y Sheets) y del alquiler de GPU, cuyo precio ha subido en 2026 (ver finanzas) [17] |

**Conclusión:** mercado atractivo por volumen y crecimiento [1], [2], pero muy competido. La estrategia viable es de **nicho**: pymes de e-commerce en España que trabajan con correo y hojas de cálculo y que valoran la privacidad y no inventar respuestas.

---

## 5. Matriz BCG

La matriz BCG clasifica productos dentro de una cartera. AtiendeIA es un solo producto en su lanzamiento, así que se aplica a sus líneas posibles:

| Línea | Crecimiento del mercado | Cuota relativa | Cuadrante |
|---|---|---|---|
| Gestión de correos de postventa (núcleo) | Alto (comercio electrónico +15 % interanual [2]) | Baja (entrante) | **Interrogante**: invertir para ganar cuota |
| Respuestas sobre políticas (RAG) | Alto | Baja; competidores gratis | Interrogante con riesgo de **perro** si se vuelve gratuito |
| Versión para otros sectores (reservas, citas) | — | — | Futuro, en el roadmap |

---

## 6. Cadena de valor

**Actividades primarias:**
- **Logística de entrada:** conexión a Gmail, Sheets y Calendar por MCP; carga de las políticas de la tienda.
- **Operaciones:** los cuatro agentes, el RAG, la verificación y las reglas de proceso.
- **Salida:** borradores, incidencias y citas pendientes de confirmar.
- **Marketing y ventas:** venta directa a tiendas online; demo con sus propios correos.
- **Servicio:** alta (cargar sus políticas y su hoja) y medición mensual de calidad con la batería de pruebas.

**Actividades de apoyo:**
- **Infraestructura:** servidor con GPU en la UE.
- **Tecnología:** modelos abiertos (Qwen3, nomic-embed-text).
- **Recursos humanos:** equipo pequeño.

**Dónde está nuestra ventaja:** en **operaciones**. Las reglas fijas del negocio las garantiza el código (incidencia obligatoria, hueco libre en la agenda, limpieza del borrador), el verificador revisa el trabajo y la calidad está **medida**: 20 de 20 casos y 95,8 % de cobertura con 100 % de abstención correcta.

---

## 7. DAFO

| **Fortalezas** | **Debilidades** |
|---|---|
| Calidad medida y reproducible (20/20 casos, abstención correcta 100 %) | Modelo pequeño (4B): más lento y menos capaz que los modelos grandes |
| Sin coste por token y sin dependencia de un proveedor de IA | Hace falta un servidor con GPU (coste fijo) desde el primer cliente |
| Funciona sobre las herramientas que ya usa la tienda | Solo tres integraciones (Google); sin Shopify ni WooCommerce todavía |
| Los datos no salen a terceros; persona siempre en el bucle | Equipo sin trayectoria ni marca |
| **Oportunidades** | **Amenazas** |
| Comercio electrónico en crecimiento: 114.800 M€ en 2025, +20,6 % [1] | Agentes gratuitos dentro de las plataformas (Shopify Inbox [11]) |
| Transparencia obligatoria del AI Act desde el 2-8-2026 [18]: los clientes buscan proveedores que la cumplan | Guerra de precios por resolución (0,85–2,00 $) [8], [10] |
| Pymes con IA todavía poco extendida: 21,4 % de las de menos de 10 empleados la usan [3] | Subida del precio de las GPU: el servidor de referencia pasó de 184 € a 232,30 € al mes en 2026 [17], [19] |
| | Cambios en las API o permisos de Google |

---

## 8. Riesgos regulatorios: clasificación según el AI Act

**Calendario vigente** (tras el Ómnibus digital, Reglamento (UE) 2026/1744):
- Las obligaciones de **transparencia del artículo 50** se aplican desde el **2 de agosto de 2026** [18], [20].
- Las de **alto riesgo del anexo III** se aplazan al **2 de diciembre de 2027** [21].

**Clasificación de AtiendeIA (conclusión del grupo; revisarla con el profesor):**
- **No es de alto riesgo.** No está en los ámbitos del anexo III: biometría, empleo, educación, migración, acceso a servicios esenciales [21].
- **Artículo 50 (transparencia):** obliga a avisar cuando una persona interactúa directamente con una IA [22]. En AtiendeIA, quien interactúa con la IA es el equipo de la tienda, que sabe que es una IA, y el cliente recibe un correo revisado y enviado por una persona. Aun así, se propone como medida voluntaria indicar en la política de privacidad de la tienda que se usa IA para preparar las respuestas.
- **Conclusión:** riesgo **limitado o mínimo**, con transparencia voluntaria.

**RGPD:** la tienda es la responsable del tratamiento y AtiendeIA el encargado. Hace falta un contrato de encargo (art. 28 del RGPD). Las medidas que ya tenemos: el modelo en un servidor propio en la UE, los permisos mínimos de Google y las trazas guardadas en local.

**Qué hacemos si el proveedor sube la tarifa un 50 % o retira el modelo** (pregunta obligatoria):
- **Modelo:** es abierto y lo servimos nosotros, así que nadie puede subir su tarifa. Si deja de mantenerse, cambiamos `OLLAMA_MODEL` por otro abierto con herramientas y pasamos `probar_casos.py` y `evaluar_rag.py` antes de cambiar.
- **Servidor:** si el alquiler de la GPU sube un 50 % (de 232,30 € a unos 348 € al mes [17]), el impacto en el margen se calcula en el modelo financiero. Alternativas: otro proveedor en la UE, o comprar la GPU y amortizarla.

---

## Fuentes

1. CNMC, nota de prensa del comercio electrónico IV-2025 (3-7-2026): https://www.cnmc.es/sites/default/files/editor_contenidos/Notas%20de%20prensa/2026/20260703_NP%20CE_IV_25.pdf
2. CNMC, comercio electrónico I-2026 (2-10-2026): https://www.cnmc.es/prensa/comercio-electronico-20261002
3. INE, Encuesta TIC y comercio electrónico en las empresas 2025 – I trim. 2026: https://ine.es/dyngs/Prensa/en/ETICCE20251T2026.pdf
4. INE, DIRCE a 1-1-2025: https://ine.es/dyngs/Prensa/DIRCE2025.htm
5. INE, Coyuntura demográfica de empresas, 1.º y 2.º trimestre de 2026: https://www.ine.es/dyngs/Prensa/CODEM2026.htm
6. Intercom, precio de Fin por resultado: https://www.intercom.com/help/en/articles/8205718
7. Stripe, caso Intercom Fin (0,99 $ por resolución): https://stripe.com/customers/intercom-pricing
8. ⚠ eesel AI, Zendesk AI agents 2026 (1,50 $ / 2,00 $): https://www.eesel.ai/blog/a-complete-guide-to-zendesk-ai-agents-setup-costs-and-best-practices
9. ⚠ Voiceflow, precios de Zendesk 2026 (Copilot 50 $ por agente): https://www.voiceflow.com/blog/zendesk-pricing
10. ⚠ eesel AI, precios de Gorgias AI 2026: https://www.eesel.ai/blog/gorgias-ai-pricing-complete-2026-cost-breakdown-and-guide y https://www.eesel.ai/blog/gorgias-automate-pricing-per-resolution-2026
11. Shopify App Store, Shopify Inbox (gratis, con agente de IA): https://apps.shopify.com/chat
12. Sacra, Intercom monetiza la IA por resolución: https://sacra.com/chat/h/ea6794a1-b8c6-4d1b-998d-0f9297e7fd59/
13. Indeed, salario de atención al cliente en España (julio de 2026): https://es.indeed.com/salaries/Atenci%C3%B3n-al-cliente-Salaries
14. Paylab, salarios de atención al cliente en España: https://www.paylab.com/es/salarios/atencion-al-cliente?lang=es
15. Shopify App Store, reseña de Shopify Inbox: https://apps.shopify.com/reviews/2303719
16. Shopify, página de Inbox con reseñas: https://www.shopify.com/id/chat
17. Hetzner, ajuste de precios desde el 15-6-2026 (GEX44 a 232,30 € al mes): https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/
18. Ropes & Gray, el artículo 50 se aplica desde el 2-8-2026: https://www.ropesgray.com/en/insights/viewpoints/2026/08/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations
19. Hetzner, lanzamiento del GEX44 (184 € al mes): https://www.hetzner.com/news/new-gpu-server
20. Economist & Jurist, obligaciones exigibles en agosto de 2026 tras el Ómnibus: https://www.economistjurist.es/zbloque-1/reglamento-europeo-de-ia-tras-el-omnibus-que-obligaciones-y-sanciones-ya-son-exigibles-en-agosto-de-2026/
21. Cuatrecasas, publicación del Ómnibus digital sobre IA: https://www.cuatrecasas.com/es/global/propiedad-intelectual/art/se-publica-reglamento-omnibus-digital-ia
22. Economist & Jurist, directrices de transparencia del art. 50: https://www.economistjurist.es/articulos-juridicos-destacados/verdades-y-mentiras-del-omnibus-tengo-que-etiquetar-el-contenido-generado-con-ia-a-partir-del-2-de-agosto-de-2026/
23. To Growth, «Cuántas empresas hay en España» (desglose del DIRCE 2025 por asalariados; fuente secundaria): https://to-growth.com/blog/cuantas-empresas-hay-en-espana/ · INE, nota de prensa DIRCE 2025 (PDF): https://www.ine.es/dyngs/Prensa/DIRCE2025.pdf
