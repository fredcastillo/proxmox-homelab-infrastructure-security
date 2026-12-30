# Gestión de servicios del homelab

[Inicio](../README.md) · [Manual de uso](servicios.md) · [Comandos de operación](operacion.md) · [Inventario](inventario.md)

## Para qué sirve esta guía

**El objetivo es que la nube y los archivos estén disponibles cuando se necesiten, incluso mientras se utilizan otras aplicaciones del laboratorio.** Los diez servicios comparten un portátil con 4 GiB de RAM y un solo disco. Mantener la nube accesible, terminar una conversión y conservar los cambios de un documento exige coordinar el uso de esos recursos.

Esta guía ayuda a quien administra el homelab a organizar el trabajo diario. Explica qué iniciar para cada tarea, cómo comprobar el resultado desde el dispositivo que se utiliza y cuándo se puede apagar una aplicación sin interrumpir otras sesiones.

**Un ejemplo de uso diario.** Antes de salir de casa, dejas encendido el contenedor de la nube y compruebas desde Android que puedes abrir un documento con Tailscale y datos móviles. Al volver, inicias el editor de CV, guardas una versión y descargas el PDF. Como el editor y la nube se ejecutan en contenedores distintos, puedes apagar el editor al terminar y seguir consultando tus archivos desde el teléfono.

> Para aprender a usar una aplicación, consulta el [manual paso a paso](servicios.md). Para iniciar o detener un contenedor desde Proxmox, consulta los [comandos de operación](operacion.md). Aquí encontrarás los criterios para saber cuándo hacerlo y qué resultado comprobar.

## 1. Qué mantener disponible

Los diez servicios se distribuyen entre siete contenedores LXC, identificados como **CT** en Proxmox. Cada CT agrupa aplicaciones que arrancan y se detienen juntas. Los siete tienen arranque manual. Después de reiniciar el servidor hay que iniciar los que se vayan a utilizar.

| Necesidad | Qué debe estar activo | Cuándo se puede apagar |
|---|---|---|
| Consultar archivos desde fuera de casa | Nodo, CT de la nube con Tailscale y Nextcloud, y Tailscale en el teléfono o PC | Cuando ya no se necesite acceso remoto y hayan terminado las sincronizaciones |
| Usar el panel, convertir un documento o transformar datos | CT del portal con Homepage, OmniTools y BentoPDF. Para Word a PDF también se necesita el iniciador del PC | Cuando finalicen las conversiones y ya no se use ninguna de las tres aplicaciones |
| Transferir archivos en casa | CT de PairDrop y los dos navegadores conectados al mismo servicio | Después de aceptar la transferencia y abrir el archivo en el destino |
| Revisar un proyecto | CT de análisis con OliveTin y Gitleaks | Cuando termine el análisis y se haya consultado el resumen de esa ejecución |
| Practicar con Ansible, editar un CV o consultar UpSnap | El CT correspondiente a la tarea. Cada aplicación tiene el suyo | Al terminar el trabajo, guardar los cambios y comprobar el resultado |

**Homepage es un directorio de enlaces.** Una tarjeta puede aparecer aunque su aplicación esté apagada. También se puede acceder directamente a Nextcloud con su nombre HTTPS sin iniciar el portal.

El NAS conserva su propio contenedor y sus permisos. Se administra por separado. Un cambio en el editor, el portal o la nube no requiere detener Samba.

## 2. Cómo organizar una sesión de trabajo

### Al arrancar el nodo

1. Comprueba que el almacenamiento está disponible y revisa el estado de los invitados. Identifica el NAS y los contenedores nuevos en el [inventario](inventario.md).
2. Inicia la nube si se necesita acceso desde fuera. Comprueba desde un cliente autorizado que puedes abrir una carpeta y descargar un archivo de referencia.
3. Inicia el portal si vas a utilizar las herramientas locales. Confirma que aparecen sus ocho enlaces.
4. Activa las demás funciones según el trabajo previsto. Si una aplicación tarda en responder, espera a que el invitado obtenga su dirección de red y comprueba sus dependencias.

### Durante el trabajo

El nodo dispone de 3.805 MiB de memoria utilizable. El editor de CV puede consumir hasta 1.536 MiB. Antes de arrancarlo, revisa la memoria disponible y si hay transferencias, conversiones o análisis en curso. Si el disco ya está ocupado, deja terminar la tarea activa antes de añadir otra carga intensa.

![Límites de memoria por combinación de servicios, incluido el NAS](../images/memoria.svg)

Las barras suman los **límites configurados**. Para conocer el consumo durante una sesión, consulta en el nodo `free -m` y `vmstat 2 5`. Si las muestras sucesivas muestran movimiento de páginas hacia el intercambio y aumenta la espera de disco, pospón el siguiente trabajo. Una cifra de intercambio ocupado por sí sola no indica que el nodo esté paginando en ese momento.

