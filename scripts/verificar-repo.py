"""Comprueba la estructura del repositorio sin red ni dependencias adicionales."""
from pathlib import Path
from hashlib import sha256
import re
import struct
from xml.etree import ElementTree
from zlib import crc32

root = Path(__file__).resolve().parents[1]
paths = [root / x for x in (".gitattributes", ".gitignore", "README.md", "README-EN.md", "SECURITY.md", "CHANGELOG.md", "index.html")]
for folder in ("docs", "images", "tests", "scripts"):
    paths += [p for p in (root / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def check_png(data, name):
    check(data[:8] == b"\x89PNG\r\n\x1a\n", name)
    start, sections = 8, []
    while start < len(data):
        length = struct.unpack_from(">I", data, start)[0]
        end = start + 8 + length
        tag = data[start + 4:start + 8]
        sections.append(tag)
        check(crc32(data[start + 4:end]) == struct.unpack_from(">I", data, end)[0], name)
        check(tag not in (b"eXIf", b"tEXt", b"iTXt", b"zTXt"), name)
        start = end + 4
    check(sections[0] == b"IHDR" and b"IDAT" in sections and sections[-1] == b"IEND", name)
    w, h = struct.unpack_from(">II", data, 16)
    if name == "images/capturas/nube-estrecha.png":
        check(w == 440 and h == 920, name)
    elif name.startswith("images/capturas/"):
        check(w >= 960 and h >= 650, name)
    else:
        check(w >= 800 and h >= 1000, name)


links = 0
for path in paths:
    rel = path.relative_to(root).as_posix()
    check(path.resolve().is_relative_to(root) and not path.is_symlink(), rel)
    check(path.name in (".gitignore", ".gitattributes", "requirements.txt", "bentopdf-2.8.12.sha256", "portada.gif", "index.html")
          or path.suffix in (".md", ".svg", ".png", ".ps1", ".cjs", ".sh", ".py"), rel)
    data = path.read_bytes()
    if path.suffix == ".png":
        check_png(data, rel)
        continue
    if path.suffix == ".gif":
        check(rel == "images/portada.gif" and data.startswith(b"GIF89a") and data.endswith(b";"), rel)
        check(struct.unpack_from("<HH", data, 6) == (1440, 420) and data.count(b"\x21\xf9\x04") > 1, rel)
        continue
    if path.suffix == ".sha256":
        check(sha256(data).hexdigest() == "08ad97ffd9a582596353adf534a5fe0bb95aa8ee70d94a051e8dbc8c071a7f55", rel)
        check(len(set(data.splitlines())) == 14141, rel)
    txt = data.decode("utf-8")
    if path.suffix == ".html":
        check("<script" not in txt.lower() and "Content-Security-Policy" in txt, rel)
        ids = re.findall(r'\bid="([^"]+)"', txt)
        check(len(ids) == len(set(ids)), "Identificador duplicado")
        for link in re.findall(r'(?:src|href)="([^"]+)"', txt):
            if link.startswith("#"):
                check(link[1:] in ids, link)
            else:
                target = (root / link).resolve()
                check(target.is_relative_to(root) and target.is_file(), link)
            links += 1
    if path.suffix == ".py":
        compile(txt, rel, "exec")
    if path.suffix == ".sh":
        check(b"\r" not in data, "Usar LF en " + rel)
    if path.suffix == ".svg":
        svg = ElementTree.fromstring(data)
        check(svg.tag.endswith("}svg") and "viewBox" in svg.attrib, rel)
        for node in svg.iter():
            check(not node.tag.endswith(("}script", "}foreignObject")), rel)
            check(not any(k.lower().startswith("on") or k.endswith("href") for k in node.attrib), rel)
    if path.suffix == ".md":
        check(txt.count("```") % 2 == 0, "Bloque abierto en " + rel)
        for url in re.findall(r'\]\(([^)]+)\)|<img\s+src="([^"]+)"', txt):
            ref = "".join(url).split("#", 1)[0]
            if not ref or ref.startswith("https://"):
                continue
            target = (path.parent / ref).resolve()
            check(target.is_relative_to(root) and target.exists(), rel + " -> " + ref)
            links += 1
    # Las constantes de redes completas de RFC 1918 no identifican una estación.
    scan = txt
    if path.suffix == ".py":
        for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"):
            scan = scan.replace(f'"{block}"', '"RFC1918"')
    for pattern in [r"(?<![\d.])(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b",
                    r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"(?i)\b[A-Z]:[\\/](?:Users|Homelab)[\\/]",
                    r"\b[a-z0-9-]+\.tail[a-z0-9]+\.ts\.net\b"]:
        check(not re.search(pattern, scan), "Revisar datos privados en " + rel)

proof = (root / "tests" / "README.md").read_text(encoding="utf-8")
sample = (b"Prueba de integridad en la red local. " * 30)[:892]
check(sha256(sample).hexdigest() in proof, "La huella de PairDrop no coincide")
check(len(re.findall(r"^## \d+\. ", (root / "docs" / "servicios.md").read_text(encoding="utf-8"), re.M)) == 10,
      "Revisar las diez secciones de la guía")
png = [p for p in paths if p.suffix == ".png"]
shots = [p for p in png if p.parent == root / "images/capturas"]
check(len(png) == 3 + len(shots) and len(shots) >= 46, "Revisar imágenes históricas y capturas")
gallery = (root / "tests" / "galeria.md").read_text(encoding="utf-8")
seen = set()
for screenshot in shots:
    digest = sha256(screenshot.read_bytes()).hexdigest()
    check(digest not in seen, "Captura repetida " + screenshot.name)
    seen.add(digest)
    check(f"../images/capturas/{screenshot.name}" in gallery and digest in gallery, screenshot.name)
check({p.stem for p in paths if p.suffix == ".svg"} == {"acceso", "memoria", "arquitectura", "capacidad"},
      "Revisar los diagramas de plataforma")
showcase = (root / "index.html").read_text(encoding="utf-8")
check(all("images/capturas/" + p.name in showcase for p in shots), "Faltan capturas en el recorrido visual")
print(f"OK. {len(paths)} archivos, {links} enlaces internos, {len(png)+5} imágenes, "
      f"{len(shots)} capturas con huella y diez servicios.")
