# Resultados del modelo financiero (generado por finanzas/modelo_financiero.py: no editar a mano)

## Consumo medido por tipo de sesión (batería de 20 casos, qwen3:4b-instruct)

| Tipo | Casos | Entrada | Salida | Cacheados | Segundos (CPU portátil) |
|---|---|---|---|---|---|
| correo | 5 | 18289 | 932 | 16013 | 42.1 |
| consulta_plataforma | 5 | 4543 | 156 | 4390 | 7.6 |
| duda_politica | 7 | 1460 | 219 | 630 | 12.6 |
| fuera_documentacion | 3 | 259 | 15 | 244 | 0.7 |

Tienda tipo [ESTIMACIÓN de la mezcla]: 520 sesiones/mes → 6.092.180 tokens de entrada. 317.400 de salida. 87% cacheados. 1.7 h de GPU/mes.

Servidor: 77 tiendas por servidor GPU; coste del modelo por tienda con el servidor lleno: 3.02 €/mes.

Margen unitario: precio 149 € − modelo 3.02 € − otros variables 12.48 € = **133.5 € (90%)**

Tiendas para cubrir costes fijos: 66 (año 2) y 86 (año 3).

## Resultado por año

| Año | Tiendas al cierre | Ingresos | Costes | Resultado | Caja acumulada |
|---|---|---|---|---|---|
| 1 | 58 | 35.561 € | 111.115 € | -75.554 € | -75.554 € |
| 2 | 181 | 226.538 € | 203.913 € | 22.625 € | -52.929 € |
| 3 | 268 | 412.533 € | 256.245 € | 156.288 € | 103.360 € |

- Inversión necesaria (caja mínima acumulada): **89.760 €**
- Primer mes con flujo positivo sostenido: 18 · Mes en que se recupera la inversión: 30
- Caja acumulada a 36 meses: 103.360 € · ROI a 3 años: 1.15

## Escenarios

| Escenario | Margen unitario | Inversión | Recuperación (mes) | Caja a 36 m | ROI 3 años |
|---|---|---|---|---|---|
| Base | 133.5 € | 89.760 € | 30 | 103.360 € | 1.15 |
| Servidor GPU +50 % | 131.99 € | 92.199 € | 30 | 94.068 € | 1.02 |
| GPU la mitad de rápida (×1,2) | 130.4 € | 91.618 € | 31 | 89.422 € | 0.98 |
| Precio −20 % (119 €) | 103.95 € | 113.770 € | no en 36 | -30.434 € | -0.27 |
| Bajas 5 % al mes | 133.5 € | 95.834 € | 35 | 15.668 € | 0.16 |
| CAC doble (900 €) | 133.5 € | 159.801 € | no en 36 | -74.840 € | -0.47 |