### Al terminar

Guarda los cambios, abre la descarga o comprueba el resumen de la tarea. Espera a que terminen las escrituras y apaga de forma ordenada el CT que se inició bajo demanda. Si la nube debe seguir disponible, confirma el acceso desde el teléfono antes de salir de casa.

## 3. Cómo comprobar cada servicio

Un contenedor puede estar en ejecución mientras la aplicación todavía arranca. Para dar el servicio por disponible, comprueba la tarea que una persona necesita completar. Usa archivos de ejemplo y cuentas de ensayo en los paneles de la LAN que utilizan HTTP.

| Servicio | Comprobación | Resultado que confirma la función |
|---|---|---|
| Homepage | Abrir el panel desde el PC | Aparecen las ocho tarjetas y el enlace de la aplicación activa lleva al destino correcto |
| OmniTools | Convertir una lista de objetos JSON y descargar el CSV | La cabecera y las filas coinciden con la muestra |
| BentoPDF | Seleccionar un DOCX de referencia desde el iniciador del PC y convertirlo | El PDF descargado se abre y conserva las páginas, el orden y los acentos |
| OliveTin y Gitleaks | Ejecutar la acción fija sobre una copia de trabajo | El resumen corresponde a la ejecución actual y omite los valores sensibles |
| PairDrop | Enviar un archivo pequeño entre dos navegadores | El receptor acepta el envío y abre el archivo correcto |
| Tailscale | Conectar el cliente y abrir el nombre privado de la nube | El nombre se resuelve y el navegador valida el certificado HTTPS |
| Nextcloud | Entrar con la cuenta diaria, subir una muestra y descargarla | La cuenta puede recuperar el archivo y abrirlo |
| Semaphore UI | Revisar el inventario de Ansible y consultar el sistema local | Solo figura `localhost` y `uname -s` devuelve `Linux` |
| Reactive Resume | Guardar una versión, cerrar sesión, volver a entrar y exportar | El borrador reaparece con los cambios y el PDF se abre |
| UpSnap | Consultar `/api/health` y comprobar el permiso de ping del servicio | La aplicación responde 200 y el servicio puede hacer ping a la interfaz local con los permisos de su grupo |

La tabla define qué comprobar en cada sesión. El [registro de pruebas](../tests/README.md) recoge los resultados obtenidos en esta instalación y el alcance de cada ensayo.

## 4. Mantenimiento y cambios

### Rutina recomendada

| Momento | Qué revisar | Para qué sirve |
|---|---|---|
| Después de arrancar | Estado del almacenamiento, CT necesarios y acceso desde el cliente | Confirmar que las funciones previstas están disponibles |
| Antes de una tarea pesada | RAM disponible, intercambio activo y espera de disco | Elegir un momento en que el nuevo trabajo no retrase otras tareas |
| Cada semana | Espacio del sistema de archivos, datos y metadatos de LVM, cron de Nextcloud, certificados y avisos nuevos | Detectar crecimiento sostenido o una tarea que ha dejado de ejecutarse |
| Después de actualizar | Versión, permisos, rutas y tarea de usuario | Comparar con la última comprobación correcta y registrar el cambio |

### Ejemplo de mantenimiento de la nube

La cuenta diaria dispone de **200 GiB** en un volumen de **240 GiB**. Para saber cuánto puede crecer la nube hay que mirar tres cifras distintas. La cuota indica cuánto puede utilizar la cuenta. El espacio libre de ext4 también refleja el sistema, la base de datos y las versiones. La ocupación del pool LVM-thin indica cuánto almacenamiento físico consumen en conjunto los invitados.

Registra las tres lecturas en la misma fecha. Si baja el espacio de ext4 mientras la cuota apenas cambia, revisa las versiones, la papelera y los datos del sistema antes de ampliar el volumen. El [desglose de almacenamiento](arquitectura.md) muestra las mediciones iniciales y la [guía de operación](operacion.md) incluye los comandos.

### Antes de actualizar una aplicación

1. Anota la versión actual y, si usa una imagen de contenedor, su identificador exacto. Localiza los volúmenes persistentes y comprueba si la actualización migra la base de datos.
2. Elige una tarea de la tabla anterior y ejecútala antes del cambio. En Reactive Resume, por ejemplo, guarda y vuelve a abrir un borrador de ensayo.
3. Define cómo recuperar la versión anterior y sus datos. Si hay una migración irreversible sin recuperación verificada, aplaza el cambio.
4. Actualiza una sola función y repite la misma tarea. Si el resultado cambia de forma inesperada, detén el despliegue y conserva los registros. Volver a la imagen previa requiere que siga siendo compatible con los datos.
5. Registra la versión final y el resultado en el [historial técnico](../CHANGELOG.md).

## 5. Si una tarea deja de funcionar

