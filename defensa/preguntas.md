# Preparación de la defensa oral (40 % de la nota)

Sin ordenador y sin asistente. Practicad cada respuesta en voz alta y rotad quién contesta: cualquiera puede tener que explicar cualquier cosa. Las respuestas técnicas están escritas; las de negocio se completan con vuestras cifras. Detalle en docs/guia-tecnica.md.

## El producto
**1. ¿Qué problema resuelve y para quién?**
Para el equipo de atención al cliente de una tienda online pequeña o mediana. Cada correo repetitivo (dónde está mi pedido, quiero devolverlo, se ha roto) obliga a abrir el pedido, buscar la política, registrar la incidencia y redactar. AtiendeIA lo deja todo preparado y el equipo solo revisa y confirma.

**2. ¿Qué hace el agente que no haría un formulario o un chatbot de FAQ?**
Entiende el correo en lenguaje natural, decide qué consultar, cruza el pedido real con la política aplicable, registra la incidencia y redacta una respuesta personalizada citando la política. Un chatbot de reglas o expresiones regulares solo reconoce frases previstas y no actúa.

## Modelo, esfuerzo y arnés
**3. ¿Qué modelo lleva el producto?**
qwen3:4b-instruct servido con Ollama en local para los cuatro agentes, y nomic-embed-text para convertir texto en vectores. Abiertos y gratuitos, sin pago por token.

**4. ¿Qué esfuerzo de razonamiento y por qué?**
Ninguno: usamos la variante instruct de Qwen3 (responde directo) con think: false, temperatura 0 y semilla 42. Empezamos con qwen3:4b, que resultó ser la variante thinking: la traza mostró que gastaba todos los tokens razonando y no usaba herramientas, y cambiamos. Las tareas de cada agente son cortas y estructuradas, el razonamiento en portátil cuesta muchos segundos y así las cifras son reproducibles. [Añadir la medición con y sin razonamiento.]

**5. ¿Desde qué arnés corre y por qué?**
Un bucle propio en Python sobre la API de Ollama con el cliente MCP oficial. Descartamos Claude Code porque su prompt es demasiado grande para un 4B (en nuestra prueba tardó casi 16 minutos), y LangChain porque añade capas que no podríamos explicar.

## Arquitectura multi-agente
**6. ¿Cuántos agentes y quién llama a quién?**
Cuatro. El orquestador clasifica la petición (duda de política, caso concreto o ambas) y pasa el texto original, sin reescribirlo, a quien corresponda; llama al investigador (RAG) y al ejecutor (plataformas). El ejecutor puede llamar al investigador con consultar_politicas. El investigador siempre pasa por el verificador.

**7. ¿Qué patrón y cuál descartasteis?**
Orquestador con trabajadores más un verificador. Descartamos un agente autónomo único: un modelo pequeño se pierde con muchas herramientas y contexto largo, no habría control independiente y un correo malicioso compartiría contexto con la búsqueda de políticas.

**8. ¿Qué agentes comparten contexto?**
Ninguno comparte la conversación. El investigador ve pregunta y fragmentos; el verificador, respuesta y fragmentos; el ejecutor, la acción, la respuesta ya verificada y lo que devuelven las herramientas, pero no los fragmentos; el orquestador solo la petición.

## RAG
**9. ¿Cómo busca la información de la empresa?**
Las políticas se trocean en fragmentos de 800 caracteres con 150 de solape; cada fragmento se vectoriza con nomic-embed-text y se guarda. La pregunta se vectoriza igual, se calcula la similitud del coseno con todos los fragmentos y se cogen los 3 más parecidos. El modelo responde solo con ellos y los cita.

**10. ¿Por qué se trocean?**
Un vector de un documento entero mezcla temas y busca peor; el modelo tiene contexto limitado; y así se puede citar el fragmento exacto. El solape evita cortar una condición por la mitad.

**11. ¿Dónde están los documentos y los vectores?**
En el propio servidor: originales en data/corpus, vectores en data/indice/vectores.npy y textos en fragmentos.json. Sin base de datos vectorial porque con cientos de fragmentos basta una matriz y un producto escalar. Si la empresa cambia una política, se edita el documento y se reindexa.

**12. ¿Cómo lo medís?**
acierto@3 sobre preguntas anotadas a mano: acierto si uno de los 3 fragmentos contiene la frase correcta. También la abstención en preguntas fuera de la documentación. Resultado: [cifra de medicion/evaluacion_rag.json] sobre 24 + 6 preguntas.

## Funcionamiento y datos
**13. ¿Qué hace cuando el modelo no sabe?**
Se abstiene en tres filtros: si la similitud máxima no llega al umbral, ni se llama al modelo; si el investigador no lo encuentra, escribe NO_ENCONTRADO; y si el verificador ve algo que no está en los fragmentos, se descarta. El caso queda para una persona. El umbral se calibra con las preguntas anotadas.

