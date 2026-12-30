# Herramientas y pruebas reproducibles

[Inicio](../README.md) · [Despliegue](../docs/despliegue.md) · [Resultados](../tests/README.md) · [Uso diario](../docs/servicios.md)

Todos los ejemplos parten de la raíz de la carpeta extraída. Quien solo quiera consultar el proyecto puede abrir `index.html`. Las utilidades que interactúan con servicios requieren un laboratorio propio y autorización sobre sus datos.

| Script | Dónde se ejecuta | Qué hace y qué cambia |
|---|---|---|
| [verificar-repo.py](verificar-repo.py) | Python 3.12+ | Revisa estructura, sintaxis, enlaces y evidencias sin red |
| [estado-nodo.sh](estado-nodo.sh) | Shell de Proxmox | Muestra plataforma, RAM y ocupación del pool sin enumerar direcciones ni números de serie |
| [comprobar-nube.ps1](comprobar-nube.ps1) | Windows con Tailscale y curl | Consulta el nombre privado, verifica el destino y compara 14 respuestas. No pide contraseña |
| [comprobar-pairdrop.py](comprobar-pairdrop.py) | Estación con acceso a la LAN | Abre dos participantes efímeros y verifica la muestra. Tiene modos de sala e inactividad |
| [bento-local.py](bento-local.py) | Estación con Python y acceso al portal | Abre una sesión HTTP en bucle local. El procesamiento de DOCX se activa mediante `--docx` |
| [probar-docx-local.py](probar-docx-local.py) | Segunda consola de la estación | Envía al adaptador solicitudes sintéticas que deben ser rechazadas |
| [convertir.cjs](convertir.cjs) | Node.js en la carpeta de motores | Convierte una muestra o realiza el recorrido de prueba con archivos locales |
| [convertir-local.ps1](convertir-local.ps1) | Windows con Node.js | Permite seleccionar un documento y guarda un archivo nuevo junto al original |
| [ensayar-documentos.py](ensayar-documentos.py) | Python y Node.js | Crea una muestra de dos páginas en `salida/` y comprueba el resultado de cada conversión |
| [verificar-descargas.py](verificar-descargas.py) | Python con pypdf y python-docx | Compara las descargas con la muestra original |
| [ensayar-cv.sh](ensayar-cv.sh) | Linux con Docker e imagen ya disponible | Renderiza un perfil ficticio en una instancia temporal. Puede solicitar fuentes por HTTPS |
| [ensayar-cv-api.sh](ensayar-cv-api.sh) | Linux con Bash, OpenSSL y Docker | Crea una instancia, base y caché efímeras, verifica la API y retira esos recursos |

## 1 · Comprobar el paquete

```powershell
python.exe -I -X utf8 .\scripts\verificar-repo.py
```

En el nodo, tras leer el script y copiarlo por un canal de administración autorizado, se puede obtener un resumen con `bash scripts/estado-nodo.sh`. Las cifras corresponden al momento de la consulta.

## 2 · Preparar la estación

La [matriz de pruebas](../tests/README.md) contiene los resultados y las versiones de la estación. Asegúrate de que `python.exe`, `node.exe` y `npm.cmd` están disponibles donde ejecutes las conversiones. Desde una carpeta extraída limpia, prepara un entorno virtual y los motores locales.

```powershell
python.exe -m venv .venv
$Python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $Python -m pip install -r .\scripts\requirements.txt
npm.cmd install --no-save --no-package-lock '@matbee/libreoffice-converter@2.6.0' '@bentopdf/pymupdf-wasm@0.11.16'
$Motores = (Get-Location).Path
& $Python -I -X utf8 .\scripts\ensayar-documentos.py
```

Conserva la ruta de la carpeta que imprime el ensayo. Los motores se buscan desde el directorio de trabajo. La instalación necesita acceso a los registros de paquetes. Las versiones principales están fijadas, las dependencias transitivas de npm pueden variar.

## 3 · Utilizar Word a PDF desde BentoPDF 2.8.12

El laboratorio sirve la aplicación en el puerto 8081. La [lista de referencia](bentopdf-2.8.12.sha256) contiene los 14.141 nombres relativos y huellas de sus recursos estáticos. Compara su procedencia con la imagen que instalaste. Si difiere, sigue la [extracción desde el contenedor de confianza](../tests/segunda-ronda.md) y revisa los cambios antes de seguir. El adaptador DOCX verifica también la versión del módulo de Word. Una versión distinta puede requerir ajustar el código.

Ejecuta el bloque una sola vez desde la raíz. Crea una carpeta nueva para los cuatro recursos de LibreOffice. Cada recurso se descarga por la LAN y se valida al iniciar el servidor local.

```powershell
$ErrorActionPreference = 'Stop'
$Servidor = Read-Host 'IPv4 privada del CT de herramientas'
$Manifiesto = (Resolve-Path .\scripts\bentopdf-2.8.12.sha256).Path
$Motor = (New-Item -ItemType Directory -Path .\motor-verificado).FullName
foreach ($f in 'soffice.js','soffice.worker.js','soffice.wasm.gz','soffice.data.gz') {
    $url = "http://${Servidor}:8081/libreoffice-wasm/$f"
    curl.exe -q -fsS --noproxy '*' --max-time 480 -o (Join-Path $Motor $f) $url
    if ($LASTEXITCODE) { throw "Error al obtener $f" }
}
```

Para cada sesión, ejecuta este bloque. Abre la dirección de Word a PDF que aparece en pantalla, selecciona un DOCX de confianza de hasta 20 MiB y pulsa **Convertir a PDF**. Añade `--abrir-word` al comando si quieres que se abra automáticamente la pestaña. Deja esa consola abierta y usa Ctrl+C para terminar.

```powershell
$Servidor = Read-Host 'IPv4 privada del CT de herramientas'
$Manifiesto = (Resolve-Path .\scripts\bentopdf-2.8.12.sha256).Path
$Motor = (Resolve-Path .\motor-verificado).Path
$Motores = (Get-Location).Path
python.exe -I -X utf8 .\scripts\bento-local.py $Servidor $Manifiesto --motor $Motor --docx $Motores
```

En una segunda consola y con el motor libre, usa la carpeta de muestras del paso 2 y el PDF obtenido al convertir `Ensayo-paginas.docx`.

```powershell
$Python = (Resolve-Path .\.venv\Scripts\python.exe).Path
$Muestras = Read-Host 'Carpeta que imprimió ensayar-documentos.py'
$PdfDescargado = Read-Host 'Ruta completa del PDF descargado'
& $Python -I -X utf8 .\scripts\probar-docx-local.py
& $Python -I -X utf8 .\scripts\verificar-descargas.py $Muestras --pdf $PdfDescargado
```

Los límites del puente y las salidas de referencia se explican en el [informe del navegador](../tests/quinta-ronda.md). Para un documento confidencial deben revisarse también las dependencias y los destinos que pudiera consultar cada función.

## 4 · Pruebas de red y editor

- **Nube y PairDrop.** Sigue la [matriz y los comandos](../tests/README.md). El ensayo automático de PairDrop usa señalización del servidor y datos de bucle local. El propio informe separa ese ensayo de la transferencia manual.
- **Editor.** El ensayo [por API](../tests/tercera-ronda.md) exige las imágenes locales fijadas en el script y memoria disponible. Lee las precondiciones antes de ejecutar `bash scripts/ensayar-cv-api.sh --ensayo-aislado`. El ensayo crea recursos nuevos y usa datos sintéticos.

Mantén las salidas, entornos virtuales, motores descargados e inventarios privados fuera de los archivos publicados.
