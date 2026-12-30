# Pruebas de conversión, currículos y nube

> Seguimiento. La [quinta ronda](quinta-ronda.md) resolvió la descarga desde el navegador con el motor del PC y verificó el recorrido del CV por la interfaz. Aquí se conservan las mediciones anteriores.

[Inicio](../README.md) · [Galería de pruebas](galeria.md) · [Uso de los diez servicios](../docs/servicios.md) · [Ronda anterior](tercera-ronda.md)

## Qué funcionó

| Operación | Resultado | Evidencia |
|---|---|---|
| PDF a Word en BentoPDF | DOCX válido. Conserva el texto, las negritas de ambos títulos y las ocho celdas. Agrupa cuatro párrafos en dos. | [Diálogo de éxito](../images/capturas/pdf-4.png) |
| Word a PDF en el navegador | LibreOffice se inicializó y llegó a procesar el DOCX. Después de diez minutos aún no había descarga. | [Estado observado](../images/capturas/word-en-curso.png) |
| Word a PDF en el PC | El motor local convirtió el DOCX descargado en dos páginas. Se verificaron las palabras por página, acentos y orden. | [Página 1](../images/capturas/local-1.png) · [Página 2](../images/capturas/local-2.png) |
| Reactive Resume | Catálogo con 18 plantillas. En una instancia temporal se guardó el CV y se descargaron cinco formatos. | [Plantillas](../images/capturas/cv-plantillas.png) · [PDF del ensayo](../images/capturas/cv-resultado.png) |
| Nextcloud | Se repitieron los controles de la nube y el acceso HTTPS desde la estación. | [Resultados HTTPS](../images/capturas/nube-rutas.png) |
| OmniTools | El CSV descargado contiene la cabecera `equipo,paginas` y las filas `Taller,2` y `Biblioteca,8`. | [Vista de la conversión](../images/capturas/omni-csv.png) |

## BentoPDF

El PC obtuvo de la propia instalación los cuatro componentes de LibreOffice. Se verificaron contra el manifiesto de 14 141 recursos de la versión 2.8.12. En total ocupan 77 815 309 bytes. El servidor local sirve esos bytes desde memoria tras verificar las cuatro huellas. Los demás archivos de la aplicación se siguen comprobando al solicitarlos. La opción es específica del motor de Office. Otras herramientas pueden descargar módulos de Internet.

Para repetir la preparación, sigue las instrucciones del [manifiesto](segunda-ronda.md). Define `$Servidor` con la dirección del servidor de herramientas y `$Manifiesto` con la ruta al archivo de huellas de esa misma versión. Usa un directorio de destino nuevo. Si cambia la imagen, vuelve a comprobar su procedencia antes de renovar esos archivos.

```powershell
$Motor = (New-Item -ItemType Directory -Path .\motor-verificado).FullName
foreach ($f in 'soffice.js','soffice.worker.js','soffice.wasm.gz','soffice.data.gz') {
    $url = "http://${Servidor}:8081/libreoffice-wasm/$f"
    curl.exe -q -fsS --noproxy '*' --max-time 480 -o (Join-Path $Motor $f) $url
    if ($LASTEXITCODE) { throw "Error al obtener $f" }
}
python.exe -I -X utf8 .\scripts\bento-local.py $Servidor $Manifiesto --motor $Motor
```

En la prueba sobre la interfaz de bucle local, los cuatro GET devolvieron 200 y las huellas coincidieron. Un archivo alterado impidió arrancar. Se rechazaron un Host distinto y una petición de recurso desde otro sitio con 403, una ruta ascendente codificada con 400 y un recurso inexistente con 404. El servidor local devolvió 501 al intentar un POST. En la pestaña de prueba, `crossOriginIsolated` fue verdadero.

Para convertir localmente, usa los [motores ya instalados](README.md) y pasa su directorio al selector. El resultado se guarda junto al original. Si ya existe, el script se detiene. El límite por proceso es de diez minutos. El ensayo automatizado usó el argumento `-Documento`. Omitir ese argumento abre el selector de Windows.

```powershell
& .\scripts\convertir-local.ps1 -Motores $Motores -Documento $Documento
.\.venv\Scripts\python.exe -I -X utf8 .\scripts\verificar-descargas.py $Muestras --pdf $PdfDeVuelta --docx $DocxWeb
```

