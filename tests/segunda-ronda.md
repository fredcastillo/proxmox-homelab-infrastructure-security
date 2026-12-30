# Ajustes de la nube, WebDAV y conversiones locales

[Volver al informe de pruebas](README.md) · [Operación](../docs/operacion.md)

## Cambios del servidor

| Componente | Antes | Resultado comprobado |
|---|---|---|
| MariaDB 11.8.10 | Registro de recuperación de 96 MiB | Se comprobaron cero transacciones activas. El servidor aceptó 134 217 728 bytes y se validó el valor de arranque en la configuración. El asesor ejecutó 35 reglas y devolvió cero alertas, cero avisos y dos notas. |
| Nextcloud 35.0.4 | Migración de tipos de archivos pendiente | Se ejecutó únicamente `RepairMimeTypes`. El marcador resultante es 35.0.4.3 y la segunda consulta detectó cero migraciones pendientes. |
| Tareas de Nextcloud | Sin franja diaria | `maintenance_window_start` vale 16 UTC. Las tareas diarias aplazables tienen una ventana de cuatro horas. Cron llevaba 152 segundos desde su última ejecución al medirlo. Si el equipo cambia de horario, hay que reconsiderar esta elección. |
| UpSnap | La cuenta del servicio recibía permiso denegado al crear un socket ICMP | Se limitó el permiso de datagramas al grupo exclusivo del servicio dentro del CT. La respuesta desde loopback fue de 25 bytes. Otra cuenta siguió sin permiso. Tras apagar y arrancar se repitieron las dos comprobaciones. El servicio mantuvo `NoNewPrivileges`, sin capacidades ambientales. |

