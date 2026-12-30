# Evidencias del 29 de diciembre de 2026

[Últimas comprobaciones](quinta-ronda.md) · [Galería con 46 imágenes](galeria.md) · [Cuarta ronda](cuarta-ronda.md)

[Inicio](../README.md) · [Recursos](../docs/arquitectura.md) · [Comandos](../docs/operacion.md) · [Guía](../docs/servicios.md) · [Segunda ronda](segunda-ronda.md)

Las pruebas de usuario se efectuaron contra las aplicaciones instaladas. Los ensayos aislados emplearon muestras sintéticas y una parte concreta del sistema. Se distinguen para que una prueba de motor o de salud no se confunda con una validación completa.

## Resultados por servicio

| Servicio | Evidencia registrada | Alcance y límites |
|---|---|---|
| Homepage | HTTP 200, verificación de salud y ocho accesos en la API. Se corrigieron los acentos. | Los enlaces a invitados apagados requieren iniciarlos primero. |
| OmniTools | En el navegador se seleccionó **Array of objects** en JSON to CSV. Se obtuvo `name,age,city` y tres filas. La última fue `Bob Smith,22,Chicago`. | No se ensayó todo el catálogo. |
| BentoPDF | PDF a DOCX y dos conversiones de DOCX a PDF desde el navegador. [Descargas verificadas](quinta-ronda.md). | Para DOCX se usa el iniciador local con el motor del PC. Los demás formatos de entrada no se ensayaron en esta ronda. |
| OliveTin + Gitleaks | Una detección sintética. El resumen omitió el valor y el nombre del archivo. Se comprobó la cuenta de servicio con entrada de solo lectura. | El análisis cubre el árbol de trabajo seleccionado, hasta 10 MB por archivo. No cubre el historial Git. |
| PairDrop | Se envió un archivo desde Android y se abrió en la estación. El móvil accedió al servidor mediante un reenvío temporal en la estación. También se probaron el descubrimiento, la sala temporal y la caducidad por inactividad. | El acceso del móvil a la IP directa del nodo sigue sin funcionar. La transferencia móvil se comprobó abriendo el archivo, sin calcular su huella. |
| Tailscale | Resolución DNS y certificado válidos en Windows. Acceso a la nube por datos móviles desde Android. | Serve limitado a Nextcloud. La estación y el teléfono acceden por el nombre HTTPS. |
| Nextcloud | TOTP activo, cuenta sin administración, lectura y subida de una foto desde Android por datos móviles verificadas en el teléfono. WebDAV devolvió 207 al listar, 201 al crear y 200 al recuperar la muestra. El archivo privado de control dio 404 a la cuenta común y 200 al administrador. | Prueba móvil completada. [Dos avisos internos documentados](cuarta-ronda.md). El ensayo de 136 MiB por partes no determina el tamaño máximo por archivo. |
| Semaphore | Panel y API HTTP 200. Proyecto de ensayo con inventario limitado a localhost. Ansible devolvió `Linux` a `uname -s`. | Sin equipos de producción ni tareas de cambios. |
| Reactive Resume | Cuenta temporal, edición por botones, dos versiones, nueva sesión, revisión, PDF y Word verificados. [Informe](quinta-ronda.md). | Continúa en HTTP en la LAN. Se mantuvo la configuración original. |
| UpSnap | Salud HTTP 200. ICMP en loopback comprobado tras reiniciar el contenedor. | El permiso de ping se limita al grupo del servicio. |

Se apagó y arrancó cada invitado nuevo por separado. Al cerrar el editor en esta primera medición se midieron **2181 MiB disponibles** en el anfitrión y **1087 MiB de intercambio en uso**. El pool indicaba **7,25 % de datos** y **0,48 % de metadatos**. Son lecturas puntuales. No hubo prueba de recuperación ante fallo del disco.

La [tercera ronda](tercera-ronda.md) detalla la comprobación de los avisos del servidor, los documentos producidos y la separación entre el ensayo de API y el editor instalado.

## Nube y volumen

