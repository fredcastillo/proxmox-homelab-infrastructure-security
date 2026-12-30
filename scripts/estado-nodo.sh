#!/usr/bin/env bash
# Lectura local del nodo sin identificadores de red ni números de serie.
set -eu
export LC_ALL=C
for tool in pveversion uname free lvs awk; do
    command -v "$tool" >/dev/null || { printf 'Falta %s. Ejecutar en la consola de Proxmox.\n' "$tool" >&2; exit 1; }
done
if [ "$(id -u)" != 0 ]; then
    printf 'Se requiere la consola administrativa del nodo para consultar LVM.\n' >&2
    exit 1
fi
printf '%s\n' 'PLATAFORMA'
pveversion
uname -r
for field in sys_vendor product_name; do
    if [ -r "/sys/class/dmi/id/$field" ]; then cat "/sys/class/dmi/id/$field"; fi
done
printf '\n%s\n' 'MEMORIA (MiB)'
free -m
printf '\n%s\n' 'LVM-THIN (GiB, datos %, metadatos %)'
lvs --noheadings --units g --nosuffix --select 'segtype=thin-pool' -o lv_size,data_percent,metadata_percent
printf '\n%s\n' 'INVITADOS LXC'
if command -v pct >/dev/null; then
    inventory=$(pct list)
    printf '%s\n' "$inventory" | awk 'NR>1 && NF{total++;if($2=="running")up++}END{printf "Total %d · en ejecución %d\n",total,up}'
fi
