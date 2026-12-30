# Montaje por etapas

[Inicio](../README.md) · [Equipo y versiones](inventario.md) · [Comandos por función](operacion.md) · [Herramientas](../scripts/README.md)

Esta guía recoge el orden utilizado y los puntos de decisión al adaptar el diseño a otro nodo. Los ejemplos de inspección se ejecutan desde la consola del hipervisor. Las aplicaciones se instalan dentro de los invitados. Las direcciones, contraseñas, certificados y filtros dependen de cada red.

## 1 · Identificar qué hay que conservar

```bash
pveversion
pct list
qm list
pvesm status
free -m
lvs -o lv_size,segtype,data_percent,metadata_percent
ip -brief link
```

Marca por separado los identificadores ocupados por la VM y el NAS. Revisa los montajes del NAS y el espacio real antes de seleccionar el pool. Conserva los resultados en el inventario de administración. La [tabla de recursos](arquitectura.md) indica los límites que se utilizaron aquí.

## 2 · Definir la red de servicio

El acceso Wi-Fi del anfitrión se mantuvo independiente del puente de los contenedores. La estación conoce el segmento de servicios a través de la dirección LAN del nodo. En cada invitado se restringió el tráfico entrante antes de exponer la aplicación. En Windows se puede revisar la ruta que utilizará una conexión sin cambiar la tabla.

```powershell
$Destino = Read-Host 'IPv4 del portal de tu laboratorio'
Find-NetRoute -RemoteIPAddress $Destino
Test-NetConnection -ComputerName $Destino -Port 3000
```

Para PairDrop se añadió una excepción acotada en el nodo. Una regla de destino traduce el puerto de la LAN hacia el invitado. Consulta el [alcance de la regla y su contador](operacion.md) antes de replicar ese comportamiento. La existencia de una ruta en el PC no implica que un cliente Wi-Fi distinto conozca el mismo camino.

## 3 · Crear y comprobar los invitados

En la interfaz de Proxmox selecciona el almacenamiento de plantillas, comprueba que dispone de Debian 13 y elige **Crear CT**. Usa un identificador nuevo y el perfil de CPU, memoria y raíz de la tabla. Marca **sin privilegios**, selecciona el puente interno y configura la red del invitado. Mantén el arranque automático desactivado mientras verificas su consumo. Comprueba si la carga necesita funciones adicionales antes de habilitarlas.

```bash
read -rp 'ID del CT recién creado: ' CT
pct status "$CT"
pct config "$CT" | grep -E '^(cores|memory|swap|onboot|unprivileged|features):'
```

Para el invitado seleccionado, una vez comprobado su estado, inicia el servicio y valida el entorno. Revisa cualquier unidad fallida antes de añadir aplicaciones.

```bash
pct start "$CT"
pct exec "$CT" -- cat /etc/debian_version
pct exec "$CT" -- systemctl --failed --no-pager
pct exec "$CT" -- ss -lnt
```

## 4 · Desplegar por función

| Orden | Decisión de implementación | Comprobación antes de continuar |
|---|---|---|
| Portal | Alojar Homepage, OmniTools y BentoPDF juntos. Mantener las definiciones del panel fuera del sistema efímero de imagen | Ocho enlaces, conversión de un JSON y carga de las herramientas PDF |
| Análisis | Definir una acción fija de OliveTin que invoque Gitleaks sobre una copia de trabajo con lectura limitada | La cuenta de servicio lee la entrada sin poder escribir y el resumen omite valores |
| Intercambio | Mantener PairDrop exclusivamente en la LAN | Señalización desde la estación y recepción de la muestra |
| Nube | Instalar Apache, PHP, MariaDB y Nextcloud. Separar datos, configurar cron y enlazar Serve al destino local | Verificar cuota, rol de usuario, TOTP y las respuestas externas |
| Automatización | Crear el proyecto de Semaphore, su SQLite y un inventario de Ansible limitado al propio CT | Leer el inventario y ejecutar una consulta local |
| Editor | Mantener persistentes PostgreSQL, Redis y los archivos del editor. Iniciar bajo demanda | Abrir un borrador de ejemplo, guardar una versión y descargar el PDF |
| Energía | Ejecutar UpSnap con cuenta dedicada y acotar ICMP al grupo del servicio | Comprobar la ruta de salud y el permiso del grupo |

Las [fuentes de los componentes](creditos.md) enlazan al software original. En un invitado que utilice Docker, registra la referencia exacta de cada imagen sin imprimir variables de entorno ni archivos de secretos.

```bash
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
read -rp 'Nombre del contenedor de aplicación: ' APP
IMAGE_ID=$(docker inspect --format '{{.Image}}' "$APP")
docker image inspect --format '{{json .RepoDigests}}' "$IMAGE_ID"
```

## 5 · Aceptar la instalación y cerrar el cambio

1. Ejecuta una transacción de la [matriz de aceptación](gestion-servicios.md) con datos sintéticos. Guarda el resultado, la versión y el estado de los invitados.
2. Tras un apagado ordenado y un arranque del CT, confirma que los datos y las dependencias vuelven a estar disponibles. Espera a que esté lista la interfaz de red antes de interpretar un error de arranque.
3. Devuelve los servicios bajo demanda a su estado inicial. Comprueba RAM, ocupación del pool y los enlaces del portal.
4. Mantén separados el registro operativo privado y el [material de publicación](../SECURITY.md). El ZIP documenta el montaje. Las credenciales, las imágenes de sistema, los volúmenes y la configuración específica de la red quedan en el entorno que se administra.
