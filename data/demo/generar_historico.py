"""Genera el histórico FICTICIO de Hogaria (junio-noviembre de 2026) para el análisis de incidencias.

Por qué existe: la hoja de demo tiene 5 pedidos, y con 5 filas no se puede analizar nada. Este script crea
seis meses de pedidos e incidencias con una semilla fija (siempre salen las mismas filas).

Los patrones están puestos A PROPÓSITO, para comprobar que el análisis los encuentra (como un test):
  - el Robot aspirador R3 tiene más averías en garantía (6 % frente al 1 % del resto),
  - GLS tiene más retrasos (6 % frente al 1,5-2 % de SEUR y Correos Express),
  - la Cafetera llega dañada más a menudo (2,5 % frente al 0,8 %).
Con los datos reales de una tienda (modo google) nadie conoce los patrones de antemano: eso es lo que el análisis descubre.

Uso: python data/demo/generar_historico.py   → data/demo/sheets/historico_pedidos.csv e historico_incidencias.csv
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEMILLA = 42
CARPETA = Path(__file__).resolve().parent / "sheets"
INICIO, DIAS = date(2026, 6, 1), 183          # 1-6-2026 a 30-11-2026
PEDIDOS_DIA = (8, 18)                          # entre 8 y 18 pedidos al día

PRODUCTOS = {  # nombre: (precio, peso en las ventas)
    "Freidora de aire AirFry 5L": (89.90, 35),
    "Batidora de vaso B1200": (69.90, 25),
    "Cafetera Expresso 20 bar": (129.00, 22),
    "Robot aspirador R3": (249.00, 18),
}
TRANSPORTISTAS = {"SEUR": 45, "Correos Express": 30, "GLS": 25}

# probabilidad de cada tipo de incidencia por pedido
P_DEVOLUCION = {"Freidora de aire AirFry 5L": 0.05}            # resto 0,04
P_GARANTIA = {"Robot aspirador R3": 0.06}                       # resto 0,01
P_RETRASO = {"SEUR": 0.015, "Correos Express": 0.02, "GLS": 0.06}
P_DANADO = {"Cafetera Expresso 20 bar": 0.025}                  # resto 0,008
P_FACTURACION = 0.005

DESCRIPCIONES = {
    "devolución": ["No le convence el producto", "Lo ha comprado más barato en otra tienda", "Regalo repetido"],
    "garantía": ["No carga en la base", "No enciende", "Hace ruido al funcionar", "Deja de funcionar a los pocos minutos"],
    "retraso": ["No ha llegado tras 7 días laborables", "El seguimiento no se actualiza", "Entregado en dirección equivocada"],
    "paquete dañado": ["Caja aplastada y producto golpeado", "Depósito roto al abrir el paquete"],
    "facturación": ["Pide factura a nombre de empresa", "Cobro duplicado"],
}


def main():
    rnd = random.Random(SEMILLA)
    pedidos, incidencias = [], []
    numero = 20001
    for d in range(DIAS):
        dia = INICIO + timedelta(days=d)
        for _ in range(rnd.randint(*PEDIDOS_DIA)):
            producto = rnd.choices(list(PRODUCTOS), weights=[p[1] for p in PRODUCTOS.values()])[0]
            transportista = rnd.choices(list(TRANSPORTISTAS), weights=list(TRANSPORTISTAS.values()))[0]
            pid = f"HG-{numero}"
            numero += 1
            pedidos.append({"pedido": pid, "producto": producto, "importe": f"{PRODUCTOS[producto][0]:.2f}",
                            "fecha_compra": dia.isoformat(), "transportista": transportista})
            probabilidades = {
                "devolución": P_DEVOLUCION.get(producto, 0.04),
                "garantía": P_GARANTIA.get(producto, 0.01),
                "retraso": P_RETRASO[transportista],
                "paquete dañado": P_DANADO.get(producto, 0.008),
                "facturación": P_FACTURACION,
            }
            for tipo, p in probabilidades.items():
                if rnd.random() < p:
                    retraso = rnd.randint(3, 12) if tipo != "garantía" else rnd.randint(20, 150)
                    fecha = min(dia + timedelta(days=retraso), INICIO + timedelta(days=DIAS - 1))
                    incidencias.append({"id": f"H-{len(incidencias) + 1:04d}", "fecha": fecha.isoformat(), "pedido": pid,
                                        "tipo": tipo, "descripcion": rnd.choice(DESCRIPCIONES[tipo]), "estado": "cerrada"})
                    break  # como mucho una incidencia por pedido
    for nombre, filas in (("historico_pedidos.csv", pedidos), ("historico_incidencias.csv", incidencias)):
        with open(CARPETA / nombre, "w", newline="", encoding="utf-8") as f:
            escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
            escritor.writeheader()
            escritor.writerows(filas)
    print(f"{len(pedidos)} pedidos y {len(incidencias)} incidencias ficticias en {CARPETA}")


if __name__ == "__main__":
    main()
