# Cómo usar los diez servicios

[Inicio](../README.md) · [Pruebas](../tests/README.md) · [Comandos de operación](operacion.md)

**Para entrar desde fuera de casa**, usa Tailscale y Nextcloud, secciones 6 y 7. **Para trabajar en casa**, empieza por Homepage en el PC autorizado. El NAS independiente se sigue usando como antes.

## Antes de entrar

1. Comprueba que el servidor está encendido. Después de arrancar el nodo, los siete contenedores nuevos esperan un inicio manual.
2. En Proxmox, elige el contenedor correspondiente y pulsa **Iniciar** si está apagado. Espera a que cargue la aplicación. Si la primera petición falla, revisa su estado antes de volver a empezar.
3. Deja la nube en marcha si vas a necesitarla fuera de casa. Arranca solo uno de los servicios bajo demanda a la vez. Al terminar, guarda el trabajo, espera a que terminen las tareas y pulsa **Apagar** en ese contenedor.
4. Usa archivos ficticios en las páginas locales servidas por HTTP. Para contraseñas, CV reales y documentos sensibles utiliza un acceso cifrado y verificado. Los paneles locales de este laboratorio usan HTTP.

## 1. Homepage

![Panel de ocho accesos](../images/capturas/portal.png)

1. Abre el panel desde el PC de la red local.
2. Selecciona la tarjeta del servicio que quieras utilizar. El panel contiene ocho enlaces y no puede arrancar los contenedores.
3. Si solo falla una tarjeta, comprueba el invitado correspondiente. Si fallan todas, comprueba la ruta de tu PC al puente del laboratorio. La nube también necesita Tailscale.

## 2. OmniTools

1. Elige **JSON Tools → JSON to CSV**.
2. Pulsa **Array of objects** para cargar el ejemplo. En **Output CSV** deben aparecer tres filas bajo `name,age,city`.
3. Para repetirlo con tus propias muestras, sustituye el JSON por una lista de objetos. Por ejemplo, `[{"archivo":"Ensayo","paginas":2}]`.
4. Elige el separador, deja activada la fila de encabezado y pulsa **Download**. Al importar el CSV en tu hoja de cálculo, elige ese mismo separador.

## 3. BentoPDF

[Pasos y resultados](../tests/quinta-ronda.md) · [Capturas](../tests/galeria.md)

**DOCX a PDF desde el navegador**

1. Arranca la sesión local con las [rutas preparadas y los motores instalados](../scripts/README.md). En la consola del PC usa el comando de abajo. Mantén la ventana abierta durante la conversión.
2. Selecciona un DOCX de confianza de hasta 20 MiB. Pulsa **Convertir a PDF**. Debe aparecer **Convirtiendo DOCX en este PC** y el tiempo transcurrido.
3. Espera el aviso de éxito, busca el archivo en Descargas y abre el PDF. Comprueba acentos, páginas y tablas. Si has reiniciado el iniciador, recarga la pestaña con Ctrl+F5.
4. Para cerrar la sesión local pulsa Ctrl+C. El límite predeterminado es de 45 minutos. El motor procesa un documento a la vez.

```powershell
python.exe -I -X utf8 .\scripts\bento-local.py $Servidor $Manifiesto --motor $Motor --docx $Motores --abrir-word
```

Usa solo DOCX en la selección. Si mezclas documentos de otro tipo se activa el motor original del navegador. El servicio de la LAN conserva su comportamiento anterior. El selector local de PowerShell sigue disponible como alternativa.

**PDF a Word en el navegador.**

Inicia el [servidor local con recursos verificados](../tests/cuarta-ronda.md) y abre la dirección de PDF a Word que muestra en la consola.

1. Conserva el PDF original y selecciona una copia de prueba sin información privada.
2. Pulsa **Convertir a DOCX** y espera el aviso de éxito. Abre el DOCX descargado y revisa los saltos de párrafo.
3. Abre ambos archivos y compara el número de páginas, la negrita, los acentos, el ancho de las columnas y los saltos de párrafo. En los ensayos dos tablas sobrevivieron, pero cuatro párrafos se convirtieron en dos.
4. Si el navegador indica un problema de aislamiento o de `SharedArrayBuffer`, evita desactivar sus protecciones. Para documentos complejos, exporta desde LibreOffice Writer o utiliza Word para abrir el PDF si ya dispones de licencia.

**Conversión local opcional.** Con las [dependencias del ensayo](../tests/README.md) ya instaladas, abre PowerShell en la raíz del repositorio. Escribe la ruta absoluta, sin comillas, de un DOCX o PDF propio y de confianza. El comando genera un archivo junto al original con el sufijo `-exportado.pdf` o `-editable.docx`. Si ya existe, detiene la operación. Los motores pueden requerir recursos adicionales.

