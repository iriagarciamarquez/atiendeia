"""Modelo financiero de AtiendeIA: coste por tienda, precio, margen, punto de equilibrio y ROI a tres años.

Reproducible: python finanzas/modelo_financiero.py (desde la raíz del repositorio).
Lee las cifras MEDIDAS de medicion/ y los SUPUESTOS de finanzas/supuestos.json, y escribe:
  - finanzas/resultados.json   (todas las cifras que van a la memoria y al pitch)
  - finanzas/resultados.md     (tablas listas para copiar)
  - finanzas/graficos/*.png    (gráficos de la memoria y las slides)

Regla del enunciado: lo medido sale de medicion/; todo lo demás es ESTIMACIÓN y está en supuestos.json con su motivo.
"""
import json
import math
from pathlib import Path
from statistics import mean

RAIZ = Path(__file__).resolve().parents[1]
MEDICION = RAIZ / "medicion"
FIN = RAIZ / "finanzas"
S = json.loads((FIN / "supuestos.json").read_text(encoding="utf-8"))
V = {k: v["valor"] for k, v in S.items() if isinstance(v, dict) and "valor" in v}


# ---------- 1. Lo MEDIDO: tokens y segundos por tipo de sesión (batería de 20 casos, qwen3:4b-instruct) ----------
def medido_por_tipo():
    casos = json.loads((MEDICION / "prueba_casos.json").read_text(encoding="utf-8"))["casos"]
    grupos = {"correo": (1, 5), "consulta_plataforma": (6, 10), "duda_politica": (11, 17), "fuera_documentacion": (18, 20)}
    tipos = {}
    for nombre, (a, b) in grupos.items():
        c = [x for x in casos if a <= x["n"] <= b]
        tipos[nombre] = {
            "casos_medidos": len(c),
            "entrada": round(mean(x["tokens"]["entrada"] for x in c)),
            "salida": round(mean(x["tokens"]["salida"] for x in c)),
            "cacheados": round(mean(x["tokens"]["cacheados"] for x in c)),
            "segundos_cpu": round(mean(x["segundos"] for x in c), 1),
        }
    return tipos


def consumo_por_tienda(tipos):
    mezcla = V["sesiones_mes_por_tienda"]  # ESTIMACIÓN: cuántas sesiones de cada tipo hace una tienda al mes
    tot = {k: sum(mezcla[t] * tipos[t][k] for t in mezcla) for k in ("entrada", "salida", "cacheados")}
    sesiones = sum(mezcla.values())
    seg_cpu = sum(mezcla[t] * tipos[t]["segundos_cpu"] for t in mezcla)
    seg_gpu = seg_cpu / V["aceleracion_gpu"]
    return {
        "sesiones_mes": sesiones,
        "tokens_entrada_mes": tot["entrada"], "tokens_salida_mes": tot["salida"], "tokens_cacheados_mes": tot["cacheados"],
        "fraccion_cacheada": round(tot["cacheados"] / tot["entrada"], 3),
        "tokens_por_sesion_entrada": round(tot["entrada"] / sesiones), "tokens_por_sesion_salida": round(tot["salida"] / sesiones),
        "horas_gpu_mes": round(seg_gpu / 3600, 2),
    }


# ---------- 2. Capacidad del servidor y coste del modelo ----------
def servidor(consumo):
    horas_utiles = V["horas_servicio_dia"] * V["dias_laborables_mes"] * V["utilizacion_maxima"]
    tiendas_por_servidor = math.floor(horas_utiles / consumo["horas_gpu_mes"])
    return {"horas_utiles_mes": horas_utiles, "tiendas_por_servidor": tiendas_por_servidor,
            "coste_modelo_por_tienda_lleno": round(V["servidor_gpu_eur_mes"] / tiendas_por_servidor, 2)}


def n_servidores(tiendas, cap):
    return max(V["servidores_minimos"], math.ceil(tiendas / cap)) if tiendas or V["servidores_minimos"] else 0


