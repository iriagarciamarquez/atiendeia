# Resultados del modelo financiero (generado por finanzas/modelo_financiero.py: no editar a mano)

## Consumo medido por tipo de sesión (batería de 20 casos, qwen3:4b-instruct)

| Tipo | Casos | Entrada | Salida | Cacheados | Segundos (CPU portátil) |
|---|---|---|---|---|---|
| correo | 5 | 16850 | 700 | 14407 | 191.0 |
| consulta_plataforma | 5 | 5043 | 139 | 4888 | 33.8 |
| duda_politica | 7 | 1839 | 227 | 798 | 55.6 |
| fuera_documentacion | 3 | 989 | 19 | 336 | 15.0 |

Tienda tipo [ESTIMACIÓN de la mezcla]: 520 sesiones/mes → 5.762.980 tokens de entrada. 246.980 de salida. 85% cacheados. 2.31 h de GPU/mes.

Servidor: 57 tiendas por servidor GPU; coste del modelo por tienda con el servidor lleno: 4.08 €/mes.

Margen unitario: precio 149 € − modelo 4.08 € − otros variables 12.48 € = **132.44 € (89%)**

Tiendas para cubrir costes fijos: 66 (año 2) y 86 (año 3).

## Resultado por año

| Año | Tiendas al cierre | Ingresos | Costes | Resultado | Caja acumulada |
|---|---|---|---|---|---|
| 1 | 58 | 35.561 € | 111.309 € | -75.748 € | -75.748 € |
| 2 | 181 | 226.538 € | 205.539 € | 20.999 € | -54.749 € |
| 3 | 268 | 412.533 € | 259.263 € | 153.270 € | 98.520 € |

- Inversión necesaria (caja mínima acumulada): **90.186 €**
- Primer mes con flujo positivo sostenido: 18 · Mes en que se recupera la inversión: 30
- Caja acumulada a 36 meses: 98.520 € · ROI a 3 años: 1.09

## Escenarios

| Escenario | Margen unitario | Inversión | Recuperación (mes) | Caja a 36 m | ROI 3 años |
|---|---|---|---|---|---|
| Base | 132.44 € | 90.186 € | 30 | 98.520 € | 1.09 |
| Servidor GPU +50 % | 130.4 € | 92.858 € | 31 | 86.789 € | 0.93 |
| GPU solo ×4 (no ×8) | 128.22 € | 93.206 € | 31 | 79.471 € | 0.85 |
| Precio −20 % (119 €) | 102.89 € | 114.894 € | no en 36 | -35.274 € | -0.31 |
| Bajas 5 % al mes | 132.44 € | 96.261 € | 35 | 11.757 € | 0.12 |
| CAC doble (900 €) | 132.44 € | 161.157 € | no en 36 | -79.680 € | -0.49 |