```powershell
$archivo = Read-Host 'Ruta completa del DOCX o PDF'
node.exe .\scripts\convertir.cjs $archivo
```

## 4. OliveTin y Gitleaks

1. Escoge una copia de los archivos de un proyecto propio. El operador debe colocarla en `/srv/entrada` del CT de análisis. La cuenta `olivetin` necesita lectura, sin escritura. No montes el NAS ni incluyas claves de acceso para descargar repositorios.
2. Abre OliveTin y pulsa **Revisar proyectos con Gitleaks**. La acción analiza todos los archivos admitidos de la carpeta, sin ejecutar el proyecto.
3. Espera a que termine. Consulta el resumen en `/var/lib/olivetin/resumen.json` desde la consola privada del invitado. Se regenera en cada ejecución.
4. Si hay detecciones, revisa la copia en privado. Si se confirma una clave expuesta, revócala en el servicio correspondiente y reemplázala. Un resumen limpio solo cubre el material analizado. Se omite el historial de Git y se aplica un límite de 10 MB por archivo.

## 5. PairDrop

![Dos sesiones en el PC y un participante descubierto](../images/capturas/pairdrop.png)

En este laboratorio, el teléfono llega al PC y el PC llega al nodo. El teléfono sigue sin abrir directamente la IP del nodo. La prueba de envío usó dos direcciones para acceder al mismo servidor. El reenvío temporal ya se cerró. El reenvío se limita a un cliente, una interfaz y un intervalo de tiempo.