# ---------- 3. Simulación mensual de 36 meses ----------
def simular(v, cap, consumo, meses=36):
    filas, tiendas, caja, minimo = [], 0.0, 0.0, 0.0
    for m in range(1, meses + 1):
        lanzado = m > v["meses_sin_ingresos"]
        k = m - v["meses_sin_ingresos"]  # mes desde el lanzamiento
        altas = min(v["altas_mes_inicial"] + v["altas_incremento_mensual"] * (k - 1), v["altas_mes_maximo"]) if lanzado else 0
        bajas = tiendas * v["churn_mensual"] if lanzado else 0
        tiendas = tiendas + altas - bajas
        ingresos = tiendas * v["precio_eur_mes"]
        servidores = n_servidores(tiendas, cap) if (lanzado or v["servidor_en_preparacion"]) else 0
        c_servidor = servidores * v["servidor_gpu_eur_mes"]
        c_variable = tiendas * (v["soporte_eur_tienda_mes"] + v["precio_eur_mes"] * v["comision_cobro_pct"] + v["comision_cobro_fija_eur"])
        c_cac = altas * v["cac_eur"]
        plantilla = v["personal_eur_mes"] + (v["contratacion_eur_mes"] if m >= v["mes_contratacion"] else 0) \
            + (v["contratacion2_eur_mes"] if m >= v["mes_contratacion2"] else 0)
        c_fijos = plantilla + v["otros_fijos_eur_mes"]
        c_puntual = (v["inversion_puntual_eur"] + (v["coste_construccion_eur"] or 0)) if m == 1 else 0
        flujo = ingresos - c_servidor - c_variable - c_cac - c_fijos - c_puntual
        caja += flujo
        minimo = min(minimo, caja)
        filas.append({"mes": m, "altas": round(altas, 1), "tiendas": round(tiendas, 1), "servidores": servidores,
                      "ingresos": round(ingresos), "servidor": round(c_servidor), "variable": round(c_variable),
                      "cac": round(c_cac), "fijos": round(c_fijos), "puntual": round(c_puntual),
                      "flujo": round(flujo), "caja_acumulada": round(caja)})
    inversion = -minimo
    mes_eq = next((f["mes"] for f in filas if f["flujo"] > 0 and all(g["flujo"] > 0 for g in filas[f["mes"] - 1:])), None)
    mes_recuperacion = next((f["mes"] for f in filas if f["mes"] > 1 and f["caja_acumulada"] >= 0
                             and any(g["caja_acumulada"] < 0 for g in filas[:f["mes"]])), None)
    caja36 = filas[-1]["caja_acumulada"]
    return {"filas": filas, "inversion_necesaria": round(inversion), "mes_equilibrio_operativo": mes_eq,
            "mes_recuperacion": mes_recuperacion, "caja_acumulada_36": caja36,
            "roi_36": round(caja36 / inversion, 2) if inversion else None,
            "tiendas_36": filas[-1]["tiendas"], "ingresos_mes_36": filas[-1]["ingresos"]}


def margen_unitario(v, cap):
    coste_modelo = v["servidor_gpu_eur_mes"] / cap
    variable = v["soporte_eur_tienda_mes"] + v["precio_eur_mes"] * v["comision_cobro_pct"] + v["comision_cobro_fija_eur"]
    margen = v["precio_eur_mes"] - coste_modelo - variable
    return {"precio": v["precio_eur_mes"], "coste_modelo": round(coste_modelo, 2), "otros_variables": round(variable, 2),
            "margen": round(margen, 2), "margen_pct": round(margen / v["precio_eur_mes"], 3)}


def tiendas_equilibrio(v, cap, mes=13):
    """Tiendas necesarias para cubrir los fijos de ese mes (con el servidor como coste por tienda y sin CAC)."""
    m = margen_unitario(v, cap)
    plantilla = v["personal_eur_mes"] + (v["contratacion_eur_mes"] if mes >= v["mes_contratacion"] else 0) \
        + (v["contratacion2_eur_mes"] if mes >= v["mes_contratacion2"] else 0)
    return math.ceil((plantilla + v["otros_fijos_eur_mes"]) / m["margen"])


