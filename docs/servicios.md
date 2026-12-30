# Guía de uso de los diez servicios

[Inicio](../README.md) · [English](servicios-EN.md) · [Pruebas](../tests/README.md) · [Comandos de operación](operacion.md)

## Elige lo que quieres hacer

| Quiero… | Empiezo por… |
|---|---|
| Encontrar las herramientas del laboratorio | [1. Homepage](#1-homepage) |
| Pasar datos a una hoja de cálculo | [2. OmniTools](#2-omnitools) |
| Convertir un documento entre Word y PDF | [3. BentoPDF](#3-bentopdf) |
| Revisar si dejé una credencial en un proyecto | [4. OliveTin y Gitleaks](#4-olivetin-y-gitleaks) |
| Enviar un archivo al equipo de al lado | [5. PairDrop](#5-pairdrop) |
| Subir una foto desde fuera de casa y abrirla después en el PC | [6. Tailscale](#6-tailscale) para conectar y [7. Nextcloud](#7-nextcloud) para guardar |
| Practicar una consulta de Ansible | [8. Semaphore UI](#8-semaphore-ui) |
| Diseñar un currículum y descargarlo | [9. Reactive Resume](#9-reactive-resume) |
| Comprobar el servicio de encendido remoto | [10. UpSnap](#10-upsnap) |

## Antes de entrar

En Proxmox, **CT** identifica un contenedor. Las aplicaciones de un mismo CT se inician y se detienen juntas. Los siete CT nuevos se encienden manualmente. Consulta [qué contenedor corresponde a cada tarea](gestion-servicios.md#1-qué-mantener-disponible) antes de apagar alguno.

1. Comprueba que el servidor está encendido. En Proxmox selecciona el CT que necesitas y pulsa **Iniciar** si está apagado. Espera a que cargue la aplicación.
2. En casa, abre Homepage desde el PC autorizado. Para usar la nube fuera de casa, deja encendido el CT de la nube y conecta Tailscale. Puedes entrar directamente en Nextcloud aunque el portal esté apagado.
3. Usa datos ficticios en los paneles locales que funcionan por HTTP. Reserva las contraseñas de uso real y los documentos sensibles para conexiones cifradas y verificadas.
4. Con 4 GiB de RAM, abre una aplicación exigente a la vez. Cuando termines, guarda el trabajo, comprueba las descargas y espera a que acaben las tareas. Para detener un CT que ya no necesitas, usa **Apagar**.

## 1. Homepage

Homepage es el directorio de aplicaciones del laboratorio. Si quieres convertir un documento y no recuerdas la dirección de BentoPDF, abres el panel y eliges su tarjeta. Las herramientas están agrupadas por uso para que puedas encontrar lo que necesitas sin memorizar direcciones ni puertos. Una tarjeta sigue visible aunque el servicio esté apagado.

![Panel con los ocho accesos del laboratorio](../images/capturas/portal.png)

1. Abre el portal desde el PC autorizado en la red de casa.
2. En **Herramientas**, abre **OmniTools**. Vuelve al portal y abre **BentoPDF**. Ambas aplicaciones comparten el CT del portal.
3. Si solo falla una tarjeta, comprueba el CT de su aplicación. Si falla el panel completo, revisa el CT del portal y la ruta de tu PC al puente interno del laboratorio.

**Cómo comprobarlo.** Las dos tarjetas deben abrir el menú de la aplicación elegida. Para iniciar o detener un contenedor utiliza Proxmox.

## 2. OmniTools

OmniTools reúne pequeñas herramientas de conversión en el navegador. Por ejemplo, un inventario en JSON guarda cada equipo como un conjunto de campos. Con el conversor a CSV puedes convertir esos campos en columnas y obtener una fila por equipo para ordenar, filtrar o comparar los datos en una hoja de cálculo.

1. Abre **JSON Tools → JSON to CSV**. El botón **Array of objects** carga una muestra del programa. Sustitúyela por este inventario de prueba.

```json
[
  {"equipo":"Taller","paginas":2},
  {"equipo":"Biblioteca","paginas":8}
]
```

2. En **Output CSV** elige la coma como separador y conserva la fila de encabezado. Pulsa **Download**.
3. Importa el CSV en tu hoja de cálculo. Selecciona la coma como delimitador si todos los valores aparecen en la misma columna.

**Cómo comprobarlo.** La tabla debe tener dos columnas, `equipo` y `paginas`, y dos filas de datos. Taller tiene 2 páginas y Biblioteca tiene 8. [Ver la salida del ensayo](../images/capturas/omni-csv.png).

## 3. BentoPDF

BentoPDF permite preparar documentos para leerlos, editarlos o compartirlos. Puedes reunir varios PDF en uno, extraer las páginas que necesitas o convertir un archivo de Word para que el destinatario vea una distribución fija. En este laboratorio, la conversión de DOCX a PDF se inicia desde el navegador y se procesa en el PC. La conversión inversa sirve para recuperar texto editable y puede cambiar el diseño.

[Pasos y resultados](../tests/quinta-ronda.md) · [Capturas](../tests/galeria.md)

### De Word a PDF

1. En el PC, sigue la [preparación de los motores y recursos](../scripts/README.md). Desde la raíz del repositorio abre PowerShell y ejecuta el bloque siguiente. Mantén la ventana abierta.

```powershell
$Servidor = Read-Host 'IPv4 privada del CT de herramientas'
$Manifiesto = (Resolve-Path .\scripts\bentopdf-2.8.12.sha256).Path
$Motor = (Resolve-Path .\motor-verificado).Path
$Motores = (Get-Location).Path
python.exe -I -X utf8 .\scripts\bento-local.py $Servidor $Manifiesto --motor $Motor --docx $Motores --abrir-word
```

2. Selecciona un DOCX de confianza de hasta 20 MiB y pulsa **Convertir a PDF**. Comprueba que aparece **Convirtiendo DOCX en este PC** y el tiempo transcurrido.
3. Abre el PDF de Descargas y revisa las páginas, los acentos y las tablas. Si reiniciaste la sesión local, recarga la pestaña con Ctrl+F5.
4. Cierra el iniciador con Ctrl+C cuando termines. Por defecto la sesión dura 45 minutos y procesa un documento a la vez.

Selecciona únicamente archivos DOCX. Mezclar formatos activa el motor original del navegador. La instalación de la red local conserva su comportamiento habitual.

### De PDF a Word

1. Inicia el [servidor local con los recursos verificados](../tests/cuarta-ronda.md). Abre la dirección de PDF a Word que aparece en la consola y elige una copia de un PDF de prueba.
2. Pulsa **Convertir a DOCX** y espera la descarga. Abre ambos archivos y compara las páginas, las negritas, los acentos, el ancho de las columnas y los párrafos.
3. Si el navegador muestra un aviso de aislamiento o de `SharedArrayBuffer`, mantén sus protecciones activas. Si tienes el archivo fuente, expórtalo desde LibreOffice Writer. También puedes abrir el PDF en Word si dispones de licencia.

**Cómo comprobarlo.** En la prueba de dos páginas se conservaron las dos tablas. Cuatro párrafos pasaron a ser dos. Revisa el contenido antes de reutilizar el documento editable.

<details>
<summary>Alternativa por consola para convertir un archivo local</summary>

Con las [dependencias del ensayo](../scripts/README.md) instaladas, ejecuta este bloque desde la raíz del repositorio. Introduce la ruta absoluta de un archivo de confianza sin comillas.

```powershell
$archivo = Read-Host 'Ruta completa del DOCX o PDF'
node.exe .\scripts\convertir.cjs $archivo
```

La salida se guarda junto al original con el sufijo `-exportado.pdf` o `-editable.docx`. La operación se detiene si el archivo de destino ya existe.

</details>

## 4. OliveTin y Gitleaks

OliveTin convierte una tarea de consola en un botón del navegador. En este laboratorio, ese botón ejecuta Gitleaks, un analizador que busca indicios de contraseñas, tokens y claves de acceso olvidados en archivos. Antes de publicar un proyecto, puedes revisar una copia de solo lectura y consultar cuántas coincidencias encontró el análisis sin mostrar los valores en el panel.

1. Elige una copia de un proyecto propio. Colócala en `/srv/entrada` del CT de análisis. La cuenta `olivetin` necesita permisos de lectura, sin escritura. Mantén el NAS y las claves de acceso a repositorios fuera de esa carpeta.
2. Abre OliveTin y pulsa **Revisar proyectos con Gitleaks**. Se revisan los archivos admitidos de la carpeta sin ejecutar el proyecto.
3. Cuando termine, consulta el resumen desde la consola privada del CT de análisis.

```bash
cat /var/lib/olivetin/resumen.json
```

**Cómo comprobarlo.** La fecha del resumen debe corresponder a la ejecución que acabas de iniciar. Si es anterior, revisa los permisos de lectura y el estado de la tarea. Cero detecciones solo cubre el material revisado. Se omite el historial de Git y se aplica un límite de 10 MB por archivo.

Si hay coincidencias, revisa la copia en privado. Si confirmas que se expuso una clave real, revócala en el servicio correspondiente y reemplázala.

## 5. PairDrop

PairDrop sirve para pasar un archivo de un dispositivo a otro mientras ambos tienen el navegador abierto. Por ejemplo, puedes enviar una foto del móvil al PC y aceptar la descarga allí, sin subirla primero a la nube. Para conservar una copia en el servidor y abrirla otro día desde fuera de casa, usa Nextcloud.

![Dos sesiones en el PC y un participante descubierto](../images/capturas/pairdrop.png)

### Enviar un archivo

1. Enciende el CT de PairDrop y conecta ambos dispositivos a la red de casa. Desde Homepage abre PairDrop en el PC mediante HTTP en el puerto 3000 del nodo.
2. En el móvil abre la misma dirección. Si ves el PC, confirma el nombre que aparece en su pantalla, selecciónalo y envía un archivo pequeño de prueba.
3. Si ambas páginas cargan pero no se ven los equipos, crea una sala temporal en el PC. En el móvil elige **Unirse a una sala pública temporal** e introduce las cinco letras. El código de seis cifras es para vincular dispositivos. Si la sala se cierra, crea otra. [Guía de salas de PairDrop](https://github.com/schlagmichdoch/PairDrop#temporary-public-rooms).
4. Acepta la descarga en el destino, abre el archivo y verifica el contenido. Cierra la sala. Dos pestañas o navegadores pueden aparecer como participantes distintos.

### Si el teléfono no consigue abrir la página

En este laboratorio, Android llegaba al PC y el PC llegaba al nodo. El teléfono no podía abrir la dirección del nodo directamente. El [envío verificado de Android a Windows](../tests/README.md) utilizó un reenvío temporal en el PC que aceptaba solo al móvil durante la sesión. Se retiró al terminar. Para repetir ese recorrido hay que habilitar de nuevo el acceso temporal autorizado.

- Con el reenvío activo, el PC conserva la dirección del nodo. El móvil abre la dirección del PC y el puerto temporal. Ambos deben llegar al mismo servidor PairDrop. Si el QR contiene una dirección inaccesible desde el móvil, introduce el código en la página que sí carga.
- Ante `ERR_ADDRESS_UNREACHABLE`, revisa la IP y la puerta de enlace del Wi-Fi. Desactiva los datos móviles durante la prueba y comprueba si la misma IP responde por HTTPS en el puerto 8006. Si aparece una advertencia de certificado, cierra la pestaña sin aceptarla.
- Si fallan ambos puertos, revisa la conexión con el nodo y el aislamiento de clientes Wi-Fi. Si responde Proxmox, revisa el puerto 3000 y el [estado de la redirección](operacion.md). Vuelve a activar los datos al terminar.

## 6. Tailscale

Tailscale conecta los dispositivos autorizados mediante una red privada virtual (VPN). Cuando sales de casa y usas datos móviles, esta conexión permite que tu teléfono llegue al servidor de Nextcloud por su nombre HTTPS. En este laboratorio el acceso remoto se limita a la nube. El panel de Proxmox, el NAS y las demás aplicaciones siguen en la red doméstica.

1. En Windows abre Tailscale desde la bandeja del sistema. En [Android](https://play.google.com/store/apps/details?id=com.tailscale.ipn) abre la aplicación y activa la VPN.
2. Comprueba el estado **Connected** y que el servidor de la nube figure en línea en la misma red privada. No necesitas elegir un nodo de salida.
3. Abre la dirección HTTPS completa de Nextcloud. Usar la IP directamente puede fallar. Si cambias de teléfono, revisa la autorización del nuevo cliente. Si pierdes uno, revoca el dispositivo en Tailscale y sus sesiones en Nextcloud.

**Cómo comprobarlo.** Con el Wi-Fi del teléfono apagado y los datos móviles activos, debes llegar a la pantalla de acceso o a tu sesión de Nextcloud. Para abrir un archivo sigue el [paso 7](#7-nextcloud).

## 7. Nextcloud

Nextcloud es una aplicación para guardar y sincronizar archivos en tu propio servidor. Puedes crear carpetas, subir una foto desde el móvil y abrirla después en el PC aunque el teléfono ya esté apagado. Tailscale aporta la conexión privada y Nextcloud organiza los archivos de tu cuenta. La cuota personal de 200 GiB está separada de las carpetas compartidas del NAS.

[Ver acceso y pruebas HTTPS](../tests/galeria.md) · [Interpretar los avisos internos](../tests/cuarta-ronda.md)

1. Con Tailscale conectado, abre el nombre HTTPS de la nube. Usa tu cuenta diaria, tu contraseña y el código del autenticador. El puerto de diagnóstico se reserva para uso interno.
2. En el móvil entra en **Archivos**, pulsa **+**, crea una carpeta llamada **Prueba** y sube una imagen de ejemplo. Espera a que termine la carga.
3. En el PC abre Nextcloud con la misma cuenta, entra en **Prueba** y abre la imagen. Para usar la [aplicación de Android](https://play.google.com/store/apps/details?id=com.nextcloud.client) pulsa **Iniciar sesión**, escribe el nombre HTTPS completo y autoriza la aplicación en el navegador.
4. Revisa el indicador de almacenamiento. La cuota de **200 GiB** puede aparecer como **200 GB**. Para archivos grandes prueba el cliente de sincronización. El límite por petición y la cuota total son independientes. Mantén otra copia de tus documentos importantes.

**Cómo comprobarlo.** La imagen debe abrirse desde el segundo dispositivo. En el laboratorio se verificaron la lectura y la subida desde Android con datos móviles. También se comprobó en el servidor una subida WebDAV de 136 MiB en 17 partes.

## 8. Semaphore UI

Semaphore UI es una interfaz para organizar tareas de automatización. Ansible ejecuta las instrucciones y el inventario indica en qué equipos se aplican. En el laboratorio, el primer ejercicio consiste en consultar qué sistema operativo usa el propio contenedor. Así puedes practicar cómo seleccionar un destino, repetir la consulta y comprobar su resultado antes de plantearte administrar otros equipos.

1. Inicia el CT de automatización. Para practicar sin enviar contraseñas por HTTP, abre la consola de ese CT en Proxmox. El ejemplo usa la misma cuenta de servicio y el inventario de la [guía de operación](operacion.md#analizador-e-inventario).
2. En la consola del CT, como administrador, consulta los destinos. Los nombres que empiezan por `@` son grupos.

```bash
inv=/var/lib/semaphore/inventario.ini
runuser -u semaphore -- env LC_ALL=C.UTF-8 ansible-inventory -i "$inv" --graph
```

3. Continúa solo si `localhost` es el único equipo. Ejecuta en la misma consola la siguiente consulta de solo lectura.

```bash
runuser -u semaphore -- env LC_ALL=C.UTF-8 ansible localhost \
  -i "$inv" -c local -m ansible.builtin.command -a "uname -s"
```

4. Si dispones de acceso cifrado al panel, entra con la cuenta de Semaphore, abre **Homelab - Ensayo local** y revisa **Inventarios → Solo localhost**. Mantén las credenciales del NAS y la nube fuera de este ejercicio.

**Cómo comprobarlo.** La consola debe mostrar `localhost` y `Linux`. El ensayo consulta el sistema del propio CT con Ansible. El panel sirve para gestionar el inventario y las tareas. No se preparó una plantilla que modifique otros equipos.

## 9. Reactive Resume

Reactive Resume es un editor de currículums que separa el contenido del diseño. Puedes escribir tu experiencia una vez, guardar una versión, probar otra plantilla y comparar el resultado antes de descargarlo. En este laboratorio se practica con un perfil ficticio porque el editor utiliza HTTP local. El PDF conserva la plantilla y el archivo de Word permite seguir editando el texto.

[Edición y exportaciones verificadas](../tests/quinta-ronda.md) · [Capturas](../tests/galeria.md)

1. Inicia el CT del editor y elige **Español**. Utiliza una contraseña exclusiva de prueba.
2. Pulsa **Iniciar sesión** o **Construye tu currículum** para registrarte. Elige **Empezar en blanco**. Para cambiar el título, abre su menú y elige **Rebautizar**.
3. En **Escribir → Lo esencial** completa nombre, título, contacto y ubicación. En **Secciones** añade Resumen, Experiencia y Habilidades. Confirma cada palabra clave con Enter.
4. Para las fechas de Experiencia usa, por ejemplo, `2024-01` y `2026-06`. Espera el aviso **Guardado**. En **Historial de versiones** guarda una primera versión llamada **Base**.
5. En **Diseño → Plantilla**, selecciona **Bronzor** y pulsa **Usar esta plantilla**. En **Revisión** comprueba las fechas y los datos de contacto. El ejemplo superó las 22 comprobaciones.
6. Guarda una segunda versión con otro nombre. Mantén el documento en borrador, cierra sesión, vuelve a entrar y abre **Documentos**.
7. Pulsa **Descargar PDF** para conservar el diseño. Para editarlo en Word abre la flecha contigua y elige **Word (.docx)**.

**Cómo comprobarlo.** Abre el historial y localiza ambas versiones. Comprueba que el PDF conserva la plantilla y que el Word contiene tus secciones. Hazlo antes de apagar el CT.

## 10. UpSnap

UpSnap permite enviar por la red una señal de encendido a un equipo compatible con Wake-on-LAN. Sería útil, por ejemplo, para despertar un PC conectado por cable desde otra habitación. El equipo de destino debe admitir esa función y recibir la señal. Aquí se comprobó la aplicación y su permiso para hacer ping. Queda por probar el encendido de un equipo físico.

1. Arranca el CT y consulta `/api/health` en el servidor de UpSnap. Una respuesta HTTP 200 indica que la aplicación está disponible.
2. Para verificar el permiso de ping, ejecuta estas órdenes en la consola del CT.

```bash
id -g upsnap
sysctl -n net.ipv4.ping_group_range
```

3. Compara el identificador del grupo de UpSnap con los dos extremos del rango. En esta instalación deben coincidir los tres valores. Se verificó el permiso después de reiniciar el CT.
4. Para una futura prueba de encendido, elige un equipo propio con Ethernet y Wake-on-LAN activo en el firmware y en el adaptador. Verifica que la ruta de difusión alcance su segmento. Con acceso cifrado, registra su nombre, IP y MAC.
5. Pon el equipo en suspensión o en un estado de apagado compatible. Envía una señal una sola vez y comprueba físicamente si despierta.

**Cómo comprobarlo.** Una respuesta de ping puede ser imprecisa. Si el equipo no despierta, revisa la configuración de su tarjeta y el recorrido de la señal. El puente de los servicios es interno y UpSnap se apaga junto con Proxmox, de modo que no puede encender su propio anfitrión.

---

[Volver a las tareas](#elige-lo-que-quieres-hacer) · [Qué mantener encendido](gestion-servicios.md) · [Consultar la galería](../tests/galeria.md)
