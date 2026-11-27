"""Análisis de datos dentro del producto: ¿qué producto o qué transportista provoca más incidencias?

- El dato: la hoja de pedidos y la de incidencias de la tienda (en modo demo, el histórico ficticio de seis meses
  data/demo/sheets/historico_*.csv; en modo google, las pestañas Pedidos e Incidencias reales).
- El método: tasa de incidencias de cada tipo por producto y por transportista (incidencias / pedidos), con su
  intervalo de confianza del 95 % (Wilson) y una prueba de dos proporciones (z) contra el resto de pedidos.
  Solo se señala un problema si la diferencia es estadísticamente significativa (p < 0,05) y hay al menos 10 casos.
- La decisión que cambia: a quién reclamar (fabricante, transportista o embalaje) y cuántas incidencias al mes se
  evitarían si la tasa del grupo señalado bajara a la del resto.

No usa el modelo de lenguaje: son cuentas, y las cuentas se hacen con código (igual que hueco_libre).
Solo trabaja con datos agregados: no saca nombres ni correos de clientes.
Uso: python analisis.py   → imprime el informe y guarda medicion/analisis_incidencias.json
"""
import csv
import json
import math
from collections import Counter

from config import DEMO, MODO_PLATAFORMAS, RAIZ, SHEET_ID

MIN_CASOS = 10
ALFA = 0.05
# qué dimensión explica cada tipo de incidencia y a quién se le reclama
DIMENSION = {"garantía": "producto", "devolución": "producto", "paquete dañado": "producto", "retraso": "transportista"}
ACCION = {
    "garantía": "reclamar al fabricante una revisión del lote y añadir a la ficha y a las políticas cómo resolver la avería más repetida",
    "devolución": "revisar la ficha del producto (fotos, medidas, expectativas): muchas devoluciones por desistimiento son de expectativas",
    "paquete dañado": "cambiar el embalaje de este producto o reclamar al transportista los daños",
    "retraso": "renegociar el nivel de servicio con este transportista o pasar parte de sus envíos al de mejor tasa",
}


def _leer():
    if MODO_PLATAFORMAS == "google":
        from google_auth import servicio
        valores = servicio("sheets", "v4").spreadsheets().values()

        def pestana(nombre):
            datos = valores.get(spreadsheetId=SHEET_ID, range=f"{nombre}!A:J").execute().get("values", [])
            return [dict(zip(datos[0], fila + [""] * (len(datos[0]) - len(fila)))) for fila in datos[1:]] if datos else []
        return pestana("Pedidos"), pestana("Incidencias"), "Google Sheets (pestañas Pedidos e Incidencias)"
    carpeta = DEMO / "sheets"
    filas = []
    for nombre in ("historico_pedidos.csv", "historico_incidencias.csv"):
        with open(carpeta / nombre, newline="", encoding="utf-8") as f:
            filas.append(list(csv.DictReader(f)))
    return filas[0], filas[1], "histórico ficticio de Hogaria, junio-noviembre de 2026 (data/demo/sheets/historico_*.csv)"


