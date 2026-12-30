# Operación del laboratorio

[Inicio](../README.md) · [Recursos](arquitectura.md) · [Pruebas reproducibles](../tests/README.md) · [Uso diario](servicios.md)

## Qué se instaló y en qué orden

1. Se inventariaron los invitados, el disco, el pool, los montajes del NAS y la red. Se conservó la VM existente apagada. El volumen de datos de Samba quedó en su invitado original.
2. Se crearon siete LXC Debian 13.6 sin privilegios sobre el puente interno. Se asignaron los [límites por función](arquitectura.md), con 256 MiB de intercambio por CT y arranque manual. Se usaron `nesting` y `keyctl`. No se compartieron volúmenes del NAS ni su árbol de archivos.
3. En cada CT nuevo se configuró el filtro de red antes de iniciar los servicios. Se desactivó el SSH del invitado. Se corrigió una carrera de arranque esperando la dirección de red en los servicios afectados.
4. Se desplegaron el portal, el análisis, la transferencia y los tres servicios bajo demanda. Se probaron por separado para limitar la presión sobre el disco y la memoria.
5. Se configuró la nube con almacenamiento propio. Se validó WebDAV, se conectó Tailscale y se verificó HTTPS desde Windows y Android. Se amplió el disco tras revisar la capacidad física y lógica.
6. Se comprobó el apagado y arranque de cada CT. Se mantuvieron activos el portal, el analizador, PairDrop y la nube junto al NAS. No se reinició el anfitrión.
7. Se habilitó la redirección de PairDrop en el Wi-Fi del nodo y se actualizó el enlace en Homepage. La aplicación y el panel siguieron activos.

Esta guía reproduce la operación de un despliegue existente. Los archivos de claves, credenciales, inventarios reales y reglas específicas de cada red se mantienen fuera del repositorio.

## Acceso Wi-Fi de PairDrop

Desde la shell del nodo, consulta la unidad y el contador de conexiones antes y después de abrir una pestaña nueva desde el móvil.

```bash
systemctl is-enabled homelab-pairdrop-lan.service
systemctl is-active homelab-pairdrop-lan.service
nft list chain ip homelab_pairdrop_lan entrada
```

La unidad debe aparecer como `enabled` y `active`. El contador de la regla de destino es compartido. Para interpretar una variación, evita abrir otras conexiones durante la prueba. Una sesión ya abierta puede reutilizar la conexión. Comprueba además que el invitado está en marcha y que el [ensayo de señalización](../tests/README.md) funciona por la IPv4 Wi-Fi desde la estación.

## Antes de operar

En la **Shell del nodo Proxmox**, consultar la lista y confirmar el nombre de cada invitado. Las variables se introducen de forma interactiva para evitar apuntar por error a otro equipo. Elegir un único CT nuevo.

```bash
pct list
qm list
pvesm status
lvs --noheadings -o lv_name,lv_size,data_percent,metadata_percent pve/data
free -m
cat /proc/pressure/io
read -rp 'Número de CT del servicio que quieres consultar: ' CT
pct status "$CT"
pct config "$CT" | grep -E '^(hostname|cores|memory|swap|rootfs|onboot|unprivileged):'
```

El nombre del pool corresponde a este laboratorio. Las salidas de inventario se quedan en la consola privada. Si el nodo tiene mucha espera de disco o intercambio en aumento, dejar terminar la actividad antes de iniciar otra aplicación. El intercambio ocupado por sí solo no describe la actividad actual.

## Iniciar y detener un servicio bajo demanda

Después de confirmar el CT correcto, si está apagado, iniciar y esperar que se obtenga la dirección. Volver a comprobar el estado si el primer acceso tarda.

```bash
pct start "$CT"
pct status "$CT"
pct exec "$CT" -- free -m
pct exec "$CT" -- systemctl --failed --no-pager
pct exec "$CT" -- nft list table inet homelab
```

