"""Convierte memoria/memoria.md en memoria/memoria.html con el formato de entrega (A4).

Uso (desde la raíz):  python memoria/construir.py
Después: abrir memoria/memoria.html en Chrome o Edge → Imprimir → Guardar como PDF → memoria.pdf
(márgenes «Predeterminados», activar «Gráficos de fondo»). Necesita: pip install markdown
"""
from pathlib import Path

import markdown

AQUI = Path(__file__).resolve().parent
CSS = """
@page { size: A4; margin: 17mm 17mm 18mm 17mm; }
:root { --tinta:#1d2433; --suave:#5b6478; --linea:#d9dde6; --acento:#2457c5; }
body { font-family: "Source Sans 3", "Segoe UI", Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.42;
       color: var(--tinta); background: #fff; margin: 0; }
h1 { font-size: 26pt; margin: 0 0 2mm; color: var(--acento); letter-spacing: -.5px; }
h1 + h2 { font-size: 13pt; border: 0; margin: 0 0 3mm; color: var(--tinta); font-weight: 600; break-before: avoid; }
h2 { font-size: 14pt; margin: 6mm 0 2mm; padding-bottom: 1mm; border-bottom: 2px solid var(--acento); break-after: avoid; }
h3 { font-size: 11pt; margin: 4mm 0 1.5mm; color: var(--acento); break-after: avoid; }
p { margin: 0 0 2.2mm; text-align: justify; hyphens: auto; }
table { width: 100%; border-collapse: collapse; margin: 1.5mm 0 3mm; font-size: 8.6pt; break-inside: avoid; }
th { background: #eef2fa; text-align: left; font-weight: 600; }
th, td { border: 1px solid var(--linea); padding: 1.1mm 1.6mm; vertical-align: top; }
code { font-family: Consolas, "DejaVu Sans Mono", monospace; font-size: 8.3pt; background: #f3f4f7; padding: 0 .6mm; border-radius: 2px; }
img { display: block; margin: 2mm auto 3mm; max-width: 100%; }
img[alt^="Arquitectura"] { width: 100%; }
img[alt^="Caja"] { width: 82%; } img[alt^="Dónde"] { width: 78%; }
ul { margin: 0 0 2mm; padding-left: 5mm; }
strong { font-weight: 650; }
.portada-nota { font-size: 9pt; color: var(--suave); }
h2#0-declaracion-de-trazabilidad-del-uso-de-ia { margin-top: 4mm; }
h2#3-arquitectura, h2#6-modelo-financiero { break-before: page; }
.capturas { display: grid; grid-template-columns: 52mm 1fr 1fr; gap: 3mm 4mm; align-items: start; }
.capturas figure { margin: 0; break-inside: avoid; }
.capturas img { margin: 0 0 1mm; border: 1px solid var(--linea); border-radius: 1.5mm; width: 100%; height: auto; }
.capturas .alta { grid-row: span 2; }
.capturas .dos { grid-column: span 2; }
.capturas .ancha { grid-column: 1 / -1; } .capturas .ancha img { width: auto; max-height: 74mm; margin: 0 auto 1mm; }
.capturas figcaption { font-size: 8.2pt; color: var(--suave); line-height: 1.28; }
h2#anexo-c-capturas-de-la-app-para-revisar-a-mano { break-before: page; }
"""


def main():
    texto = (AQUI / "memoria.md").read_text(encoding="utf-8")
    cuerpo = markdown.markdown(texto, extensions=["tables", "toc"])
    html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>AtiendeIA · memoria</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>{cuerpo}</body></html>"""
    (AQUI / "memoria.html").write_text(html, encoding="utf-8")
    print("Generado memoria/memoria.html: ábrelo en el navegador e imprímelo como PDF (memoria.pdf).")


if __name__ == "__main__":
    main()
