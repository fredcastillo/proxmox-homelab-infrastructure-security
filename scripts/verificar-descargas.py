"""Contrasta las descargas web con la muestra sintética de ensayar-documentos.py."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from docx import Document
from pypdf import PdfReader

p = ArgumentParser(description=__doc__)
p.add_argument("muestras", type=Path)
p.add_argument("--pdf", type=Path)
p.add_argument("--docx", type=Path)
a = p.parse_args()
if not a.docx and not a.pdf:
    p.error("Indica al menos una descarga con --docx o --pdf")


def confirm(result, message):
    if not result:
        raise ValueError(message)


def show(file):
    print(file.suffix, file.stat().st_size, "bytes", sha256(file.read_bytes()).hexdigest())


def content(file):
    with ZipFile(file) as z:
        confirm(z.testzip() is None, "DOCX dañado")
    doc = Document(file)
    tables = [[[c.text for c in row.cells] for row in table.rows] for table in doc.tables]
    pars = [par.text for par in doc.paragraphs if par.text.strip()]
    bold = [run.text for par in doc.paragraphs for run in par.runs if run.bold]
    return " ".join(pars).split(), tables, len(pars), " ".join(bold)


if a.pdf:
    before = PdfReader(a.muestras / "Resultado-paginas.pdf")
    after = PdfReader(a.pdf)
    confirm(len(before.pages) == len(after.pages) == 2, "Revisar paginación")
    for n, page in enumerate(after.pages, 1):
        text = page.extract_text()
        confirm(f"PÁGINA {n}" in text and "Niño, información y pingüino." in text, "Acentos o título")
        confirm(text.split() == before.pages[n-1].extract_text().split(), f"Texto página {n}")
        print("Página", n, "correcta.", len(text.split()), "palabras en orden.")
    show(a.pdf)
if a.docx:
    ref = content(a.muestras / "Ensayo-paginas.docx")
    doc = content(a.docx)
    confirm(ref[0] == doc[0], "Texto del documento")
    confirm(ref[1] == doc[1] and len(doc[1]) == 2, "Contenido de las tablas")
    confirm(all(f"PÁGINA {n}" in doc[3] for n in (1, 2)), "Negrita de los títulos")
    print("Texto y dos tablas correctos. Párrafos con contenido", ref[2], "->", doc[2])
    show(a.docx)