En los invitados con Docker, consultar las versiones activas y el consumo sin volcar variables de entorno.

```bash
pct exec "$CT" -- docker ps --format '{{.Names}} {{.Image}} {{.Status}}'
pct exec "$CT" -- docker stats --no-stream --format '{{.Name}} {{.MemUsage}}'
```

Al terminar, guardar los cambios y comprobar que ya no hay trabajos ni transferencias. Para apagar únicamente el invitado que se encendió bajo demanda, usar el apagado ordenado.

```bash
pct shutdown "$CT" --timeout 90
pct status "$CT"
```

Si sigue activo, revisar su consola antes de reintentar. No forzar el apagado. Un reinicio del nodo deja los siete invitados nuevos a la espera de arranque manual.

## Verificar la nube

Desde la Shell del nodo, consultar con el identificador real del CT de Nextcloud y el usuario ordinario. En la salida de `occ status` comprobar `installed: true`, `maintenance: false` y `needsDbUpgrade: false`.

```bash
read -rp 'CT de Nextcloud: ' CT_NUBE
read -rp 'Usuario ordinario de Nextcloud: ' CUENTA
pct status "$CT_NUBE"
pct exec "$CT_NUBE" -- systemctl is-active mariadb apache2 cron tailscaled
pct exec "$CT_NUBE" -- df -B1 -T /srv/nube
pct exec "$CT_NUBE" -- tailscale serve status
occ_nube() {
    pct exec "$CT_NUBE" -- runuser -u www-data -- php /var/www/nextcloud/occ "$@"
}
occ_nube status
occ_nube user:setting "$CUENTA" files quota
occ_nube twofactorauth:state "$CUENTA"
```

La cuota se verificó como **200 GB** en la aplicación y **214 748 364 800 bytes** tras interpretarla. El segundo factor activo es TOTP. El destino local de Serve es el puerto **8082** de loopback, donde se verifica identidad, dirección de cliente, dominio y esquema. Mantener el puerto 8080 reservado para diagnóstico interno. No conectar Serve a ese puerto.

