"""Prueba local de BentoPDF. Recursos verificados y conversión opcional de DOCX por bucle local."""
from argparse import ArgumentParser
from hashlib import sha256
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Address, IPv4Network
from pathlib import Path
from threading import BoundedSemaphore
from time import monotonic
from urllib.parse import quote, unquote, urlsplit
from io import BytesIO
from secrets import token_urlsafe
from shutil import which
from subprocess import DEVNULL, TimeoutExpired, run
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile
import json
import sys
import zlib
import mimetypes
import re

parser = ArgumentParser(description=__doc__)
parser.add_argument("servidor", type=IPv4Address)
parser.add_argument("manifiesto", type=Path)
parser.add_argument("--puerto", type=int, default=18761)
parser.add_argument("--minutos", type=int, default=45)
parser.add_argument("--motor", type=Path, help="Carpeta con los cuatro recursos originales de libreoffice-wasm")
parser.add_argument("--docx", type=Path, help="Directorio de los motores para procesar DOCX en este PC")
parser.add_argument("--abrir-word", action="store_true", help="Abrir Word a PDF en el navegador al iniciar la sesión")
args = parser.parse_args()
if args.abrir_word and not args.docx:
    parser.error("--abrir-word requiere el motor --docx")
if not any(args.servidor in IPv4Network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
    parser.error("Se requiere una IPv4 de la LAN")
if not 1024 <= args.puerto <= 65535 or not 1 <= args.minutos <= 120:
    parser.error("Puerto o duración fuera de rango")
manifest = {}
for item in args.manifiesto.read_text(encoding="utf-8").splitlines():
    match = re.fullmatch(r"([a-f0-9]{64})  \./(.+)", item)
    if not match:
        raise ValueError("Formato del manifiesto")
    digest, name = match.groups()
    if ".." in name.split("/") or name in manifest or "\\" in name or name.startswith("/"):
        raise ValueError("Ruta inválida o duplicada")
    manifest[name] = digest
for need in ["es/word-to-pdf.html", "es/pdf-to-word.html"]:
    if need not in manifest:
        raise ValueError("Falta una herramienta en la lista de recursos")
mime = {".pdf": "application/pdf", ".wasm": "application/wasm", ".mjs": "text/javascript", ".js": "text/javascript",
        ".html": "text/html; charset=utf-8", ".css": "text/css", ".json":"application/json",
        ".woff2": "font/woff2", ".svg": "image/svg+xml", ".webmanifest":"application/manifest+json",
        ".data": "application/octet-stream", ".bin":"application/octet-stream", ".map":"application/json"}
limit = BoundedSemaphore(6)
host = f"127.0.0.1:{args.puerto}"
max_bytes = 180 * 1024 * 1024
local = {}
if args.motor:
    folder = args.motor.resolve(strict=True)
    for file in ("soffice.js", "soffice.worker.js", "soffice.data.gz", "soffice.wasm.gz"):
        key = "libreoffice-wasm/" + file
        candidate = folder / file
        if (key not in manifest or candidate.is_symlink() or not candidate.is_file()
                or candidate.resolve().parent != folder or candidate.stat().st_size > max_bytes):
            parser.error("Falta un recurso válido del motor: " + file)
        data = candidate.read_bytes()
        if sha256(data).hexdigest() != manifest[key]:
            parser.error("La huella no coincide: " + file)
        local[key] = data
    print("LibreOffice preparado. Cuatro recursos verificados.", flush=True)


# Adaptador para la interfaz española del paquete verificado de BentoPDF 2.8.12.
# El archivo distribuido en el servidor de la LAN permanece intacto.
word_asset = "assets/word-to-pdf-vDZ-T7Hh.js"
asset_hash = "ad10f999aac53443834ac2397d17652b29a08180ef6b4e27320e70facb8aa7f6"
slot = BoundedSemaphore(1)
if args.docx:
    args.docx = args.docx.resolve(strict=True)
    node = which("node.exe" if sys.platform == "win32" else "node")
    converter = Path(__file__).resolve().with_name("convertir.cjs")
    library = args.docx / "node_modules/@matbee/libreoffice-converter"
    if (manifest.get(word_asset) != asset_hash or not node or not converter.is_file()
            or not (library / "wasm/loader.cjs").is_file()
            or json.loads((library / "package.json").read_text(encoding="utf-8"))["version"] != "2.6.0"):
        parser.error("Revisa el paquete de BentoPDF, Node y el motor local de LibreOffice")
    token = token_urlsafe(32)
    print("DOCX local disponible desde el botón Convertir a PDF. Solo documentos de confianza.", flush=True)


def valid_docx(raw):
    try:
        with ZipFile(BytesIO(raw)) as archive:
            files = archive.infolist()
            if len(files) > 1800 or sum(f.file_size for f in files) > 100 * 1024 * 1024:
                return False
            if len({f.filename for f in files}) != len(files):
                return False
            if not {"word/document.xml", "[Content_Types].xml"}.issubset(archive.namelist()):
                return False
            for f in files:
                path = f.filename.lower()
                if (f.flag_bits & 1 or f.compress_type not in (ZIP_DEFLATED, ZIP_STORED)
                        or path.startswith("/") or "\\" in path or ".." in path.split("/")
                        or path.endswith("vbaproject.bin") or path.startswith(("word/activex/", "word/embeddings/"))):
                    return False
                if path.endswith(".rels"):
                    if f.file_size > 2 * 1024 * 1024:
                        return False
                    relationships = archive.read(f)
                    if b"<!DOCTYPE" in relationships.upper():
                        return False
                    for item in ET.fromstring(relationships):
                        if (item.get("TargetMode", "").lower() == "external"
                                and not item.get("Type", "").endswith("/hyperlink")):
                            return False
            return archive.testzip() is None
    except (BadZipFile, ET.ParseError, RuntimeError, ValueError, OSError, zlib.error, EOFError):
        return False


def adapt_word(data):
    # El módulo original ya pasó la verificación SHA-256. Solo se cambia el motor
    # de lotes DOCX. La selección, las descargas y los avisos pertenecen a BentoPDF.
    entry = b"let t=l();"
    if data.count(entry) != 1:
        raise ValueError("Cambió el módulo de Word a PDF")
    script = r"""
function convertirEnElEquipo() {
    let progress;
    return {
        async initialize(callback) { progress = callback; },
        async convertToPdf(file) {
            if (file.size > 20*1024*1024) throw Error("El máximo local es 20 MiB por DOCX.");
            const started = Date.now();
            const show = () => progress({message: "Convirtiendo DOCX en este PC · " +
                Math.round((Date.now()-started)/1000) + " s", percent: undefined});
            show();
            const timer = setInterval(show, 3000);
            try {
                const result = await fetch("/_local/docx-a-pdf", {
                    method: "POST", mode: "same-origin", redirect: "error", credentials: "omit",
                    headers: {"Content-Type":"application/octet-stream","X-Conversion":"%TOKEN%"},
                    body: file, signal: AbortSignal.timeout(650000)
                });
                if (result.status === 409) throw Error("Hay otra conversión en curso. Espera a que termine.");
                if (result.status === 422) throw Error("Revisa el DOCX. Usa un documento sin macros, objetos incrustados ni recursos externos.");
                if (result.status === 403) throw Error("Actualiza la pestaña después de iniciar una nueva sesión local.");
                if (!result.ok) throw Error("El motor local no pudo procesar el documento. Revisa el archivo original.");
                const pdf = await result.blob();
                if (await pdf.slice(0,5).text() !== "%PDF-") throw Error("Respuesta PDF no válida.");
                return new Blob([pdf], {type:"application/pdf"});
            } finally { clearInterval(timer); }
        }
    };
}
"""
    route = b"let t=a.files.every(f=>/\\.docx$/i.test(f.name))?convertirEnElEquipo():l();"
    return data.replace(entry, route) + script.replace("%TOKEN%", token).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    timeout = 15

    def log_message(self, *unused):
        pass

    def do_POST(self):
        if not args.docx or self.path != "/_local/docx-a-pdf":
            return self.send_error(404)
        expected = "http://" + host
        referer = self.headers.get("Referer", "")
        if (self.headers.get_all("Host") != [host] or self.headers.get_all("Origin") != [expected]
                or self.headers.get("Sec-Fetch-Site") != "same-origin"
                or self.headers.get("X-Conversion") != token
                or self.headers.get("Content-Type") != "application/octet-stream"
                or referer and not referer.startswith(expected + "/es/word-to-pdf")):
            return self.send_error(403)
        lengths = self.headers.get_all("Content-Length") or []
        if (len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,9}", lengths[0])
                or self.headers.get("Transfer-Encoding") is not None):
            return self.send_error(400)
        size = int(lengths[0])
        if not 1 <= size <= 20 * 1024 * 1024:
            return self.send_error(413)
        if not slot.acquire(blocking=False):
            return self.send_error(409)
        try:
            raw = self.rfile.read(size)
            if len(raw) != size or not valid_docx(raw):
                return self.send_error(422)
            with TemporaryDirectory(prefix="documento-") as tmp:
                doc = Path(tmp, "entrada.docx")
                doc.write_bytes(raw)
                # El proceso Node limita su propio conversor y nunca usa nombres del cliente.
                options = dict(cwd=args.docx, shell=False, stdin=DEVNULL,
                               stdout=DEVNULL, stderr=DEVNULL, timeout=635)
                if sys.platform == "win32":
                    options["creationflags"] = 0x08000000
                result = run([node, converter, doc], **options)
                output = Path(tmp, "entrada-exportado.pdf")
                if (result.returncode or not output.is_file() or output.stat().st_size > max_bytes):
                    return self.send_error(502)
                pdf = output.read_bytes()
                if not pdf.startswith(b"%PDF-") or b"%%EOF" not in pdf[-128:]:
                    return self.send_error(502)
            print("Conversión local completada. Se retiraron los temporales.", flush=True)
            self.resource("resultado.pdf", pdf)
        except TimeoutExpired:
            self.send_error(504)
        except (ValueError, OSError):
            self.send_error(500)
        finally:
            slot.release()

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if self.headers.get("Host") != host or self.headers.get("Sec-Fetch-Site") == "cross-site" and self.headers.get("Sec-Fetch-Mode") != "navigate":
            return self.send_error(403)
        try:
            uri = urlsplit(self.path)
            raw = unquote(uri.path, encoding="utf-8", errors="strict")
        except ValueError:
            return self.send_error(400)
        if (uri.scheme or uri.netloc or not raw.startswith("/") or "//" in raw or "\\" in raw or
            any(c in raw.split("/") for c in [".", ".."]) or re.search(r"[\x00-\x1f\x7f]",raw)):
            return self.send_error(400)
        name = raw[1:]
        if name.endswith("/") or not name:
            name += "index.html"
        if name not in manifest and name + ".html" in manifest:
            name += ".html"
        if name not in manifest and name + "/index.html" in manifest:
            name += "/index.html"
        if name not in manifest:
            return self.send_error(404)
        if name in local:
            return self.resource(name, local[name])
        url = "/" + quote(name, safe="/-._~")
        with limit:
            con = HTTPConnection(str(args.servidor), 8081, timeout=60)
            try:
                for attempt in range(2):
                    con.request("GET", url, headers={"Accept-Encoding":"identity", "Connection":"close"})
                    response = con.getresponse()
                    if attempt == 0 and response.status in (301,302,307,308) and name.endswith(".html"):
                        con.close()
                        url = url[:-5]
                        if name.endswith("index.html"):
                            url = url[:-5]
                        continue
                    break
                if response.status != 200:
                    return self.send_error(502)
                payload = response.read(max_bytes + 1)
                if len(payload)>max_bytes or sha256(payload).hexdigest() != manifest[name]:
                    print("Fallo en la verificación de un recurso", flush=True)
                    return self.send_error(502)
            except (OSError, ValueError):
                return self.send_error(502)
            finally:
                con.close()
            if args.docx and name == word_asset:
                payload = adapt_word(payload)
            self.resource(name, payload)

    def resource(self, name, payload):
        # El cargador de la aplicación detecta y descomprime el gzip.
        if name.endswith(".gz"):
            kind = "application/octet-stream"
        else:
            kind = mime.get(Path(name).suffix.lower()) or mimetypes.guess_type(name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "credentialless")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if self.command in ("GET", "POST"):
            try:
                self.wfile.write(payload)
            except OSError:
                pass


class LocalServer(ThreadingHTTPServer):
    # Deja finalizar la conversión en curso si vence la sesión.
    daemon_threads = False


with LocalServer(("127.0.0.1", args.puerto), Handler) as httpd:
    httpd.timeout = 1
    print("BentoPDF en el mismo PC. Recursos verificados", len(manifest), flush=True)
    print(f"http://{host}/es/word-to-pdf", flush=True)
    print(f"http://{host}/es/pdf-to-word", flush=True)
    if args.abrir_word:
        import webbrowser
        try:
            opened = webbrowser.open_new_tab(f"http://{host}/es/word-to-pdf")
        except (OSError, webbrowser.Error):
            opened = False
        if not opened:
            print("Abre en el navegador el enlace de Word a PDF que aparece arriba.", flush=True)
    deadline = monotonic() + 60 * args.minutos
    try:
        while monotonic() < deadline:
            httpd.handle_request()
    except KeyboardInterrupt:
        pass
