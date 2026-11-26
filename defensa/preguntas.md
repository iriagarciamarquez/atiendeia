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
Usar un modelo de 4B en local en lugar de uno grande por API. Ganamos coste cero por token y que los datos de clientes no salgan a un proveedor de IA; perdemos calidad. Lo compensamos con el verificador, la abstención y la confirmación humana. [Añadir el dato medido.]

## Tokens y coste (completar con cifras medidas)
**19. ¿De dónde sale la cifra de tokens por usuario?**
De logs/trazas.jsonl: cada llamada a Ollama devuelve prompt_eval_count y eval_count; informe_tokens.py calcula la media por caso. Cifra: [ ].

**20. ¿Cuánto cuesta el servidor al mes?** [ ]

**21. ¿Cuánto hay que invertir y en cuántos meses se recupera?** [ ]

## Riesgos y negocio (completar)
**22. ¿Y si el proveedor sube un 50 % o retira el modelo?**
El modelo es abierto y lo servimos nosotros: no hay proveedor que suba su tarifa. Si sube el servidor un 50 %: [impacto en margen]. Si un modelo deja de mantenerse, se cambia OLLAMA_MODEL por otro abierto con herramientas y se vuelve a medir con evaluar_rag.py.

**23. Clasificación AI Act:** [completar con la investigación]

**24. «Shopify, Zendesk o ChatGPT harán esto gratis dentro de un año»:** [completar]