El [verificador de descargas](../scripts/verificar-descargas.py) usa la carpeta de referencia del [ensayo de documentos](../scripts/ensayar-documentos.py) y sus dependencias. La comparación automática no garantiza una maquetación idéntica.

| Archivo de esta ejecución | Bytes | SHA-256 |
|---|---:|---|
| DOCX web | 37 254 | `41691369c9c817f1cbd8c6a96ea035940444942e0d9532b36c749ca2ecf52f39` |
| PDF reconstruido localmente | 10 033 | `5ab177a9f52b1d3f3a425ace2a4858f14b2fa76e59acaf487fcb0f2160813dda` |

## Reactive Resume

La instancia instalada respondió 200 en la comprobación de salud. Se abrieron la portada, los formularios vacíos y las plantillas en español. La dirección y el puerto se conservaron. La conexión de la LAN usa HTTP sin cifrar. Utiliza ejemplos ficticios, sin contraseñas reutilizadas ni información personal.

La prueba con cuenta se ejecutó por API en una instancia temporal aislada con la misma imagen y almacenamiento desechable. Se registró un usuario ficticio, se editó un CV privado, se recuperó una versión con nombre del historial y se verificó que el cambio seguía presente después de cerrar y volver a abrir la sesión. Se comprobaron cinco descargas. El ensayo posterior con una cuenta autenticada en el navegador se documenta en la [prueba de edición](quinta-ronda.md).

```bash
bash scripts/ensayar-cv-api.sh --ensayo-aislado
```

| Formato | HTTP | Bytes |
|---|---:|---:|
| JSON | 200 | 5 276 |
| Markdown | 200 | 134 |
| DOCX | 200 | 9 988 |
| ODT | 200 | 2 807 |
| PDF | 200 | 12 121 |

Para esta ronda se extrajo también el PDF de muestra por la sesión de administración. La huella coincidió en el servidor y en el PC. Se abrió como PDF de una página, se leyó el nombre, el título y el resumen ficticios y se renderizó la página completa.

`bbab0f74f913911a34e7adfca1836eb09836f4e2a91d340048e30161f499aa21`

El ensayo terminó con cero incidencias y cero instancias temporales. El editor original volvió a responder 200. El contenedor de CV quedó apagado como al inicio. El nodo informó de 2 258 MiB disponibles y 1 112 MiB de intercambio ocupado.

## Nextcloud

El diagnóstico de Nextcloud 35.0.4 pasó de **50 controles correctos, 13 informativos y cinco avisos** a **57 correctos, nueve informativos y dos avisos**. Se añadió solo `127.0.0.1:8080` a los destinos de confianza. Apache ya escuchaba en esa dirección dentro del invitado. El nombre HTTPS de la nube, el proxy restringido, los clientes autorizados y los puertos abiertos permanecieron iguales.

Desaparecieron las alertas de protección del directorio de datos, mapas de fuentes, módulos de JavaScript y proveedores OCM/OCS. Los dos archivos de prueba de JavaScript y ambos proveedores respondieron 200. Los marcadores del directorio de datos devolvieron 404. La prueba externa comprobó las 14 rutas antes y después del cambio.

- **Cabeceras.** El autodiagnóstico local usa HTTP y no recibe HSTS. En la conexión HTTPS que utilizan los clientes, la raíz, el acceso y el estado sí devolvieron `Strict-Transport-Security: max-age=15552000`. Conviene consultar ambos resultados al investigar el aviso.
- **Registro.** Quedan 66 errores históricos de tipo `NoUserException`, concentrados en un solo minuto. No se identificó la cuenta que los originó. Las dos clases de tareas implicadas ya no estaban en cola. Cron estaba activo. El lector de registros considera los últimos siete días. Se conservaron las entradas.

Repetir en el directorio de la aplicación y desde el cliente autorizado, respectivamente.

```bash
runuser -u www-data -- php occ setupchecks
runuser -u www-data -- php occ status
```

```powershell
& .\scripts\comprobar-nube.ps1 -Nombre $Nombre
curl.exe -q -sSI "https://$Nombre/login" | Select-String '^Strict-Transport-Security:'
```
