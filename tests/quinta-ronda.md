# Word a PDF y edición de un CV desde el navegador

[Inicio](../README.md) · [46 imágenes](galeria.md) · [Guía de uso](../docs/servicios.md) · [Ronda anterior](cuarta-ronda.md)

| Prueba | Resultado observado |
|---|---|
| DOCX de dos páginas → BentoPDF | Descarga de 9 951 bytes en 101 s. Coinciden las 18 palabras de cada página y su orden. |
| Editor de CV → PDF | Descarga de 24 696 bytes. Una página con la plantilla Bronzor. |
| Editor de CV → Word | Descarga de 10 328 bytes. El paquete DOCX pasó la prueba ZIP y la lectura del XML. |
| Ese mismo Word → BentoPDF | Descarga de 26 511 bytes en 75 s. Un PDF de una página con nombre, puesto, fechas, equipo y tecnologías del perfil. |

Los tiempos van desde el clic hasta que se guarda la descarga en esta estación. El equipo puede tardar más con otros documentos. Los ejemplos usan datos ficticios.

## Cómo elegir la salida

| Exportación directa del editor | DOCX del editor convertido por BentoPDF |
|---|---|
| [![PDF Bronzor](../images/capturas/cv5-pdf.png)](../images/capturas/cv5-pdf.png) | [![PDF del DOCX](../images/capturas/combo-resultado-1.png)](../images/capturas/combo-resultado-1.png) |

Para conservar la apariencia de la plantilla, usa **Descargar PDF** en el editor. El formato Word permite editar el texto y organiza las secciones de otra forma. Esa diferencia se mantiene al convertir el DOCX en PDF.

## Qué cambió en BentoPDF

La carga de LibreOffice en la pestaña se detenía al 69 % o durante el procesamiento. Probar otro conjunto completo de componentes del navegador tampoco produjo una descarga. El iniciador del PC ahora conecta el botón **Convertir a PDF** con el [motor local](../scripts/convertir.cjs). El servidor de herramientas de la LAN conserva su instalación y su interfaz original.

1. El [servidor local](../scripts/bento-local.py) verifica las huellas de los recursos antes de servirlos. Con la opción `--docx`, adapta en memoria el módulo de Word de BentoPDF 2.8.12 solo si coincide la huella prevista. El cambio se aplica a la sesión de ese PC.
2. Una selección compuesta únicamente por archivos DOCX se procesa con LibreOffice WebAssembly 2.6.0 mediante Node en el PC. La página utiliza `POST /_local/docx-a-pdf` sobre `127.0.0.1`. En el ensayo se bloquearon las escrituras hacia otros destinos. Las demás herramientas siguen su flujo habitual.
3. El servicio admite una conversión a la vez, hasta 20 MiB por archivo y 100 MiB de contenido ZIP expandido. Revisa el origen, el identificador de sesión, el tipo y la estructura del paquete. Rechaza, entre otros casos, documentos con un marcador de proyecto VBA, objetos incrustados o recursos externos que no sean hipervínculos. Usa documentos de confianza.
4. El conversor usa nombres temporales fijos en una carpeta temporal nueva. Valida la salida PDF, retira los temporales al finalizar y devuelve el archivo a la interfaz. El navegador gestiona la descarga.

![Confirmación del navegador](../images/capturas/listo-word-final.png)

### Repetir las pruebas

Sigue la [preparación de la estación](../scripts/README.md) para definir las rutas de la aplicación, el manifiesto y los motores. Usa Python 3, Node, el directorio de motores con `@matbee/libreoffice-converter` 2.6.0 y las muestras del [ensayo de documentos](../scripts/ensayar-documentos.py). Ejecuta desde la raíz del repositorio. La primera consola debe permanecer abierta.

```powershell
python.exe -I -X utf8 .\scripts\bento-local.py $Servidor $Manifiesto --motor $Motor --docx $Motores --abrir-word
```

En la pestaña, selecciona `Ensayo-paginas.docx` y pulsa **Convertir a PDF**. Guarda la ruta real de la descarga en `$PdfDescargado`. En una segunda consola, con el motor libre, ejecuta lo siguiente.

```powershell
python.exe -I -X utf8 .\scripts\probar-docx-local.py
.\.venv\Scripts\python.exe -I -X utf8 .\scripts\verificar-descargas.py $Muestras --pdf $PdfDescargado
```

El [control de peticiones](../scripts/probar-docx-local.py) reprodujo nueve rechazos. Se obtuvieron cinco respuestas 403 por origen, dominio, sitio, sesión y tipo. Se obtuvo 413 por tamaño, 404 por ruta inexistente y dos respuestas 422 por formato inválido y un marcador inerte de macros. La prueba positiva descargó el PDF y abrió las dos páginas para verificar los textos, el orden y los acentos.

## Reactive Resume 6.1.4

Se usó el editor existente con su puerto y configuración originales. El ensayo completo de esta ronda se hizo mediante los controles de la web en un perfil de navegador nuevo. No se utilizaron cuentas personales.

1. Se creó una cuenta temporal, se pulsó **Empezar en blanco** y se asignó el título *CV de laboratorio*.
2. Se editaron los datos básicos, el resumen, la experiencia laboral y las habilidades. En **Diseño → Plantilla** se eligió **Bronzor**. Se guardó una versión llamada *Revisión de laboratorio*.
3. **Revisión** indicó que faltaban teléfono y fechas. Se añadió un número ficticio y se introdujo el intervalo `2024-01` a `2026-06`. El editor mostró **22 comprobaciones superadas y cero incidencias abiertas**.
4. Se guardó *Edición final*. Las dos versiones seguían en el historial después de recargar. El documento permaneció como borrador privado. No se activó la publicación.
5. Se descargaron el PDF y el DOCX desde el editor. Se verificaron el nombre, título, correo ficticio, ciudad, años, empresa, cifra de servicios y tecnologías en ambos formatos.
6. Tras cerrar y volver a abrir la sesión, se reabrió el CV desde **Documentos** y se verificaron los cambios. La aplicación confirmó la eliminación de la cuenta ficticia. El servicio respondió 200 y el invitado se devolvió a su estado inicial apagado.

| Antes de corregir el borrador | Revisión final |
|---|---|
| ![Dos avisos](../images/capturas/cv5-revision.png) | ![Revisión final](../images/capturas/cv5-revisado.png) |

## Huellas SHA-256 de las descargas

| Descarga | SHA-256 |
|---|---|
| Documento de dos páginas | `4246ba51f5a9caeee4f3c520b43217139d77339d61e03ca60826a2a2edde6e65` |
| CV en PDF directo | `8190d0fd3d27355c3d3f1073d776ad6dd7aa6dda8663301f742165e578f42fc0` |
| CV en Word | `e93b6a91e4cdaad1cd563661cc1946bddc81345f83349d427eccfa9f341accf6` |
| CV de Word a PDF | `5a79f144fdf03eef07400768426fda7f72a71847981646b9786f2278f61f49ba` |

Las huellas identifican estos archivos concretos. Los metadatos pueden variar al repetir la conversión.
