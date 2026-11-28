# Resultados del modelo financiero (generado por finanzas/modelo_financiero.py: no editar a mano)

## Consumo medido por tipo de sesión (batería de 20 casos, qwen3:4b-instruct)

| Tipo | Casos | Entrada | Salida | Cacheados | Segundos (CPU portátil) |
|---|---|---|---|---|---|
| correo | 5 | 19866 | 884 | 18415 | 145.8 |
| consulta_plataforma | 5 | 5039 | 134 | 4886 | 23.6 |
| duda_politica | 7 | 1446 | 234 | 945 | 35.0 |
| fuera_documentacion | 3 | 259 | 13 | 244 | 5.5 |

Tienda tipo [ESTIMACIÓN de la mezcla]: 520 sesiones/mes → 6.613.480 tokens de entrada. 302.260 de salida. 92% cacheados. 1.73 h de GPU/mes.

Servidor: 76 tiendas por servidor GPU; coste del modelo por tienda con el servidor lleno: 3.06 €/mes.

Margen unitario: precio 149 € − modelo 3.06 € − otros variables 12.48 € = **133.46 € (90%)**

Tiendas para cubrir costes fijos: 66 (año 2) y 86 (año 3).

## Resultado por año

| Año | Tiendas al cierre | Ingresos | Costes | Resultado | Caja acumulada |
|---|---|---|---|---|---|
| 1 | 58 | 35.561 € | 111.115 € | -75.554 € | -75.554 € |
| 2 | 181 | 226.538 € | 204.146 € | 22.392 € | -53.161 € |
| 3 | 268 | 412.533 € | 256.477 € | 156.056 € | 102.896 € |

- Inversión necesaria (caja mínima acumulada): **89.760 €**
- Primer mes con flujo positivo sostenido: 18 · Mes en que se recupera la inversión: 30
- Caja acumulada a 36 meses: 102.896 € · ROI a 3 años: 1.15

## Escenarios

| Escenario | Margen unitario | Inversión | Recuperación (mes) | Caja a 36 m | ROI 3 años |
|---|---|---|---|---|---|
| Base | 133.46 € | 89.760 € | 30 | 102.896 € | 1.15 |
| Servidor GPU +50 % | 131.93 € | 92.199 € | 30 | 93.371 € | 1.01 |
| GPU solo ×4 (no ×8) | 130.4 € | 91.618 € | 31 | 89.422 € | 0.98 |
| Precio −20 % (119 €) | 103.91 € | 113.770 € | no en 36 | -30.899 € | -0.27 |
| Bajas 5 % al mes | 133.46 € | 95.834 € | 35 | 15.668 € | 0.16 |
| CAC doble (900 €) | 133.46 € | 160.034 € | no en 36 | -75.304 € | -0.47 |