def main():
    tipos = medido_por_tipo()
    consumo = consumo_por_tienda(tipos)
    srv = servidor(consumo)
    cap = srv["tiendas_por_servidor"]
    base = simular(V, cap, consumo)
    unit = margen_unitario(V, cap)

    escenarios = {}
    for nombre, cambios in S["escenarios"].items():
        v2 = dict(V, **cambios)
        cap2 = servidor(consumo)["tiendas_por_servidor"] if "aceleracion_gpu" not in cambios else \
            math.floor(V["horas_servicio_dia"] * V["dias_laborables_mes"] * V["utilizacion_maxima"] /
                       (consumo["horas_gpu_mes"] * V["aceleracion_gpu"] / cambios["aceleracion_gpu"]))
        r = simular(v2, cap2, consumo)
        escenarios[nombre] = {"cambios": cambios, "margen_unitario": margen_unitario(v2, cap2),
                              **{k: r[k] for k in ("inversion_necesaria", "mes_recuperacion", "caja_acumulada_36", "roi_36", "tiendas_36")}}

    # valor de la tarea de la tienda: horas ahorradas [ESTIMACIÓN]
    mezcla = V["sesiones_mes_por_tienda"]
    horas_ahorradas = (mezcla["correo"] * V["minutos_ahorrados_correo"] + (sum(mezcla.values()) - mezcla["correo"]) * V["minutos_ahorrados_consulta"]) / 60
    coste_hora = V["salario_atencion_eur_anual"] * V["factor_coste_empresa"] / V["horas_anuales"]
    valor = {"horas_ahorradas_mes": round(horas_ahorradas, 1), "coste_hora_empresa": round(coste_hora, 2),
             "ahorro_eur_mes": round(horas_ahorradas * coste_hora), "veces_el_precio": round(horas_ahorradas * coste_hora / V["precio_eur_mes"], 1),
             "precio_por_correo": round(V["precio_eur_mes"] / sum(mezcla.values()), 2)}

    anual = []
    for a in range(3):
        f = base["filas"][a * 12:(a + 1) * 12]
        anual.append({"año": a + 1, "tiendas_fin": f[-1]["tiendas"], "ingresos": sum(x["ingresos"] for x in f),
                      "costes": sum(x["ingresos"] - x["flujo"] for x in f), "resultado": sum(x["flujo"] for x in f),
                      "caja_fin": f[-1]["caja_acumulada"]})

    socio = {"participacion": V["participacion_inversor"], "valoracion_m36": round(base["ingresos_mes_36"] * 12 * V["multiplo_arr"]),
             "valor_participacion_m36": round(base["ingresos_mes_36"] * 12 * V["multiplo_arr"] * V["participacion_inversor"])}
    socio["veces_inversion"] = round(socio["valor_participacion_m36"] / base["inversion_necesaria"], 1)

    res = {"medido_por_tipo": tipos, "consumo_por_tienda": consumo, "servidor": srv, "margen_unitario": unit,
           "tiendas_equilibrio_mes13": tiendas_equilibrio(V, cap, 13), "tiendas_equilibrio_mes25": tiendas_equilibrio(V, cap, 25),
           "valor_para_la_tienda": valor, "anual": anual, "inversor": socio,
           "coste_construccion_eur": V["coste_construccion_eur"],
           **{k: base[k] for k in ("inversion_necesaria", "mes_equilibrio_operativo", "mes_recuperacion", "caja_acumulada_36", "roi_36", "tiendas_36", "ingresos_mes_36")},
           "escenarios": escenarios, "mensual": base["filas"]}
    (FIN / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    escribir_md(res)
    graficos(res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("mensual",)}, ensure_ascii=False, indent=1))


def eur(x):
    return f"{x:,.0f} €".replace(",", ".")