1. Enciende el contenedor de PairDrop y conecta ambos equipos al Wi-Fi doméstico. Abre PairDrop en el PC desde Homepage con HTTP y el puerto 3000 del nodo.
2. Si el móvil alcanza el nodo, prueba esa misma dirección. Para repetir la ruta que funcionó, necesitas un reenvío local temporal en la estación que solo acepte al teléfono y apunte a PairDrop. Una vez activo, abre la dirección del PC en Chrome del teléfono. Usa el puerto indicado para esa sesión. El QR que genera el navegador conserva la dirección en la que se creó la sala. Si esa dirección falla desde el teléfono, introduce el código en la página que sí ha cargado.
3. Si ves el otro equipo, selecciona su nombre directamente. Si no aparece, crea una sala temporal en el PC y mantén la pestaña abierta. En el móvil elige **Unirse a una sala pública temporal** y escribe las cinco letras del PC. Si el navegador pierde la conexión y la sala queda vacía, crea una sala nueva. El código de seis cifras corresponde a la vinculación de dispositivos. [Guía del proyecto PairDrop](https://github.com/schlagmichdoch/PairDrop#temporary-public-rooms).
4. Dos navegadores en el PC pueden aparecer como dos participantes. Verifica el destinatario antes de enviar una muestra pequeña. Acepta la transferencia en el otro equipo y abre el archivo. Cierra la sala y comprueba al terminar que se retiró el acceso temporal. Se completó el [envío de Android a Windows](../tests/README.md) con esta ruta.

**Si Chrome muestra `ERR_ADDRESS_UNREACHABLE`**, comprueba primero la dirección y la puerta de enlace del Wi-Fi. Prueba con los datos móviles apagados. Desde la red de casa comprueba si responde la misma IP por HTTPS en el puerto 8006. Si aparece una advertencia de certificado, ya tienes evidencia de respuesta y puedes cerrar la pestaña sin aceptarla. Si fallan ambos puertos, revisa la conectividad con el nodo y la posible separación de clientes Wi-Fi. Si responde el panel, revisa el puerto 3000 y el [estado de la redirección](operacion.md). Restaura los datos móviles tras la prueba.

## 6. Tailscale

1. En Windows, abre Tailscale desde la bandeja del sistema. En [Android](https://play.google.com/store/apps/details?id=com.tailscale.ipn), abre la aplicación y activa la conexión VPN.
2. Comprueba **Connected** y que el servidor de la nube figure conectado en la misma red privada. No hace falta elegir un nodo de salida.
3. Abre el nombre HTTPS completo de la nube. Si usas la IP directamente, la conexión puede fallar. La autorización de red y la cuenta de Nextcloud son pasos independientes.
4. Si cambias de teléfono, revisa la autorización del cliente nuevo antes de usarlo. Si pierdes un dispositivo, revoca el equipo en Tailscale y sus sesiones en la sección de seguridad de Nextcloud.

## 7. Nextcloud

[Ver acceso y pruebas HTTPS](../tests/galeria.md) · [Interpretar los avisos internos](../tests/cuarta-ronda.md)

En el uso diario sigue entrando por el nombre HTTPS de la nube. El puerto de diagnóstico es interno.

Desde Android se verificó la lectura y la subida de una foto con datos móviles. Además se comprobó una subida WebDAV de 136 MiB en 17 partes desde el servidor.

1. Con Tailscale conectado, abre la dirección HTTPS de la nube. Accede con tu usuario diario, la contraseña actual y el código del autenticador.
2. En **Archivos**, pulsa **+** para crear una carpeta o subir un documento.
3. Para usar la [app de Nextcloud en Android](https://play.google.com/store/apps/details?id=com.nextcloud.client), pulsa **Iniciar sesión**, escribe el nombre HTTPS completo y autoriza la aplicación en el navegador. Vuelve a la app y abre la carpeta.
4. Revisa el indicador de almacenamiento en Archivos. La cuota es **200 GiB** y puede aparecer como **200 GB**. Para archivos grandes prueba el cliente de sincronización. La cuota total y los límites de una subida individual son independientes. Conserva otra copia de los documentos importantes.

## 8. Semaphore UI

1. Inicia el CT de automatización. Para verificar el despliegue sin enviar contraseñas por HTTP, utiliza la [consulta de inventario](operacion.md) desde la consola del nodo.
2. Con acceso cifrado disponible, entra en el panel con la cuenta propia de Semaphore y selecciona **Homelab - Ensayo local**.
3. Abre **Inventarios → Solo localhost** y confirma que solo se incluye el propio invitado. No hay que registrar credenciales del NAS, de la nube ni de otros equipos.
4. Para el primer ensayo, usa el comando de consulta de la guía de operación. La salida debe incluir `Linux`. No se preparó una plantilla que modifique otros equipos. Cierra la sesión y apaga el CT si ya terminaste.

## 9. Reactive Resume

[Edición y exportaciones verificadas](../tests/quinta-ronda.md) · [Capturas](../tests/galeria.md)

1. Inicia el invitado del editor y elige Español. El acceso actual de la LAN es HTTP. Usa un perfil ficticio y una contraseña exclusiva de prueba.
2. Pulsa Iniciar sesión o Construye tu currículum para registrarte. En el panel pulsa Empezar en blanco. Para cambiar el nombre, abre el menú del título y elige Rebautizar.
3. En Escribir → Lo esencial completa nombre, título, contacto y ubicación. Vuelve a Secciones para añadir Resumen, Experiencia y Habilidades. Confirma cada palabra clave con Enter.
4. En Experiencia usa el formato 2024-01 para el inicio y 2026-06 para el fin. El editor muestra los meses en español. Comprueba que figura Guardado.
5. En Diseño → Plantilla selecciona Bronzor o la que prefieras y pulsa Usar esta plantilla. En Revisión comprueba las fechas y los datos de contacto. En el ejemplo pasaron las 22 comprobaciones.
6. Abre Historial de versiones, escribe un nombre y pulsa Guardar versión. Mantén el documento en borrador. Para comprobar el guardado, cierra sesión, vuelve a entrar y abre Documentos.
7. Pulsa Descargar PDF para conservar la plantilla. Para editar en Word usa la flecha contigua y elige Word (.docx). El DOCX tiene otra distribución. Abre la descarga y comprueba el resultado antes de apagar el invitado.

## 10. UpSnap

El grupo del servicio puede usar ping dentro del invitado. La comprobación se repitió tras reiniciar. El servicio se ejecuta sin capacidades adicionales. Para encender otro equipo, la red también debe permitir que el paquete de activación llegue a su tarjeta.

1. Arranca el CT y consulta **/api/health**. Si responde con estado 200, la aplicación está disponible.
2. Antes de configurar un equipo, confirma que admite Wake-on-LAN, que está conectado al segmento apropiado y que se habilitó la función en su firmware y adaptador.
3. Cuando tengas acceso cifrado y una ruta de difusión comprobada, añade solo un equipo propio con su nombre, IP y MAC. Guarda el registro.
4. Con el equipo preparado y suspendido o apagado en un estado compatible, pulsa la acción de encendido una vez y verifica físicamente el resultado. El estado del ping puede ser impreciso.
5. Si no responde, revisa la topología antes de cambiar permisos. El puente de los servicios es interno. UpSnap se apaga junto con el nodo y no puede encender ese mismo anfitrión. Apaga el CT al terminar.
