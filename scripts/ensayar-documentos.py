"""Genera dos páginas ficticias y verifica su recorrido DOCX, PDF, DOCX y PDF."""
from pathlib import Path
import subprocess
from tempfile import mkdtemp

from docx import Document
from docx.shared import Pt
from pypdf import PdfReader

if not __debug__:
    raise SystemExit("Ejecuta sin -O para activar las verificaciones")
base = Path.cwd() / "salida"
base.mkdir(exist_ok=True)
out = Path(mkdtemp(prefix="ensayo-", dir=base))
print("Carpeta de la prueba", out, flush=True)
d = Document()
for n in (1, 2):
    if n == 2:
        d.add_page_break()
    title = d.add_paragraph().add_run(f"PÁGINA {n} · Conversión de prueba")
    title.bold = True
    title.font.size = Pt(18)
    d.add_paragraph(f"Niño, información y pingüino. Línea {n}.")
    table = d.add_table(rows=2, cols=2)
    table.style = "Table Grid"
    table.cell(0, 0).text = "Uno"
    table.cell(0, 1).text = "Dos"
    table.cell(1, 0).text = f"Fila {n}"
    table.cell(1, 1).text = f"Muestra {n}"

d.save(out / "Ensayo-paginas.docx")
program = Path(__file__).resolve().with_name("convertir.cjs")
subprocess.run(["node", str(program), str(out)], check=True, timeout=960)
before, after = (PdfReader(out / x) for x in ("Resultado-paginas.pdf", "Vuelta-paginas.pdf"))
assert len(before.pages) == len(after.pages) == 2
for n, (x, y) in enumerate(zip(before.pages, after.pages), start=1):
    for page in (x, y):
        fonts = []
        def visit(text, cm, tm, font, size):
            if font and "PÁGINA" in text:
                fonts.append(str(font.get("/BaseFont", "")))
        txt = " ".join(page.extract_text(visitor_text=visit).split())
        assert f"PÁGINA {n}" in txt and "Niño, información y pingüino." in txt, txt
        assert any("Bold" in f for f in fonts), fonts
    assert x.extract_text().split() == y.extract_text().split()
back = Document(out / "Vuelta-paginas.docx")
def cells(doc):
    return [[[c.text for c in row.cells] for row in t.rows] for t in doc.tables]
assert cells(d) == cells(back)
assert any(r.bold and "PÁGINA" in r.text for p in back.paragraphs for r in p.runs)
print("OK. Dos páginas, acentos, títulos en negrita y tablas verificadas.")
for doc in (d, back):
    print("Párrafos con texto", sum(bool(p.text.strip()) for p in doc.paragraphs))