def wilson(k, n, z=1.96):
    """Intervalo de confianza del 95 % para una proporción k/n (mejor que p ± 1,96·√(p(1-p)/n) con tasas pequeñas)."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centro - margen), min(1.0, centro + margen)


def p_valor(k1, n1, k2, n2):
    """Prueba z de dos proporciones (bilateral): ¿la diferencia entre k1/n1 y k2/n2 puede ser casualidad?"""
    if min(n1, n2) == 0:
        return 1.0
    p = (k1 + k2) / (n1 + n2)
    error = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if error == 0:
        return 1.0
    z = (k1 / n1 - k2 / n2) / error
    return math.erfc(abs(z) / math.sqrt(2))


def analizar():
    pedidos, incidencias, fuente = _leer()
    por_pedido = {p["pedido"]: p for p in pedidos}
    incidencias = [i for i in incidencias if i.get("pedido") in por_pedido]
    meses = sorted({p["fecha_compra"][:7] for p in pedidos if p.get("fecha_compra")})
    n_meses = max(1, len(meses))
    resultado = {
        "fuente": fuente, "pedidos": len(pedidos), "incidencias": len(incidencias), "meses": n_meses,
        "tasa_global": round(len(incidencias) / len(pedidos), 4) if pedidos else 0,
        "por_tipo": dict(Counter(i["tipo"] for i in incidencias).most_common()),
        "tablas": {}, "hallazgos": [],
    }
    for tipo, dimension in DIMENSION.items():
        total = Counter(p[dimension] for p in pedidos)
        con = Counter(por_pedido[i["pedido"]][dimension] for i in incidencias if i["tipo"] == tipo)
        k_total, n_total = sum(con.values()), sum(total.values())
        filas = []
        for grupo, n in total.most_common():
            k = con.get(grupo, 0)
            bajo, alto = wilson(k, n)
            k_resto, n_resto = k_total - k, n_total - n
            pv = p_valor(k, n, k_resto, n_resto)
            fila = {"grupo": grupo, "pedidos": n, "incidencias": k, "tasa": round(k / n, 4),
                    "ic95": [round(bajo, 4), round(alto, 4)], "tasa_resto": round(k_resto / n_resto, 4) if n_resto else 0,
                    "p_valor": round(pv, 6)}
            fila["senalado"] = k >= MIN_CASOS and pv < ALFA and fila["tasa"] > fila["tasa_resto"]
            filas.append(fila)
            if fila["senalado"]:
                evitables = (fila["tasa"] - fila["tasa_resto"]) * n / n_meses
                resultado["hallazgos"].append({
                    "tipo": tipo, "dimension": dimension, "grupo": grupo,
                    "tasa": fila["tasa"], "tasa_resto": fila["tasa_resto"], "p_valor": fila["p_valor"],
                    "veces": round(fila["tasa"] / fila["tasa_resto"], 1) if fila["tasa_resto"] else None,
                    "evitables_mes": round(evitables, 1),
                    "decision": ACCION[tipo],
                    "frase": (f"{grupo}: {fila['tasa']:.1%} de pedidos con incidencia de {tipo} "
                              f"(IC95 {bajo:.1%}–{alto:.1%}) frente a {fila['tasa_resto']:.1%} del resto (p = {pv:.2g}). "
                              f"Si bajara a la tasa del resto se evitarían unas {evitables:.1f} incidencias al mes. "
                              f"Decisión: {ACCION[tipo]}."),
                })
        resultado["tablas"][tipo] = {"dimension": dimension, "filas": filas}
    resultado["hallazgos"].sort(key=lambda h: -h["evitables_mes"])
    return resultado


if __name__ == "__main__":
    r = analizar()
    print(f"Fuente: {r['fuente']}")
    print(f"{r['pedidos']} pedidos, {r['incidencias']} incidencias ({r['tasa_global']:.1%}) en {r['meses']} meses")
    print("Por tipo:", r["por_tipo"])
    for tipo, t in r["tablas"].items():
        print(f"\n{tipo} por {t['dimension']}:")
        for f in t["filas"]:
            marca = "  ◄ SEÑALADO" if f["senalado"] else ""
            print(f"  {f['grupo']:<28} {f['incidencias']:>4}/{f['pedidos']:<5} {f['tasa']:6.1%}  IC95 {f['ic95'][0]:.1%}–{f['ic95'][1]:.1%}"
                  f"  resto {f['tasa_resto']:.1%}  p={f['p_valor']:.2g}{marca}")
    print("\nHallazgos y decisiones:")
    for h in r["hallazgos"]:
        print(" -", h["frase"])
    salida = RAIZ / "medicion" / "analisis_incidencias.json"
    salida.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado en {salida}")