El ajuste de InnoDB utiliza la [configuración dinámica del registro de recuperación de MariaDB](https://mariadb.com/docs/server/server-usage/storage-engines/innodb/innodb-redo-log). La [franja de mantenimiento de Nextcloud](https://docs.nextcloud.com/server/stable/admin_manual/configuration_server/background_jobs_configuration.html) se aplica a tareas diarias que pueden aplazarse. El permiso de UpSnap utiliza [ping_group_range de Linux](https://docs.kernel.org/networking/ip-sysctl.html) en el espacio de red del invitado.

## Subida en partes

Se creó una cuenta ordinaria temporal con 256 MiB de cuota. Se usó la [API de carga por partes de WebDAV](https://docs.nextcloud.com/server/latest/developer_manual/client_apis/WebDAV/chunking.html) a través del puerto de diagnóstico en loopback, dentro del invitado. La prueba separa el comportamiento del almacenamiento del enlace entre el móvil y la nube.

1. PROPFIND devolvió 207 y MKCOL, 201.
2. Se aceptaron **17 partes de 8 MiB**, con destino y longitud total especificados.
3. MOVE reunió el archivo y respondió 201. GET devolvió 200 y **142 606 336 bytes**, equivalentes a 136 MiB.
4. Tanto el original sintético como la descarga dieron SHA-256 `0709269e70a78a210c359b3fbe0eccf370b2366f6080d2282fc3c88f65056ab4`.
5. DELETE devolvió 204 para la muestra. Se retiró la cuenta temporal y una consulta posterior confirmó su ausencia.

Esta prueba superó el límite PHP de 128 MiB por archivo de formulario mediante solicitudes independientes. No se midió el máximo de una carga ni se probó el mismo tamaño desde Android. La cuenta diaria conserva sus 200 GiB y TOTP activo.

## Diagnóstico y latencia

El diagnóstico interno pasó de **48 correctas, 13 informativas y 7 avisos** a **50 correctas, 14 informativas y 4 avisos**. Los cuatro avisos corresponden al marcador de datos, mapas de fuentes, módulos JavaScript y proveedores OCM u OCS. El servidor no puede realizar la misma consulta HTTPS que los dos clientes permitidos. Se conservan las restricciones. Desde la estación se volvieron a comprobar las 14 rutas con el resultado previsto después de las modificaciones.

Una comprobación durante el arranque del editor de CV no pudo conectar con él y el portal agotó un plazo de 10 segundos. Una vez preparado el editor, se midieron dos rondas correctas desde la estación. Se deben considerar tiempos puntuales.

| Recurso | Primera ronda | Segunda ronda |
|---|---:|---:|
| Salud del editor de CV | 175 ms | 21 ms |
| Página del editor | 980 ms | 250 ms |
| Portal | 476 ms | 417 ms |
| Estado por HTTPS de Nextcloud | 874 ms | 476 ms |

## BentoPDF con origen local

Según la [documentación de BentoPDF](https://www.bentopdf.com/docs/self-hosting), la conversión de Office necesita un contexto seguro y aislamiento entre orígenes. Para uso en un único PC se preparó [bento-local.py](../scripts/bento-local.py). Durante las pruebas solo escuchó en `127.0.0.1`. En esta modalidad, sin el adaptador DOCX, el servidor solo permite GET y HEAD. Descarta parámetros de consulta y credenciales, comprueba las rutas y compara el contenido recibido con un manifiesto previo antes de servirlo. La integridad de los módulos externos que la propia aplicación descargue queda fuera del alcance del manifiesto.

- Se obtuvo por un canal de administración autenticado el manifiesto de los 14 141 archivos estáticos de la imagen desplegada. Se comprobó el identificador de la imagen.
- Las dos rutas devolvieron HTTP 200 con las cabeceras de aislamiento. La herramienta de Word abrió en español en el navegador de la estación. Un nombre de host ajeno dio 403, un recurso ausente dio 404 y una petición POST dio 501.
- En una nueva ejecución se descargaron las dos páginas en español y los 29 recursos locales indicados en ellas, incluidos ambos módulos de conversión y el cargador de LibreOffice. Los 29 sumaron 1 816 828 bytes. Se verificaron SHA-256 y las cabeceras de aislamiento de las 31 respuestas. El proceso de prueba se cerró.
- El selector del navegador no completó la carga del DOCX en esta ronda. En la [tercera ronda](tercera-ronda.md) se pudieron seleccionar ambos originales y descargar el DOCX. Las pruebas independientes de los motores y su salida se mantienen en el [informe de pruebas](README.md).
- El proceso temporal terminó. No hay un servicio instalado en segundo plano.

Para repetirlo en otro laboratorio, desde una consola de confianza del invitado que aloja la imagen fijada, con un contenedor llamado `bentopdf`, ejecutar lo siguiente. La salida es la lista de huellas. Conservarla en UTF-8 y transportarla al PC por un canal autenticado.

```bash
docker exec bentopdf sh -ec 'cd /usr/share/nginx/html && find . -type f -print0 | xargs -0 sha256sum'
```

En PowerShell, con la lista guardada fuera del repositorio y la aplicación escuchando en el puerto 8081 del servidor local, ejecutar el comando siguiente y abrir la dirección que imprime. Ctrl+C detiene el proceso. Si cambia la imagen, regenerar la lista después de verificar la nueva versión.

```powershell
$ip = Read-Host 'IPv4 de BentoPDF en tu red local'
$lista = Read-Host 'Ruta completa del manifiesto SHA-256'
python.exe -I -X utf8 .\scripts\bento-local.py $ip $lista --minutos 30
```

## Reactive Resume con datos sintéticos

Se usaron las imágenes fijadas de la aplicación, PostgreSQL y Redis. La primera instancia de la aplicación terminó con el código 127. Se comprobó que no quedaba ninguna instancia del ensayo y que la aplicación original estaba sana. En la segunda ejecución se invocó el proceso Node de la imagen directamente. Se crearon tres contenedores efímeros con almacenamiento temporal, sin publicar puertos ni montar los datos del servicio existente.

| Paso | Resultado |
|---|---|
| Salud, alta por correo ficticio y consulta de sesión | HTTP 200. La sesión pertenecía a la identidad de prueba. |
| Crear, leer, editar y volver a leer | HTTP 200 en las cuatro operaciones. Se verificó que el CV se mantuvo privado y conservó el texto. |
| Exportar los datos recuperados con el módulo PDF de la imagen | PDF de 12 121 bytes. SHA-256 `bbab0f74f913911a34e7adfca1836eb09836f4e2a91d340048e30161f499aa21`. El ensayo anterior de 12 790 bytes partía de un objeto de ejemplo distinto. |
| Cerrar sesión y retirar el entorno temporal | HTTP 200 y cero contenedores de la prueba. La aplicación original, Redis y PostgreSQL permanecieron sanos. El invitado volvió a quedar apagado. |

En un invitado Linux de prueba con Docker, OpenSSL, suficiente memoria y las tres imágenes exactas ya disponibles, el [ensayo de la API](../scripts/ensayar-cv-api.sh) se ejecuta desde la raíz del repositorio. La exportación puede descargar fuentes. El script no descarga imágenes de contenedor. La comprobación no cubre los botones del navegador.

```bash
bash scripts/ensayar-cv-api.sh --ensayo-aislado
```
