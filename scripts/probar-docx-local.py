"""Controles negativos del adaptador de Word. No envía documentos reales."""
from argparse import ArgumentParser
from http.client import HTTPConnection
from io import BytesIO
import re
from zipfile import ZipFile

p = ArgumentParser(description=__doc__)
p.add_argument("--puerto", type=int, default=18761)
args = p.parse_args()
host = f"127.0.0.1:{args.puerto}"
origin = "http://" + host
path = "/_local/docx-a-pdf"


def request(method, url, expected, headers=None, payload=None):
    c = HTTPConnection("127.0.0.1", args.puerto, timeout=80)
    try:
        c.request(method, url, headers=headers or {}, body=payload)
        r = c.getresponse()
        if r.status != expected:
            raise ValueError(f"{url} devolvió {r.status} en lugar de {expected}")
        return r.read()
    finally:
        c.close()


script = request("GET", "/assets/word-to-pdf-vDZ-T7Hh.js", 200)
token = re.search(rb'"X-Conversion":"([A-Za-z0-9_-]{40,50})"', script)
if not token:
    raise SystemExit("Inicia la sesión con --docx")
h = {"Host": host, "Origin": origin, "Sec-Fetch-Site": "same-origin",
     "X-Conversion": token.group(1).decode(), "Content-Type": "application/octet-stream"}
cases = [
    ("Origen ajeno", {"Origin": "https://example.invalid"}, 403),
    ("Dominio ajeno", {"Host": "example.invalid"}, 403),
    ("Sitio cruzado", {"Sec-Fetch-Site": "cross-site"}, 403),
    ("Sesión inválida", {"X-Conversion": "invalida"}, 403),
    ("Tipo no permitido", {"Content-Type": "text/plain"}, 403),
    ("Límite de 20 MiB", {"Content-Length": "20971521"}, 413),
]
for label, change, code in cases:
    request("POST", path, code, h | change, b"x")
    print(label, code)
request("POST", "/_local/otra-ruta", 404, h, b"x")
print("Ruta inexistente 404")
request("POST", path, 422, h, b"No es un archivo de Word")
print("Formato no válido 422")
with BytesIO() as buf:
    with ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", "<document/>")
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/vbaProject.bin", "marcador inerte")
    request("POST", path, 422, h, buf.getvalue())
print("Marcador de macros 422")