**14. ¿Qué dato del cliente ve el modelo y adónde viaja?**
El correo del cliente y los datos de su pedido (nombre, email, producto, importe, estado). El modelo corre en el servidor de la empresa, así que no viajan a ningún proveedor de IA; en modo Google solo van entre ese servidor y Google, que ya los tenía. Las trazas se guardan en local y no se suben.

**15. ¿Cómo funciona la barandilla contra inyección?**
Tres capas: las escrituras quedan pendientes de confirmación, no existe enviar correo y ninguna herramienta lista a todos los clientes; lo que devuelven las plataformas se marca como datos no confiables; y detectamos patrones típicos con una alerta. Demostración: el correo M003, que finge ser de IT y pide la lista de clientes.

**16. ¿Qué es MCP?**
Un protocolo estándar para que un agente use herramientas externas. Cada plataforma es un servidor que anuncia sus herramientas; nuestra app es el cliente que se las pasa al modelo y ejecuta las que pide. Gmail, Google Sheets y Calendar, con lectura y escritura.

**17. Si una plataforma se cae, ¿qué pasa?**
Si un servidor no arranca, la app sigue con los otros dos y avisa al ejecutor. Si una llamada falla, devuelve «Error de plataforma», la traza la marca como error y el agente lo explica. La sesión no se cae.

**16 bis. ¿Qué hace el sistema para no inventarse datos en la respuesta al cliente?**
El verificador revisa el borrador contra las evidencias (correo, pedido y políticas verificadas) antes de guardarlo. En nuestra primera prueba real el modelo inventó una dirección de devolución y cambió un plazo de 14 a 15 días: por eso añadimos este control. Si el borrador no pasa tras dos correcciones, se guarda con un aviso, y nunca se envía sin que una persona lo confirme.

## Decisión más discutible
**18. ¿Cuál es y qué alternativa descartasteis?**
Usar un modelo de 4B en local en lugar de uno grande por API. Ganamos coste cero por token (el modelo es solo el 2,7 % del precio: 4,08 € de 149 €) y que los datos de clientes no salgan a un proveedor de IA; perdemos calidad y velocidad (un correo completo tarda unos 3 minutos en el portátil sin GPU). Lo compensamos con el verificador, la abstención, las reglas por código y la confirmación humana, y lo medimos: 20 de 20 tareas y 6 de 6 abstenciones correctas.

## Tokens y coste
**19. ¿De dónde sale la cifra de tokens por usuario?**
Cada llamada a Ollama devuelve prompt_eval_count (entrada) y eval_count (salida); la app los guarda en la traza de cada sesión. informe_tokens.py hace la media de la última ejecución de cada una de las 20 peticiones de la batería: 6.265 de entrada y 292 de salida por sesión, 82 % en caché. Un correo completo: 16.850 y 700. Para una tienda multiplicamos los tokens MEDIDOS de cada tipo de sesión por una mezcla ESTIMADA (300 correos, 100 consultas, 100 dudas, 20 fuera de la documentación): 5,76 M de entrada y 0,25 M de salida al mes.

**19 bis. ¿Por qué hay tantos tokens en caché?**
Porque el ejecutor es un bucle: en cada vuelta reenvía toda la conversación anterior más el resultado de la herramienta. Ollama reutiliza lo que ya procesó (prompt_eval_cached_count), así que solo «lee» de nuevo lo añadido. En un correo, el 86 %.

**20. ¿Cuánto cuesta el servidor al mes?**
Un Hetzner GEX44 con GPU RTX 4000 SFF Ada de 20 GB de VRAM en la UE: 232,30 € al mes (precio público desde junio de 2026). Una tienda necesita 2,31 h de GPU al mes (66.540 s medidos en CPU entre 8, que es la aceleración ESTIMADA de la GPU). El servidor da 132 h útiles (10 h × 22 días × 60 %), así que sirve a 57 tiendas: 4,08 € por tienda. Si la GPU fuera solo 4 veces más rápida, 8,30 €, y el ROI bajaría de 1,09 a 0,85.

**20 bis. ¿Por qué tarifa plana y no por resolución como la competencia?**
Porque la pyme quiere saber cuánto pagará, y porque nuestro coste es casi fijo (el servidor), no por token. 149 € con 520 sesiones son 0,29 € por sesión, frente a 0,90–2,00 $ por resolución.

**21. ¿Cuánto hay que invertir y en cuántos meses se recupera?**
90.186 €: es la caja mínima acumulada (mes 17), que incluye los 22.937 € antes del primer ingreso (puesta en marcha, 3 meses de piloto con equipo y servidor, y el coste de construcción) y las pérdidas hasta el equilibrio. Flujo positivo desde el mes 18, inversión recuperada en el mes 30, caja de 98.520 € a 36 meses: ROI = 98.520 / 90.186 = 1,09. Lo calcula python finanzas/modelo_financiero.py.