Primero identifica la tarea interrumpida, los dispositivos afectados y si existe riesgo para los datos. La prioridad depende del impacto. Una herramienta apagada cuando nadie la necesita es un estado previsto.

| Prioridad | Cuándo usarla | Primera actuación | Cuándo cerrar |
|---|---|---|---|
| P1 · Datos o acceso comprometidos | Errores de escritura, disco inestable o pérdida de control de una sesión | Detener las escrituras no esenciales o revocar la sesión afectada y preservar los registros | Se contuvo el riesgo, se determinó el alcance y se comprobó la integridad de los datos afectados |
| P2 · Función esencial interrumpida | La nube o el almacenamiento necesario dejan de estar disponibles | Delimitar si falla un cliente, la red o el servidor | El cliente vuelve a completar la tarea esencial |
| P3 · Herramienta local afectada | Una conversión, un enlace o una exportación falla de forma aislada | Revisar el CT, el proceso y la muestra de referencia | Se repite la tarea y se valida la salida |

Los ajustes de diseño y las ampliaciones previstas se gestionan como cambios planificados. Estas prioridades ordenan la atención dentro del laboratorio y no implican plazos de resolución garantizados.

<details>
<summary><strong>La nube no abre desde fuera de casa</strong></summary>

1. Comprueba que el nodo y el CT de la nube estén encendidos. Revisa la conexión de Tailscale en el cliente y utiliza el nombre HTTPS completo.
2. Si falla el nombre, revisa la conexión privada y la resolución DNS. Si aparece un error de certificado, conserva la validación TLS y comprueba que estás usando el nombre correcto.
3. Desde la estación autorizada ejecuta [comprobar-nube.ps1](../scripts/comprobar-nube.ps1). Anota la primera ruta que difiere del resultado previsto y la hora.
4. Si HTTPS responde, revisa `occ status`, MariaDB, cron y el espacio libre. Tras la intervención, vuelve a descargar el archivo de referencia desde el dispositivo afectado.

</details>

<details>
<summary><strong>El portal abre, pero una tarjeta no responde</strong></summary>

Comprueba si el CT de destino está activo. Si fallan varios enlaces locales, revisa la ruta del PC al puente interno. Si solo falla la nube, comprueba Tailscale.

En PairDrop distingue la carga de la página, el descubrimiento del destinatario y la recepción del archivo. El [diagnóstico de la LAN](../tests/README.md) explica cómo se comprobó cada tramo y cuándo se utilizó el acceso temporal desde el PC.

</details>

<details>
<summary><strong>Una carga falla aunque quede cuota disponible</strong></summary>

Revisa la cuota de la cuenta, el espacio libre de ext4 y la ocupación de datos y metadatos de LVM. Identifica el cliente y el tipo de subida. El formulario web y WebDAV por partes tienen límites distintos.

Repite con una muestra pequeña. La [prueba de 17 partes](../tests/segunda-ronda.md) permite contrastar el comportamiento del servidor. Conserva los datos originales mientras investigas la causa.

</details>

<details>
<summary><strong>El nodo se vuelve lento durante una exportación</strong></summary>

Compara las lecturas de memoria y disco con las del inicio de la sesión. Deja terminar las escrituras, guarda el borrador y apaga únicamente el invitado bajo demanda que haya terminado su trabajo. Repite la medición y abre el archivo exportado antes de dar la tarea por finalizada.

</details>

## 6. Continuidad y recuperación de datos

El NAS y la nube tienen volúmenes separados sobre un mismo HDD. Una avería física puede afectar a ambos. **La recuperación desde una copia independiente aún no se ha verificado.** El procedimiento siguiente describe cómo preparar esa validación.

1. Identifica los datos persistentes de cada aplicación en el [inventario de operación](operacion.md). Elige un destino independiente del disco del nodo.
2. Para Nextcloud conserva juntos la configuración, los datos, los componentes personalizados y la base de datos según la [guía del proyecto](https://docs.nextcloud.com/server/stable/admin_manual/maintenance/backup.html). En Samba conserva también las identidades y los permisos.
3. Restaura primero en un entorno aislado. Verifica la base de datos, los permisos de una cuenta ordinaria y la descarga de un archivo conocido.
4. Registra la fecha del último dato recuperado y el tiempo transcurrido hasta completar la tarea. Estas medidas permiten estimar la pérdida de información y la duración de una interrupción.

## Registro de una intervención

Conserva los detalles de administración en el registro privado. Para documentar el resultado en el repositorio, usa una muestra ficticia e imágenes sin datos de acceso.

```text
Fecha y zona horaria
Servicio y versión
Tarea prevista y resultado inicial
Alcance e impacto
Último cambio conocido
Acción realizada y criterio de reversión
Tarea repetida desde el cliente y resultado final
Evidencia anonimizada
Responsable y fecha de cierre
```