def escribir_md(r):
    L = ["# Resultados del modelo financiero (generado por finanzas/modelo_financiero.py: no editar a mano)", ""]
    L += ["## Consumo medido por tipo de sesión (batería de 20 casos, qwen3:4b-instruct)", "",
          "| Tipo | Casos | Entrada | Salida | Cacheados | Segundos (CPU portátil) |", "|---|---|---|---|---|---|"]
    for t, d in r["medido_por_tipo"].items():
        L.append(f"| {t} | {d['casos_medidos']} | {d['entrada']} | {d['salida']} | {d['cacheados']} | {d['segundos_cpu']} |")
    c = r["consumo_por_tienda"]
    L += ["", f"Tienda tipo [ESTIMACIÓN de la mezcla]: {c['sesiones_mes']} sesiones/mes → {c['tokens_entrada_mes']:,} tokens de entrada, "
          f"{c['tokens_salida_mes']:,} de salida, {c['fraccion_cacheada']:.0%} cacheados, {c['horas_gpu_mes']} h de GPU/mes.".replace(",", "."), ""]
    s, u = r["servidor"], r["margen_unitario"]
    L += [f"Servidor: {s['tiendas_por_servidor']} tiendas por servidor GPU; coste del modelo por tienda con el servidor lleno: {u['coste_modelo']} €/mes.", "",
          f"Margen unitario: precio {u['precio']} € − modelo {u['coste_modelo']} € − otros variables {u['otros_variables']} € = **{u['margen']} € ({u['margen_pct']:.0%})**", "",
          f"Tiendas para cubrir costes fijos: {r['tiendas_equilibrio_mes13']} (año 2) y {r['tiendas_equilibrio_mes25']} (año 3).", "",
          "## Resultado por año", "", "| Año | Tiendas al cierre | Ingresos | Costes | Resultado | Caja acumulada |", "|---|---|---|---|---|---|"]
    for a in r["anual"]:
        L.append(f"| {a['año']} | {a['tiendas_fin']:.0f} | {eur(a['ingresos'])} | {eur(a['costes'])} | {eur(a['resultado'])} | {eur(a['caja_fin'])} |")
    L += ["", f"- Inversión necesaria (caja mínima acumulada): **{eur(r['inversion_necesaria'])}**",
          f"- Primer mes con flujo positivo sostenido: {r['mes_equilibrio_operativo']} · Mes en que se recupera la inversión: {r['mes_recuperacion']}",
          f"- Caja acumulada a 36 meses: {eur(r['caja_acumulada_36'])} · ROI a 3 años: {r['roi_36']:.2f}" if r['roi_36'] is not None else "", "",
          "## Escenarios", "", "| Escenario | Margen unitario | Inversión | Recuperación (mes) | Caja a 36 m | ROI 3 años |", "|---|---|---|---|---|---|"]
    for n, e in r["escenarios"].items():
        L.append(f"| {n} | {e['margen_unitario']['margen']} € | {eur(e['inversion_necesaria'])} | {e['mes_recuperacion'] or 'no en 36'} | {eur(e['caja_acumulada_36'])} | {e['roi_36']} |")
    (FIN / "resultados.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def graficos(r):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = FIN / "graficos"
    out.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#999999", "axes.labelcolor": "#444444", "xtick.color": "#666666", "ytick.color": "#666666",
                         "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.8, "axes.axisbelow": True})
    AZUL, NARANJA, VERDE, GRIS = "#257de0", "#f47230", "#00b894", "#9a9a9a"
    meses = [f["mes"] for f in r["mensual"]]

    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    caja = [f["caja_acumulada"] / 1000 for f in r["mensual"]]
    ax.plot(meses, caja, color=AZUL, lw=2)
    ax.fill_between(meses, caja, 0, where=[c < 0 for c in caja], color=NARANJA, alpha=.15, lw=0)
    ax.axhline(0, color="#555555", lw=1)
    m_min = min(r["mensual"], key=lambda f: f["caja_acumulada"])
    ax.annotate(f"Inversión necesaria\n{eur(r['inversion_necesaria'])} (mes {m_min['mes']})", (m_min["mes"], m_min["caja_acumulada"] / 1000),
                xytext=(m_min["mes"] + 2, m_min["caja_acumulada"] / 1000 * 0.75), arrowprops=dict(arrowstyle="-", color="#666666"), fontsize=9)
    if r["mes_recuperacion"]:
        ax.annotate(f"Recuperada en el mes {r['mes_recuperacion']}", (r["mes_recuperacion"], 0), xytext=(r["mes_recuperacion"] - 9, caja[-1] * 0.45),
                    arrowprops=dict(arrowstyle="-", color="#666666"), fontsize=9)
    ax.set_xlabel("Mes"); ax.set_ylabel("Caja acumulada (miles de €)"); ax.set_xlim(1, 36)
    ax.set_title("Caja acumulada a 36 meses (escenario base)", loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(out / "caja_acumulada.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ing = [f["ingresos"] / 1000 for f in r["mensual"]]
    cos = [(f["ingresos"] - f["flujo"]) / 1000 for f in r["mensual"]]
    ax.plot(meses, ing, color=AZUL, lw=2, label="Ingresos")
    ax.plot(meses, cos, color=NARANJA, lw=2, label="Costes totales")
    ax.text(36.4, ing[-1], "Ingresos", color="#333333", va="center", fontsize=9)
    ax.text(36.4, cos[-1], "Costes", color="#333333", va="center", fontsize=9)
    ax.legend(frameon=False, loc="upper left")
    ax.set_xlabel("Mes"); ax.set_ylabel("Miles de € al mes"); ax.set_xlim(1, 40)
    ax.set_title("Ingresos y costes mensuales", loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(out / "ingresos_costes.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    u = r["margen_unitario"]
    partes = [("Modelo (GPU)", u["coste_modelo"], NARANJA), ("Soporte y cobro", u["otros_variables"], GRIS), ("Margen", u["margen"], VERDE)]
    x = 0
    posiciones = [(2, 0.7), (40, 0.7), (None, 0)]  # etiquetas de los tramos pequeños, encima y separadas
    for (nombre, val, col), (tx, ty) in zip(partes, posiciones):
        ax.barh([0], [val], left=x, color=col, edgecolor="white", linewidth=2, height=.5)
        etiqueta = f"{nombre}: {val:.2f} €".replace(".", ",")
        if tx is None:
            ax.text(x + val / 2, 0, etiqueta + f" ({u['margen_pct']:.0%})", ha="center", va="center", fontsize=10, color="white", fontweight="bold")
        else:
            ax.annotate(etiqueta, (x + val / 2, 0.25), xytext=(tx, ty), fontsize=9, color="#333333",
                        arrowprops=dict(arrowstyle="-", color="#888888", lw=0.8))
        x += val
    ax.set_xlim(0, u["precio"]); ax.set_ylim(-.4, 0.9); ax.set_yticks([]); ax.grid(False)
    ax.set_xlabel(f"€ por tienda y mes (precio {u['precio']} €)")
    ax.set_title("Dónde va cada euro de la suscripción", loc="left", fontsize=11)
    fig.tight_layout(); fig.savefig(out / "margen_unitario.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    main()
