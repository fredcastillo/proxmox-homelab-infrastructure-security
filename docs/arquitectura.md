# Diseño y recursos

[Inicio](../README.md) · [Inventario de plataforma](inventario.md) · [Operación](operacion.md) · [Pruebas](../tests/README.md)

## Mapa de red

![Esquema de los accesos](../images/arquitectura.svg)

Un puente interno agrupa siete contenedores LXC Debian 13 sin privilegios. Cada invitado tiene 256 MiB de intercambio y se inicia manualmente. La estación usa una ruta al puente a través del nodo. Los servicios HTTP se limitan a la estación, excepto PairDrop, que admite la LAN. Tailscale sigue reservado a Nextcloud.

Homepage enlaza a PairDrop mediante la IPv4 Wi-Fi del nodo. Una regla de destino en nftables reenvía únicamente el tráfico TCP del puerto 3000 que entra por esa interfaz desde la subred doméstica, con exclusión de la puerta de enlace como origen. La unidad de systemd quedó habilitada. Se verificó el acceso desde la estación sin reiniciar el nodo. El invitado de PairDrop debe estar encendido. El servidor presenta la página y conecta a los participantes, que intercambian los datos por WebRTC.

| Función | Componentes probados | CPU | RAM en MiB | Disco en GiB | Perfil |
|---|---|---:|---:|---:|---|
| Portal y documentos | Homepage 2.11.0, OmniTools 0.7.0, BentoPDF 2.8.12 | 1 | 512 | 8 | Habitual |
| Análisis | OliveTin 3000.24.3, Gitleaks 8.30.1 | 1 | 512 | 8 | Según trabajo |
| Transferencia | PairDrop 1.11.3-ls153 | 1 | 256 | 4 | Habitual |
| Nube | Nextcloud 35.0.4, Tailscale 1.106.6, Apache 2.4.72, PHP 8.4.29 (CLI), MariaDB 11.8.10 | 2 | 1280 | 240 | Mantener activo para acceso remoto |
| Automatización | Semaphore Community 2.20.26, Ansible Core 2.19.11 | 1 | 512 | 8 | Bajo demanda |
| Currículums | Reactive Resume 6.1.4, PostgreSQL y Redis | 2 | 1536 | 12 | Bajo demanda |
| Encendido | UpSnap 5.7.7 | 1 | 256 | 4 | Bajo demanda |

Los límites máximos suman 4864 MiB para los invitados nuevos. El nodo informó de 3805 MiB de memoria utilizable y también aloja un NAS. Arrancar a la vez todas las cargas puede provocar intercambio y lentitud del disco. En el perfil habitual se midieron 178 MiB en el portal, 18 en el analizador, 51 en transferencias y 253 en la nube. Son lecturas puntuales, tomadas dentro de cada CT.

## Almacenamiento

![Desglose del pool y de la cuota de Nextcloud](../images/capacidad.svg)

| Concepto | GiB | Interpretación |
|---|---:|---|
| Disco físico | 931,51 | Un disco mecánico de 1 TB decimal |
| Pool de aprovisionamiento fino | 797,72 | Área de bloques de los invitados |
| NAS existente | 358 | 8 de raíz y 350 para datos |
| VM existente | 32 | Se mantuvo apagada |
| Seis CT nuevos sin la nube | 44 | 8 + 8 + 4 + 8 + 12 + 4 |
| CT de la nube | 240 | Antes de la ampliación tenía 24 |
| Total asignado en el inventario | 674 | 358 + 32 + 44 + 240 |
| Margen nominal | 123,72 | Capacidad del pool menos volúmenes inventariados |

La última lectura de LVM después de las pruebas indicó 7,25 % de datos y 0,48 % de metadatos. El aprovisionamiento fino consume bloques a medida que se escriben. Hay que vigilar ambos porcentajes y considerar cualquier instantánea o volumen nuevo. El espacio del sistema anfitrión, los bloques de LVM y el espacio libre que muestran los sistemas de archivos corresponden a capas distintas.

Dentro de la nube, ext4 informó de 236,05 GiB de capacidad y 223,66 GiB disponibles para el servicio tras la ampliación. La aplicación muestra **200 GB** de cuota, verificados como 214 748 364 800 bytes. La cuota limita la cuenta. Las versiones, la papelera, el sistema y la base de datos también consumen disco.

## Límites de acceso

- [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve) ofrece Nextcloud por HTTPS dentro de la red privada. Funnel, el anuncio de subredes y el uso del nodo como salida están desactivados. El certificado identifica el nombre DNS en registros públicos de transparencia.
- El servidor web valida el nombre, el esquema HTTPS, la identidad de Tailscale y las direcciones de dos dispositivos. El filtro se aplica al destino. La política general de Tailscale no se modificó. El [proxy inverso de Nextcloud](https://docs.nextcloud.com/server/stable/admin_manual/configuration_server/reverse_proxy_configuration.html) solo confía en el intermediario local.
- La cuenta ordinaria tiene TOTP activo.
- El NAS permanece local. No se montaron directorios de Samba en los invitados nuevos. Las acciones del analizador se ejecutan con una cuenta limitada. El portal sirve enlaces estáticos sin tokens administrativos.
- Durante esta fase no se preparó un destino de copia independiente ni se ensayó una restauración. Un fallo físico puede afectar a todos los servicios.
