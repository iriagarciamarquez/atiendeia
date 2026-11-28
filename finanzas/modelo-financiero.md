# Modelo financiero

**Todo lo calcula un script.** No se edita ninguna cifra a mano: se cambia un supuesto en `finanzas/supuestos.json` y se vuelve a ejecutar.

```powershell
pip install -r finanzas/requirements.txt
python finanzas/modelo_financiero.py
```

| Archivo | Qué contiene |
|---|---|
| `supuestos.json` | Cada supuesto con su tipo (MEDIDO, PRECIO PÚBLICO o ESTIMACIÓN) y su motivo |
| `modelo_financiero.py` | El cálculo, comentado paso a paso |
| `resultados.json` / `resultados.md` | Todas las cifras de la memoria y del pitch, con la simulación mes a mes |
| `graficos/` | Caja acumulada, ingresos y costes, y margen por tienda |

## Cómo calcula (para explicarlo sin ordenador)
1. **Lo medido:** tokens y segundos de cada tipo de sesión, de `medicion/prueba_casos.json` (batería de 20).
2. **Consumo por tienda** = sesiones de cada tipo al mes [ESTIMACIÓN] × lo medido → 6,61 M tokens de entrada, 0,30 M de salida, 92 % en caché, 1,73 h de GPU.
3. **Capacidad del servidor** = 10 h × 22 días × 60 % = 132 h útiles ÷ 1,73 h = **76 tiendas por servidor** → 232,30 € ÷ 76 = **3,06 €/tienda**.
4. **Margen por tienda** = 149 € − 3,06 € − 12,48 € (soporte y cobro) = **133,46 € (90 %)**.
5. **Simulación de 36 meses:** meses 1–3 de piloto sin ingresos; después altas (3, 4, 5… hasta 14 al mes), bajas del 3 % mensual, un servidor más cada 76 tiendas, CAC de 450 € por alta, equipo fijo y dos contrataciones (meses 13 y 25).
6. **Inversión necesaria** = la caja acumulada más negativa (lo que el inversor tiene que poner): **89.760 €** (mes 17).
7. **Recuperación** = el mes en que la caja acumulada vuelve a ser ≥ 0: **mes 30**.
8. **ROI a 3 años** = caja acumulada en el mes 36 ÷ inversión = 102.896 ÷ 89.760 = **1,15**.
9. **Punto de equilibrio en usuarios** = costes fijos ÷ margen por tienda = **66 tiendas** (año 2) y **86** (año 3).

## Resumen de resultados
Ver `resultados.md` (generado). Escenarios: GPU +50 % → ROI 1,01; GPU la mitad de rápida → 0,98; bajas del 5 % → 0,16; precio −20 % → −0,27; CAC doble → −0,47.

## Pendiente
- `coste_construccion_eur` en `supuestos.json`: leerlo del usage de la herramienta (medicion/tokens.md, parte A) y volver a ejecutar.
- Medir la aceleración real de la GPU (`aceleracion_gpu`) en el servidor con la batería de 20 casos.
