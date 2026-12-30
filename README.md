![Homelab en Proxmox VE sobre un Dell Inspiron 5559 con siete LXC nuevos y diez servicios](images/portada.gif)

<div align="center">

[![Proxmox VE 9.2.3](https://img.shields.io/badge/Proxmox_VE-9.2.3-E57000?style=flat-square&logo=proxmox&logoColor=white)](docs/inventario.md)
[![Debian 13.6](https://img.shields.io/badge/Debian-13.6-A81D33?style=flat-square&logo=debian)](docs/arquitectura.md)
[![Nextcloud 35.0.4](https://img.shields.io/badge/Nextcloud-35.0.4-00679e?style=flat-square&logo=nextcloud)](tests/cuarta-ronda.md)
[![Tailscale Serve](https://img.shields.io/badge/Tailscale-Serve-27384b?style=flat-square&logo=tailscale)](docs/seguridad.md)
[![Ansible Core](https://img.shields.io/badge/Ansible-2.19.11-853a35?style=flat-square&logo=ansible)](docs/operacion.md)
[![46 capturas](https://img.shields.io/badge/Evidencias-46_imágenes-087568?style=flat-square)](tests/galeria.md)

[**Por dónde empezar**](#por-dónde-empezar) · [**Arquitectura**](docs/arquitectura.md) · [**Seguridad**](docs/seguridad.md) · [**Operación**](docs/operacion.md) · [**Galería**](tests/galeria.md) · [**Manual**](docs/servicios.md) · [English](README-EN.md)

</div>

# Homelab Proxmox VE · Diez servicios con 4 GiB de RAM

Convertí un Dell Inspiron 5559 en **una nube privada y un laboratorio de infraestructura y seguridad**. Mi objetivo era mantener mis archivos en casa, acceder a ellos desde el móvil y aprender a administrar los servicios que uso a diario con los recursos que ya tenía.

El portátil ya funcionaba como servidor de archivos en la red local. Para poder abrir un documento o subir una foto desde fuera de casa, instalé Nextcloud y configuré el acceso privado por HTTPS con Tailscale. Así puedo entrar en mi nube desde Android mientras el NAS y la consola de Proxmox siguen dentro de la red doméstica.

A partir de ahí amplié el laboratorio con herramientas para convertir documentos, transferir archivos, detectar credenciales expuestas en mis proyectos y practicar automatización con Ansible. Organicé los diez servicios en **siete contenedores LXC sin privilegios**. Con solo 4 GiB de RAM, puedo mantener la nube disponible y encender las aplicaciones más exigentes cuando las necesito.

## Por dónde empezar

**Si tienes cinco minutos**, mira [los diez servicios](#qué-hace-cada-servicio), el [diagrama de la red](#topología-y-límites-de-confianza) y [los tres resultados medidos](#tres-decisiones-con-resultados-medibles). Para explorar las 46 capturas sin conexión, descarga el ZIP del repositorio, descomprímelo y abre [index.html](index.html).

**Para entender cómo funciona el conjunto**, sigue este orden.

1. **Elige una tarea.** En el [manual de servicios](docs/servicios.md) puedes seguir un caso completo, como subir un archivo desde Android y abrirlo en el PC.
2. **Ubica cada aplicación.** El [inventario](docs/inventario.md) describe el portátil y sus límites. La [arquitectura](docs/arquitectura.md) muestra cómo se reparten la memoria, el disco y la red.
3. **Sigue el montaje.** El [despliegue](docs/despliegue.md) explica el orden de instalación. La [guía de seguridad](docs/seguridad.md) indica quién puede llegar a cada servicio.
4. **Comprueba los resultados.** Compara la [matriz de pruebas](tests/README.md) con la [galería](tests/galeria.md). Para repetir una comprobación, consulta los [scripts y sus requisitos](scripts/README.md).
5. **Aprende a operarlo.** La [gestión de servicios](docs/gestion-servicios.md) explica qué conviene encender y cuándo apagarlo. La [guía de operación](docs/operacion.md) reúne los comandos.

## Qué hace cada servicio

Pulsa el nombre de una aplicación para ir a su ejemplo en el manual. Los números coinciden con sus secciones.

| Nº | Servicio | Para qué lo uso |
|---:|---|---|
| 01 | [Homepage](docs/servicios.md#1-homepage) | Panel de inicio con los ocho accesos del laboratorio en una sola página. |
| 02 | [OmniTools](docs/servicios.md#2-omnitools) | Colección de utilidades web para transformar datos, texto e imágenes. Aquí convierto JSON a CSV. |
| 03 | [BentoPDF](docs/servicios.md#3-bentopdf) | Herramientas para unir, dividir y convertir documentos. El PC procesa la conversión de Word a PDF. |
| 04 | [OliveTin y Gitleaks](docs/servicios.md#4-olivetin-y-gitleaks) | Panel de análisis que ejecuta Gitleaks para detectar posibles credenciales en una copia del proyecto. |
| 05 | [PairDrop](docs/servicios.md#5-pairdrop) | Transferencia puntual de archivos entre dos navegadores de la red local. |
| 06 | [Tailscale](docs/servicios.md#6-tailscale) | Red privada que permite a mis dispositivos autorizados llegar a Nextcloud desde fuera de casa. |
| 07 | [Nextcloud](docs/servicios.md#7-nextcloud) | Nube personal con 200 GiB de cuota para guardar y consultar archivos desde el móvil y el PC. |
| 08 | [Semaphore UI](docs/servicios.md#8-semaphore-ui) | Panel para organizar tareas de Ansible y revisar sus resultados. El inventario de ensayo solo incluye el propio contenedor. |
| 09 | [Reactive Resume](docs/servicios.md#9-reactive-resume) | Editor de currículums con plantillas, historial de versiones y exportación a PDF y Word. |
| 10 | [UpSnap](docs/servicios.md#10-upsnap) | Panel de encendido remoto para equipos compatibles con Wake-on-LAN. Falta probarlo con un equipo físico. |

**¿PairDrop o Nextcloud?** Para pasar una foto entre dos dispositivos conectados en casa, uso PairDrop. Para guardarla en mi servidor y consultarla otro día desde fuera, uso Nextcloud con Tailscale.

## Tres decisiones con resultados medibles

| Decisión | Cómo se comprobó | Resultado |
|---|---|---|
| Dar acceso remoto solo a los documentos | Android con datos móviles, verificación de TLS y [14 rutas HTTPS](tests/cuarta-ronda.md) | Lectura y subida desde el teléfono. Las 14 respuestas coincidieron con lo esperado, incluidos los rechazos anónimos de WebDAV. |
| Reservar margen dentro del volumen de la nube | [Medición de ext4 y prueba WebDAV por partes](tests/segunda-ronda.md) | 240 GiB de volumen, 200 GiB de cuota y 136 MiB verificados con SHA-256 tras unir 17 partes en el servidor. |
| Sacar la conversión del proceso del navegador | [DOCX de dos páginas y CV exportado desde el editor](tests/quinta-ronda.md) | Dos descargas de PDF en 101 y 75 segundos. Se comprobaron el orden, los acentos y los datos del CV. |

## Topología y límites de confianza

![El PC accede por el puente interno y Android accede a Nextcloud mediante Tailscale Serve](images/arquitectura.svg)

La estación administra el nodo y tiene ruta al puente de servicio. El NAS conserva su almacenamiento y sus permisos. Los nuevos contenedores carecen de montajes de Samba. PairDrop se sirve en casa y la única aplicación publicada en la red de Tailscale es Nextcloud.

| Entorno | Servicios | Memoria máxima | Ciclo de uso |
|---|---|---:|---|
| Portal | Homepage · OmniTools · BentoPDF | 512 MiB | Punto de entrada desde la estación |
| Análisis | OliveTin · Gitleaks | 512 MiB | Revisión de copias de proyectos propios |
| Transferencias | PairDrop | 256 MiB | Navegadores en la LAN |
| Nube | Tailscale · Nextcloud | 1.280 MiB | Activo durante el acceso remoto |
| Automatización | Semaphore UI · Ansible | 512 MiB | Inventario de ensayo local |
| Documentos | Reactive Resume | 1.536 MiB | Una sesión cada vez |
| Energía | UpSnap | 256 MiB | Bajo demanda |

El catálogo cuenta OliveTin y Gitleaks como una función de análisis. Ansible es el motor de Semaphore. El NAS y la máquina virtual preexistentes se contabilizan aparte en el [inventario de plataforma](docs/inventario.md).

## Del navegador al archivo descargado

| BentoPDF · Conversión confirmada | Reactive Resume · Revisión del borrador |
|---|---|
| [![Aviso de éxito al convertir Word a PDF](images/capturas/listo-word-final.png)](images/capturas/listo-word-final.png) | [![Revisión del CV con 22 comprobaciones correctas](images/capturas/cv5-revisado.png)](images/capturas/cv5-revisado.png) |
| **OmniTools · Datos estructurados** | **Nextcloud · Resultados del cliente HTTPS** |
| [![Conversión local de un JSON a CSV](images/capturas/omni-csv.png)](images/capturas/omni-csv.png) | [![Tabla generada con las respuestas de 14 rutas](images/capturas/nube-rutas.png)](images/capturas/nube-rutas.png) |

Una página que devuelve 200 puede seguir fallando al descargar. BentoPDF llegó al 69 % y después llegó a inicializar el motor, pero el DOCX de referencia seguía sin producir un PDF. El [iniciador local](scripts/bento-local.py) comprueba los recursos, conserva la interfaz de la aplicación y envía el DOCX a un proceso del propio PC. Se comprobó el resultado leyendo ambas páginas.

En el caso del CV, el PDF directo conserva la plantilla. El DOCX permite seguir editando el contenido y tiene otra distribución. El [informe de edición y exportación](tests/quinta-ronda.md) permite comparar las dos salidas.

<details>
<summary><strong>Ver la evolución del CV y las dos exportaciones</strong></summary>

| Secciones del documento | Historial tras guardar |
|---|---|
| ![Experiencia y secciones](images/capturas/cv5-secciones.png) | ![Dos versiones con nombre](images/capturas/cv5-historial-final.png) |
| **PDF del editor** | **DOCX convertido en BentoPDF** |
| ![PDF directo con la plantilla Bronzor](images/capturas/cv5-pdf.png) | ![Archivo de Word convertido a PDF](images/capturas/combo-resultado-1.png) |

</details>

[**Explorar las 46 imágenes con sus huellas SHA-256 →**](tests/galeria.md)

## Qué pasa cuando algo falla

| Homepage · Los ocho accesos | PairDrop · Descubrimiento en la LAN |
|---|---|
| [![Panel con identificadores ocultos](images/capturas/portal.png)](images/capturas/portal.png) | [![Dos sesiones de navegador en el mismo PC](images/capturas/pairdrop.png)](images/capturas/pairdrop.png) |

El caso de PairDrop obligó a separar tres preguntas. ¿Se puede abrir la página? ¿Se descubren los participantes? ¿Llega el archivo? El teléfono alcanzaba el router, pero sus intentos de conexión no aparecían en la captura del nodo. La estación sí alcanzaba ambos extremos. Un acceso temporal a través del PC permitió abrir la sala y recibir el archivo. Se retiró al terminar. El acceso directo desde Android siguió sin funcionar.

[Diagnóstico de red y contadores](tests/README.md) · [Procedimientos ante incidentes](docs/gestion-servicios.md) · [Controles y exposición](docs/seguridad.md)

> **Límite de disponibilidad.** El NAS y la nube comparten un único HDD. Sus volúmenes y permisos están separados, pero una avería del disco afectaría a ambos. El laboratorio carece de una restauración independiente verificada. Las interfaces que siguen en HTTP se reservan para material de ensayo.

## Estructura del repositorio

[Historial de cambios](CHANGELOG.md) · [Criterios de publicación](SECURITY.md) · [Componentes y créditos](docs/creditos.md)

```text
homelab-proxmox/
├── README.md · README-EN.md     Presentación en español e inglés
├── index.html                  Recorrido visual sin conexión
├── CHANGELOG.md · SECURITY.md   Evolución y criterios de publicación
├── docs/                       Diseño, inventario, guías y operación
├── images/                     Portada, diagramas y documentos de referencia
│   └── capturas/               Evidencia visual por tarea
├── tests/                      Mediciones, metodología y galería
└── scripts/                    Comprobaciones y herramientas de laboratorio
```

Desde la carpeta extraída, con Python 3.12 o posterior, ejecuta la revisión local sin red ni dependencias externas.

```bash
python -I -X utf8 scripts/verificar-repo.py
```

El repositorio contiene el diseño, los procedimientos y los scripts de validación. Para desplegarlo hay que aportar las imágenes de software, el direccionamiento y las credenciales del entorno de destino. Los ejemplos usan datos sintéticos.

---

## 👨‍💻 Autor

**Fred Castillo**

*Tecnólogo en Seguridad Informática*<br>
*Red Team | Seguridad Ofensiva*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Fred%20Castillo-0077B5?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/fredcastillo11/)
[![GitHub](https://img.shields.io/badge/GitHub-fredcastillo-100000?style=for-the-badge&logo=github)](https://github.com/fredcastillo)
[![Docker Hub](https://img.shields.io/badge/Docker_Hub-fredcastillo-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://hub.docker.com/u/fredcastillo)