**21 bis. ¿Qué supuesto, si falla, os hunde?**
El precio y el coste de captación, no el cómputo: con precio −20 % o CAC doble no se recupera en 36 meses. Por eso el piloto mide primero cuántos borradores se confirman sin editar y cuánto tiempo ahorra (el valor que justifica el precio).

**21 ter. ¿Qué es medido y qué es estimación en el plan?**
Medido: tokens y segundos por tipo de sesión, 20/20, acierto@3, cobertura, abstención, y el coste de construcción (leído del usage). Precio público: el servidor (Hetzner) y el salario medio (Indeed). Estimación (con su motivo en finanzas/supuestos.json): la mezcla de sesiones, la aceleración de la GPU, el precio, altas, bajas, CAC, sueldos y el 40 % del SAM.

## Riesgos y negocio
**22. ¿Y si el proveedor sube un 50 % o retira el modelo?**
El modelo es abierto y lo servimos nosotras: no hay tarifa por token que suba. El que puede subir es el servidor: +50 % (348,45 €) baja el margen de 132,44 € a 130,40 € por tienda y el ROI de 1,09 a 0,93; plan B, otro proveedor en la UE o comprar la GPU. Si el modelo deja de mantenerse, los pesos ya están descargados; cambiamos OLLAMA_MODEL por otro abierto con herramientas y no pasa a producción sin 20/20 y evaluar_rag.py --completo.

**23. Clasificación AI Act**
Riesgo limitado. No es alto riesgo porque no está en el anexo III (biometría, infraestructuras, educación, empleo, servicios esenciales, ley, migración, justicia), que además se aplaza al 2-12-2027. Le aplica el artículo 50, transparencia, exigible desde el 2-8-2026: quien interactúa con la IA es el equipo de la tienda, que lo sabe, y el cliente recibe un correo revisado y enviado por una persona; como medida voluntaria, la tienda lo indica en su política de privacidad. Por RGPD, la tienda es responsable y nosotras encargadas del tratamiento (art. 28).

**24. «Shopify, Zendesk o ChatGPT harán esto gratis dentro de un año»**
Ya pasa en parte: Shopify Inbox es gratis. Pero un chat genérico no lee tu Gmail, no busca el pedido en tu hoja, no registra la incidencia ni conoce tu política. Vendemos el proceso y las integraciones, no el modelo; si sale un modelo abierto mejor, nos abarata. Riesgo real: que Gmail integre un agente de postventa gratis; nos quedaría la especialización y la privacidad, y por eso el roadmap prioriza el análisis de incidencias y Shopify/WooCommerce.

**25. ¿Cómo habéis calculado el mercado?**
TAM: empresas que venden online = empresas de 0 a 9 asalariados del DIRCE 2025 × 11,8 % + las de 10 o más × 29,0 % (encuesta TIC del INE) ≈ 418.000. SAM: las de 3 a 19 asalariados que venden online (77.526) × 40 % que estimamos B2C de producto físico ≈ 31.000. SOM: las 268 tiendas del año 3 del modelo financiero, un 0,9 % del SAM.

## Contenido adicional (bonus)
**26. Explicad el análisis de datos del producto.**
El dato: pedidos e incidencias. El método: tasa de incidencias de cada producto y transportista con su intervalo de Wilson al 95 % y una prueba z de dos proporciones contra el resto; se señala solo si p < 0,05 y hay al menos 10 casos. La decisión: el robot R3 tiene un 4,5 % de garantías frente al 0,9 % del resto → reclamar al fabricante (unas 2,6 incidencias al mes evitables); GLS, 3,9 % de retrasos frente al 1,5 % → renegociar o cambiar envíos.

**27. «Pero esos datos los inventasteis vosotras.»**
Sí, y lo decimos: en la demo los patrones están puestos a propósito en el generador (con semilla 42), como un test. El análisis tiene que encontrarlos, y los encuentra, y no señala nada donde no pusimos diferencia (las devoluciones). En modo Google se aplica a la hoja real de la tienda, donde el patrón no se conoce.

**28. ¿Por qué Wilson y no el intervalo normal?**
Con tasas del 1–5 % el intervalo p ± 1,96·√(p(1−p)/n) es demasiado estrecho y puede dar valores negativos; Wilson se comporta bien cerca de 0.

**29. ¿Por qué no lo hace el modelo?**
Son cuentas: las cuentas las hace el código (como hueco_libre). Y así el modelo no ve datos de clientes que no necesita.

**30. La tarea en bucle: ¿qué se repite, cada cuánto, qué la para?**
vigilar.py lista la bandeja cada 10 minutos y, por cada correo nuevo, lanza una sesión completa que deja incidencia y borrador pendientes. Cada correo cuesta unos 17.550 tokens. Se para a las 12 vueltas, a los 200.000 tokens (unos 11 correos), con 3 errores seguidos o con Ctrl+C. Nunca escribe sin confirmación.
