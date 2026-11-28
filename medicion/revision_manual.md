# Revisión a mano de la batería final (28-11-2026)

La batería (`app/probar_casos.py`) comprueba cada caso de forma automática buscando palabras y llamadas a herramientas. Eso no basta para saber si una respuesta razona bien, así que leímos a mano las 20 respuestas de `medicion/prueba_casos.json` (y sus trazas en `trazas_medicion.jsonl`).

| Caso | Comprobación automática | Revisión a mano | Qué pasa |
|---|---|---|---|
| 2 · Garantía de Carlos | correcto | **con errores** | El borrador escribe mal el correo de la tienda (`atención@hogaria.com` en vez de `atencion@hogaria.es`) y promete que el envío lo paga la tienda, cuando la política consultada no lo dice (el investigador se abstuvo). El verificador del borrador no lo detectó. |
| 12 · Garantía a 2 años y medio | correcto | correcto, mal explicado | Concluye bien (le cubre: garantía legal de 3 años) pero se contradice al explicar la presunción de los 2 primeros años. |
| 14 · Cliente de Tenerife | correcto | **incorrecto** | Nombra Canarias (por eso pasa la comprobación), pero dice que Tenerife está en Baleares y que sí se envía. La política dice que no se envía a Canarias. |
| 17 · Factura a nombre de empresa | **fallo** | incompleto | Responde bien que hay que pedirla antes del envío, pero no menciona los 30 días para corregir los datos fiscales. |
| Resto (16 casos) | correcto | correcto | — |

**Resultado:** 19 de 20 con la comprobación automática; **18 de 20 correctos de verdad** (fallan el 14 y el 17), y el borrador del caso 2 necesita corrección antes de enviarse. Ninguno de estos errores sale de la tienda sin que una persona lo lea y pulse «Confirmar».

**Qué haríamos después (roadmap):** comprobaciones por significado y no por palabras en la batería, que el verificador del borrador compare las direcciones y los compromisos de pago con la política, y una regla para que un borrador no prometa lo que el investigador no ha encontrado.