Para verificar la ruta desde un cliente Windows autorizado, seguir la [prueba HTTPS](../tests/README.md). La subida por formulario en Apache tiene un límite PHP de 128 MiB por archivo y 130 MiB por petición POST. El ensayo no determinó el tamaño máximo por WebDAV ni por [subidas en partes](https://docs.nextcloud.com/server/stable/admin_manual/configuration_files/big_file_upload_configuration.html).

En la misma sesión de Shell se pueden confirmar los [ajustes de la segunda ronda](../tests/segunda-ronda.md) sin cambiar ningún valor.

```bash
occ_nube config:app:get files mimetype_version
occ_nube config:system:get maintenance_window_start
pct exec "$CT_NUBE" -- mariadb --batch --skip-column-names -e 'SELECT @@global.innodb_log_file_size'
occ_nube setupchecks
```

En esta instalación se obtuvieron 35.0.4.3, 16 y 134217728 respectivamente. El registro de recuperación de MariaDB se guardó también en un archivo de configuración del servidor. Si el equipo deja de encenderse durante la ventana prevista, cambiarla a una franja habitual de cuatro horas. La hora de inicio se expresa en UTC.

Para revisar el permiso de UpSnap desde la consola del invitado, comparar `id -g upsnap` con los dos números de `sysctl -n net.ipv4.ping_group_range`. Los tres deben coincidir. Si no coinciden, revisar la configuración de ese CT antes de intentar el encendido. No conceder el permiso a todos los usuarios del nodo.

### Registro de la ampliación ya terminada

El pool tenía 797,72 GiB y los volúmenes inventariados sumaban 458 GiB. En el panel de Proxmox se seleccionó el disco raíz de la nube y se añadieron **216 GiB una sola vez**. La tarea devolvió `TASK OK` y ext4 informó de 62 914 560 bloques de 4096 bytes. La suma de asignaciones quedó en 674 GiB.

Las órdenes siguientes documentan el tamaño final absoluto y la cuota equivalente. Se dejan comentadas porque el volumen ya tiene el tamaño objetivo. La cuota se aplicó originalmente mediante la API de usuario de Nextcloud. Volver a medir y verificar la cuenta antes de cualquier cambio.

```bash
# pct resize "$CT_NUBE" rootfs 240G
# occ_nube user:setting "$CUENTA" files quota '200 GB'
```

La [operación de ampliación de Proxmox](https://github.com/proxmox/pve-container/blob/master/src/PVE/API2/LXC.pm) no sirve para reducir el disco. Para reducirlo habría que planificar una migración, disponer de una copia verificada y comprobar los datos antes de retirar el volumen anterior. Ajustar la cuota de un usuario no reduce el volumen del CT.

## Analizador e inventario

Usar el **CT de OliveTin** para el primer bloque. El informe se regenera al ejecutar el análisis. Comprobar los permisos antes de añadir una copia de un proyecto propio. No ejecutar código del proyecto.

```bash
read -rp 'CT de OliveTin: ' CT_ANALISIS
pct exec "$CT_ANALISIS" -- stat -c '%U %G %a' /srv/entrada
pct exec "$CT_ANALISIS" -- runuser -u olivetin -- test -r /srv/entrada
pct exec "$CT_ANALISIS" -- runuser -u olivetin -- test ! -w /srv/entrada
pct exec "$CT_ANALISIS" -- runuser -u olivetin -- /usr/bin/python3 -I /usr/local/bin/revisar-entrada
pct exec "$CT_ANALISIS" -- cat /var/lib/olivetin/resumen.json
```

En el **CT de Semaphore**, con el invitado encendido, limitar el inventario y la consulta al propio contenedor. Ante un inventario distinto, detener la prueba y revisarlo.

```bash
read -rp 'CT de Semaphore: ' CT_AUTO
pct exec "$CT_AUTO" -- systemctl is-active semaphore
pct exec "$CT_AUTO" -- runuser -u semaphore -- env LANG=C.UTF-8 LC_ALL=C.UTF-8 ansible-inventory -i /var/lib/semaphore/inventario.ini --graph
```

Tras confirmar que solo figura `localhost`, consultar el nombre del núcleo.

```bash
pct exec "$CT_AUTO" -- runuser -u semaphore -- env LANG=C.UTF-8 LC_ALL=C.UTF-8 ansible localhost -i /var/lib/semaphore/inventario.ini -c local -m ansible.builtin.command -a 'uname -s'
```

## Persistencia y recuperación

| Componente | Qué conservar | Cómo volver a comprobarlo |
|---|---|---|
| Portal y utilidades | YAML del portal en `/srv/homepage` e imágenes fijadas | Ver ocho enlaces y repetir el ejemplo JSON |
| Analizador | Configuración, acción fija e informe en `/var/lib/olivetin` | Verificar usuario limitado y resumen sin valores |
| PairDrop | Configuración del servidor de señalización | Repetir el ensayo entre dos clientes |
| Nube | Configuración, datos en `/srv/nube`, MariaDB, estado de Tailscale | Consultar cuota y TOTP, repetir HTTPS y descargar un archivo de ensayo |
| Semaphore | SQLite e inventario de ensayo | Verificar el proyecto y consultar `localhost` |
| CV | Volúmenes de PostgreSQL, Redis y archivos de la aplicación | Revisar salud y ejecutar el ensayo de PDF |
| UpSnap | Base local de `/var/lib/upsnap` | Consultar la ruta `/api/health` con el CT activo |

En caso de incidencia, aislar solo la aplicación afectada, conservar sus volúmenes y revisar el último cambio. El apagado ordenado permite dejar de prestar el servicio. Para recuperar datos perdidos se necesita una copia independiente. Esta fase no incluyó copia nueva ni restauración.
