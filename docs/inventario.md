# Inventario de plataforma

[Inicio](../README.md) · [Asignación por contenedor](arquitectura.md) · [Operación](operacion.md) · [Salud y cambios](gestion-servicios.md)

**Corte de inventario · 29 de diciembre de 2026.** Las versiones corresponden al entorno observado. Al repetir el montaje conviene revisar soporte, notas de publicación y migraciones de cada componente.

## Equipo anfitrión

| Componente | Valor registrado | Por qué importa |
|---|---|---|
| Modelo | Dell Inc. Inspiron 5559 | Equipo portátil reutilizado como nodo único |
| Procesador | Intel Core i5-6200U a 2,30 GHz · 2 núcleos · 4 hilos | Las vCPU de distintos invitados comparten tiempo de ejecución |
| Memoria | 4 GiB instalados · 3.805 MiB utilizables | La RAM del anfitrión también sostiene la red, la caché y los servicios de gestión |
| Intercambio del anfitrión | 4.095 MiB | El mismo disco mecánico atiende paginación, volúmenes y bases de datos |
| Almacenamiento | 1 HDD de 1 TB decimal · 931,51 GiB | Único dominio de fallo para NAS, invitados y nube |
| Arranque | EFI | Dato útil para preparar una sustitución del disco |
| Hipervisor | Proxmox VE 9.2.3 · kernel `7.0.6-2-pve` | Los contenedores LXC comparten el kernel del anfitrión |
| Red | Enlace Wi-Fi del nodo y puente interno de invitados | La estación utiliza una ruta específica al segmento del laboratorio |
| Pool LVM-thin | 797,72 GiB · datos 7,25 % · metadatos 0,48 % | Lectura puntual. La capacidad asignada a los volúmenes suma 674 GiB |

### Cargas que ya existían

El NAS ocupa un LXC Debian 12 con Samba 4.17.12, una vCPU, 512 MiB de RAM y 512 MiB de intercambio. Tiene 8 GiB de raíz y 350 GiB para los datos. Otra máquina virtual, con 32 GiB asignados, permaneció apagada. Ambas están incluidas en el cálculo de disco. El recuento de siete contenedores corresponde a las altas del proyecto.

## Software incorporado

| Unidad | Componentes identificados | Punto de control |
|---|---|---|
| Base de los siete LXC | Debian 13.6, sin privilegios, 256 MiB de intercambio por CT | Arranque manual, sin SSH de invitado |
| Portal | Homepage 2.11.0, OmniTools 0.7.0, BentoPDF 2.8.12 | Ocho enlaces, JSON a CSV y documentos |
| Análisis | OliveTin 3000.24.3, Gitleaks 8.30.1 | Directorio de lectura y resumen sin valores |
| Intercambio | PairDrop 1.11.3-ls153 | Señalización y datos de ejemplo por WebRTC |
| Nube | Nextcloud 35.0.4, Apache 2.4.72, PHP 8.4.29 CLI, MariaDB 11.8.10, Tailscale 1.106.6 | HTTPS privado, estado de cron y cuota |
| Automatización | Semaphore Community 2.20.26, Ansible Core 2.19.11, SQLite | Inventario con `localhost` |
| Edición | Reactive Resume 6.1.4, PostgreSQL y Redis | Versiones, borrador privado, exportaciones |
| Energía | UpSnap 5.7.7 | Salud de la aplicación y permiso de ICMP por grupo |
| Estación de ensayo | Windows, Python 3.14.4, Node.js 24.24.0 | [Dependencias Python](../scripts/requirements.txt) y [motores de documentos](../scripts/README.md) |

Los identificadores de imagen de la instancia de ensayo del editor, PostgreSQL y Redis están fijados por digest en [ensayar-cv-api.sh](../scripts/ensayar-cv-api.sh). Ese archivo permite identificar las imágenes concretas incluso si cambia una etiqueta. La versión de PHP corresponde al intérprete consultado en consola.

## Por qué importa el perfil de carga

![Memoria máxima por combinación de invitados](../images/memoria.svg)

El perfil habitual de la gráfica incluye el NAS, el portal, el analizador, PairDrop y la nube. El editor por sí solo admite hasta 1.536 MiB. Si se añade a ese perfil y todos los invitados alcanzan simultáneamente su límite, la demanda teórica llega a 4.608 MiB antes de sumar el anfitrión.

En una muestra durante la instalación se registró un 69,68 % de espera de E/S y un 11,16 % de uso de CPU. Esa combinación justificó investigar primero la actividad del disco antes de asignar más vCPU. Tras la sesión de edición del CV y el apagado de su CT se observaron 2.235 MiB disponibles y 1.082 MiB de intercambio ocupado. Son momentos distintos del trabajo. Para atribuir una demora a paginación activa hay que comprobar si se siguen moviendo páginas durante la operación.

### Cómo actualizar las lecturas

En la consola del nodo, consulta únicamente los campos necesarios. Omite números de serie, identificadores únicos y las direcciones de los clientes al publicar resultados.

```bash
cat /sys/class/dmi/id/sys_vendor /sys/class/dmi/id/product_name
pveversion
uname -r
LC_ALL=C lscpu | grep -E '^Model name:|^CPU\(s\):|^Thread|^Core'
free -m
lsblk -d -o TYPE,SIZE,ROTA
lvs --noheadings --select 'segtype=thin-pool' -o lv_size,data_percent,metadata_percent
vmstat 2 5
```

Para la serie de `vmstat`, separa la primera línea, que resume desde el arranque, de las siguientes muestras del intervalo. Anota qué CT estaban activos y qué tarea se estaba ejecutando. Compara solo perfiles equivalentes.