![Distribución de volúmenes al ampliar la nube](../images/capacidad.svg)

Se amplió el volumen raíz de 24 a 240 GiB. El sistema ext4 mostró 236,05 GiB y el servicio tenía disponibles 223,66 GiB. La cuota de la cuenta ordinaria quedó en 200 GiB. La verificación adicional escribió y leyó 4 MiB temporales en ese sistema de archivos fuera del directorio de los usuarios. No se llenó el disco para probar el límite.

En una estación Windows autorizada y con Tailscale conectado, ejecutar desde la raíz del repositorio en PowerShell. El script pide solo el nombre DNS de la nube, comprueba el cliente y compara la resolución con sus direcciones privadas. El nombre de dominio debe introducirse sin esquema, puerto ni ruta.

```powershell
$nombre = Read-Host 'Nombre DNS completo de tu nube'
.\scripts\comprobar-nube.ps1 -Nombre $nombre
```

| Ruta | Estado esperado y obtenido |
|---|---|
| Inicio de sesión y estado | 200 en las dos. Se verificaron HSTS, CSP, X-Frame-Options y X-Content-Type-Options en la entrada. |
| WebDAV con PROPFIND anónimo | 401 |
| Dos posibles ubicaciones del marcador de datos | 404 en ambas |
| Módulo JavaScript, mapa y fuente | 200 en las tres |
| Proveedores OCM y OCS | 200 con JSON en ambos |
| CalDAV y CardDAV | 301 hacia el endpoint DAV del mismo dominio |
| NodeInfo y WebFinger | 404 con la cabecera de descubrimiento de Nextcloud |

**14 de 14 rutas** devolvieron el resultado esperado. La prueba no contiene contraseñas ni abre una sesión de usuario. El intercambio autenticado y la revisión de TOTP se hicieron aparte.

Tras aplicar la migración de tipos MIME, ajustar el registro de InnoDB y configurar la franja de mantenimiento, los avisos bajaron de siete a cuatro. Los restantes corresponden a verificaciones de red que sí pasan desde la estación autorizada. La [segunda ronda](segunda-ronda.md) incluye esos resultados y el ensayo de 136 MiB por WebDAV. El [diagnóstico posterior](cuarta-ronda.md) terminó con dos avisos.

## Preparar los ensayos locales

Usar una carpeta de trabajo con el repositorio, Python 3.12 o posterior y Node.js con npm. Se probaron Python 3.14.4 y Node.js 24.24.0 en Windows. Los paquetes de Python se fijan en [requirements.txt](../scripts/requirements.txt). La instalación de módulos requiere conexión a sus registros. Los comandos siguientes se ejecutan desde la raíz del repositorio en PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\scripts\requirements.txt
npm.cmd install --no-save --no-package-lock '@matbee/libreoffice-converter@2.6.0' '@bentopdf/pymupdf-wasm@0.11.16'
```

### PairDrop

Con el servidor local del laboratorio encendido, proporcionar su IPv4 privada. El script emplea el puerto 3000, abre dos sesiones temporales y limita el canal de datos al propio equipo. No utiliza STUN ni TURN.

```powershell
$ip = Read-Host 'IPv4 privada del servidor PairDrop'
.\.venv\Scripts\python.exe -I -X utf8 .\scripts\comprobar-pairdrop.py $ip
.\.venv\Scripts\python.exe -I -X utf8 .\scripts\comprobar-pairdrop.py $ip --sala
.\.venv\Scripts\python.exe -I -X utf8 .\scripts\comprobar-pairdrop.py $ip --inactividad
```

La señalización pasó por el servidor real. Se verificaron descubrimiento, oferta y respuesta, aceptación, identidad de bytes, confirmación y cierre. La transferencia entre Android y Windows se describe más abajo.

Con `--sala`, el primer cliente creó una sala temporal. Se comprobó el formato de cinco letras y se reprodujo la lectura del parámetro `room_id` del enlace. El segundo cliente se unió sin crear otra sala y recibió los 892 bytes con la misma huella SHA-256. Ambos se desconectaron. No se almacenó el código ni se usó la cámara del teléfono.

**Duración de una sala vacía.** Con `--inactividad`, el único participante crea una sala propia y deja de responder a los mensajes de control. En la versión instalada se observaron cierres a los 5,2 y 5,8 segundos. El intento de entrada posterior devolvió `public-room-id-invalid`. Son tiempos observados al simular una desconexión. No hay que introducir el código en cinco segundos mientras el creador siga conectado.

**Descubrimiento entre dos equipos.** En un ensayo independiente, un cliente Python en la estación abrió la dirección Wi-Fi y un cliente Node.js se conectó al servidor desde el contenedor. Al esperar de forma bloqueante el segundo cliente, el primer intento agotó el tiempo. Tras atender los mensajes de control en paralelo se verificó que cada cliente reconocía al otro en los dos modos. Se cerraron ambas sesiones. Este ensayo cubrió la señalización entre equipos. Los datos de los ensayos automáticos se transmitieron dentro de la estación.

**Comprobación por Wi-Fi.** Se repitieron los dos comandos introduciendo la IPv4 del nodo. El HTML obtenido por el puente y por el nodo coincidió tras normalizar los saltos de línea. El enlace de Homepage pasó a usar la dirección Wi-Fi. La API del panel conservó los ocho accesos y se abrió el destino correcto. La huella SHA-256 de la muestra en ambas transferencias fue `664045458fec2c76b8fbcf96aaed9bb6e6e618d46df2e6e617b826777ada0c7e`.

Android informó de `ERR_CONNECTION_ABORTED` al abrir la URL directa del invitado y después de `ERR_ADDRESS_UNREACHABLE` durante la prueba de la LAN. Tras cerrar los clientes automáticos, se observaron dos conexiones activas procedentes de la misma estación. Se identificaron dos aplicaciones locales distintas. La observación solo mide sesiones establecidas y no determina dónde falló el intento del teléfono. Consulta el [diagnóstico de acceso](../docs/servicios.md).

La puerta de enlace respondía al teléfono. En la estación, tanto el puerto 3000 como el 8006 del nodo respondieron con HTTP 200. Al comprobar la IP inicial del móvil no se obtuvo una dirección física. Tras la reconexión, el teléfono informó de otra IPv4. La estación resolvió la nueva dirección mediante ARP y obtuvo dos respuestas ICMP de dos intentos. Este resultado corresponde al trayecto entre el PC y el teléfono. La conectividad entre el nodo y el teléfono se evalúa por separado.

| Prueba directa del móvil al nodo | Resultado |
|---|---|
| Ruta y vecino en la interfaz Wi-Fi del nodo | Ruta directa. El vecino apareció como `REACHABLE` tras el intento de ping. Las direcciones físicas de los dos extremos coincidieron con las registradas por la estación al comparar sus huellas abreviadas. |
| Ping desde el nodo al móvil | Cero respuestas a tres peticiones. La estación seguía obteniendo respuesta de la misma IP. |
| Observación de 30 s en el nodo | El filtro limitado a esos dos equipos no observó ARP ni intentos de conexión o reinicios TCP de los puertos 3000 y 8006. El contador de la redirección permaneció en 62. |
| Protocolo de la URL | El PC obtuvo HTTP 200 sin redirección en el puerto 3000. El intento con TLS falló en el mismo puerto. La primera captura móvil mostraba HTTPS. En otro navegador se confirmó el mismo error de alcance aun con HTTP explícito. |

La prueba acota el problema al acceso directo entre el teléfono y el nodo. La ausencia de tráfico durante la ventana observada no identifica por sí sola qué equipo o tramo interrumpió la comunicación.

### Envío real de Android a Windows

Se probó durante un máximo de 15 minutos un reenvío TCP en la estación hacia el servidor local. La regla temporal de entrada se limitó a la interfaz Wi-Fi, el perfil, el ejecutable, la dirección del teléfono y un único puerto de destino de la estación. El proceso de reenvío se ejecutó sin privilegios administrativos. El servidor y los permisos de Tailscale quedaron intactos.

1. El móvil abrió el acceso temporal en Chrome. Brave en la estación mantuvo abierta la dirección Wi-Fi del nodo.
2. La estación registró ocho conexiones del móvil y pudo enlazar las ocho con PairDrop. Son conexiones de red, no un recuento de archivos.
3. Se confirmó la recepción y la apertura de un archivo. No se inspeccionó ni conservó su contenido.
4. Se cerró el proceso de escucha y se verificó la retirada de la regla. La prueba demuestra el funcionamiento del envío entre dos equipos físicos con la estación como vía de acceso a la página y a la señalización.

### DOCX → PDF → DOCX → PDF

```powershell
.\.venv\Scripts\python.exe -I -X utf8 .\scripts\ensayar-documentos.py
```

Se crea una carpeta individual en `salida`. El ensayo compara texto por página, tipo de letra del título, acentos y celdas. PyMuPDF procesó el PDF directamente, sin el paso RGB opcional de Ghostscript. Los tamaños corresponden a la ejecución registrada y pueden cambiar entre ejecuciones.

| Resultado | Tamaño | Comprobación |
|---|---:|---|
| Primer PDF | 9 951 bytes | Dos páginas, acentos y título en negrita |
| DOCX reconstruido | 37 254 bytes | Dos tablas de 2 × 2 con las mismas celdas. Los cuatro párrafos con texto pasaron a dos. |
| PDF final | 10 033 bytes | Mismas palabras en cada página y negrita conservada. Cambió la anchura de las columnas. |

| Primera página antes de volver a Word | Primera página tras exportar de nuevo |
|---|---|
| ![PDF inicial de la prueba](../images/documento-antes.png) | ![PDF final de la prueba](../images/documento-despues.png) |

Las imágenes proceden de las páginas renderizadas de los PDF de ensayo. Revisar títulos, columnas y saltos antes de entregar documentos reales. El original editable sigue siendo la mejor base para corregir el formato. Véanse las [dependencias de BentoPDF](https://www.bentopdf.com/docs/self-hosting) y la [apertura de PDF en Word](https://support.microsoft.com/es-es/word/opening-pdfs-in-word).

También se probó la [conversión local de un documento individual](../docs/servicios.md) en ambos sentidos con un nombre que contenía espacios y ñ. Se verificaron dos páginas, dos tablas y los acentos. La segunda ejecución rechazó sobrescribir el destino existente. Se compararon las huellas del original y de la primera salida antes y después de la repetición.

### Exportación de CV

En un equipo Linux de ensayo con Docker y la imagen exacta de Reactive Resume 6.1.4 ya disponible, ejecutar desde la raíz del repositorio.

```bash
sh scripts/ensayar-cv.sh
```

El [script](../scripts/ensayar-cv.sh) usa una instancia temporal de solo lectura, sin montar datos de la aplicación y sin descargar la imagen. Al ejecutar el motor sin red falló la carga de tipografías. Con HTTPS hacia `fonts.gstatic.com` se generó el documento de **12 790 bytes**, con una página y el texto del perfil ficticio. Se repitió tres veces con la misma huella. El script solo comunica el resultado y la huella. La imagen se obtuvo de una ejecución en la que se conservó la muestra.

<img src="../images/cv-sintetico.png" width="335" alt="PDF real de una página generado con un perfil de laboratorio">

### Huellas observadas

Se usaron para verificar las muestras durante los ensayos. No corresponden a archivos personales. Los PDF pueden variar si cambian las fuentes o la versión del software.

| Muestra | SHA-256 |
|---|---|
| Lectura de 4 MiB en ext4 | `2b07811057df887086f06a67edc6ebf911de8b6741156e7a2eb1416a4b8b1b2e` |
| Texto de 892 bytes por WebRTC | `664045458fec2c76b8fbcf96aaed9bb6e6e618d46df2e6e617b826777ada0c7e` |
| CV de ensayo | `5fd5596f2bba655d4f99de324fe12d2e3a00e0cb754dc56a25b013974e95d56d` |
