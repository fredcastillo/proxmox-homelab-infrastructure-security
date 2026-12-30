![Proxmox VE on a Dell Inspiron 5559 with seven new containers and ten services](images/portada.gif)

<div align="center">

[![Proxmox VE 9.2.3](https://img.shields.io/badge/Proxmox_VE-9.2.3-E57000?style=flat-square&logo=proxmox&logoColor=white)](docs/inventario.md)
[![Debian 13.6](https://img.shields.io/badge/Debian-13.6-A81D33?style=flat-square&logo=debian)](docs/arquitectura.md)
[![Nextcloud 35.0.4](https://img.shields.io/badge/Nextcloud-35.0.4-00679e?style=flat-square&logo=nextcloud)](tests/cuarta-ronda.md)
[![Tailscale Serve](https://img.shields.io/badge/Tailscale-Serve-27384b?style=flat-square&logo=tailscale)](docs/seguridad.md)
[![Ansible Core](https://img.shields.io/badge/Ansible-2.19.11-853a35?style=flat-square&logo=ansible)](docs/operacion.md)
[![46 screenshots](https://img.shields.io/badge/Evidence-46_screenshots-087568?style=flat-square)](tests/galeria.md)

[**Start here**](#where-to-start) · [**Architecture**](#network-and-trust-boundaries) · [**Security**](docs/seguridad.md) · [**Operations**](docs/operacion.md) · [**Gallery**](tests/galeria.md) · [**User guide**](docs/servicios-EN.md) · [Español](README.md)

</div>

# Proxmox VE Homelab · Ten services on 4 GiB of RAM

I turned a Dell Inspiron 5559 into **a private cloud and a lab for infrastructure and security**. I wanted to keep my files at home, access them from my phone, and learn to manage the services I use every day with the hardware I already had.

The laptop was already serving files on my home network. To open a document or upload a photo while away from home, I installed Nextcloud and set up private HTTPS access through Tailscale. I can now reach my cloud from Android while keeping the NAS and the Proxmox console on my home network.

I then added tools to convert documents, transfer files, detect exposed credentials in my projects, and practice automation with Ansible. I grouped the ten services into **seven unprivileged LXC containers**. With just 4 GiB of RAM, I can keep the cloud available and start the more demanding applications when I need them.

## Where to start

**For a five-minute tour**, browse the [ten services](#what-each-service-does), the [network diagram](#network-and-trust-boundaries) and the [three measured outcomes](#three-design-decisions-and-their-results). To explore all 46 screenshots offline, download the repository ZIP, extract it and open [index.html](index.html).

**For a deeper look**, follow the steps below. The README and user guide are available in English and Spanish. The supporting technical notes are in Spanish.

1. **Pick a task.** Follow the [user guide](docs/servicios-EN.md) to upload a file from Android and open it on your PC, or choose another example below.
2. **Locate each application.** The [inventory](docs/inventario.md) lists the hardware and its limits. The [architecture guide](docs/arquitectura.md) explains how the containers share memory, storage and networking.
3. **Follow the build.** Read the [deployment sequence](docs/despliegue.md) alongside the [security controls](docs/seguridad.md) to see who can reach each service.
4. **Check the results.** Compare the [test matrix](tests/README.md) with the [gallery](tests/galeria.md). Use the [scripts and prerequisites](scripts/README.md) to repeat individual checks.
5. **Run the lab.** The [service management guide](docs/gestion-servicios.md) explains what to start and when to shut it down. The [operations guide](docs/operacion.md) lists the commands.

## What each service does

Select a service to open its example in the English guide. The numbers match the sections in that guide.

| # | Service | What I use it for |
|---:|---|---|
| 01 | [Homepage](docs/servicios-EN.md#1-homepage) | A dashboard with eight shortcuts to the applications I use in the lab. |
| 02 | [OmniTools](docs/servicios-EN.md#2-omnitools) | Browser tools for data, text and images. I use them to turn JSON into a spreadsheet-ready CSV. |
| 03 | [BentoPDF](docs/servicios-EN.md#3-bentopdf) | Tools for merging, splitting and converting documents. The PC handles Word to PDF conversion. |
| 04 | [OliveTin and Gitleaks](docs/servicios-EN.md#4-olivetin-and-gitleaks) | An OliveTin button runs Gitleaks on a project copy to flag possible credentials before I share it. |
| 05 | [PairDrop](docs/servicios-EN.md#5-pairdrop) | A way to send a file directly between two browsers on the home network. |
| 06 | [Tailscale](docs/servicios-EN.md#6-tailscale) | A private network that lets my authorized devices reach Nextcloud while I’m away from home. |
| 07 | [Nextcloud](docs/servicios-EN.md#7-nextcloud) | My private cloud, with a 200 GiB quota for storing and accessing files from my phone and PC. |
| 08 | [Semaphore UI](docs/servicios-EN.md#8-semaphore-ui) | A dashboard for organizing Ansible jobs and reviewing their output. The test inventory contains only the container itself. |
| 09 | [Reactive Resume](docs/servicios-EN.md#9-reactive-resume) | A résumé editor with templates, version history and PDF and Word exports. |
| 10 | [UpSnap](docs/servicios-EN.md#10-upsnap) | A dashboard that sends a Wake-on-LAN signal to compatible computers. Waking a physical machine remains untested. |

**PairDrop or Nextcloud?** I use PairDrop to send a photo between two devices at home. To keep it on the server and access it later while I’m away, I use Nextcloud over Tailscale.

## Three design decisions and their results

| Decision | How I tested it | Result |
|---|---|---|
| Limit remote access to the cloud | Android on cellular data, TLS checks and [14 HTTPS requests](tests/cuarta-ronda.md) | The phone opened a file and uploaded another. All 14 requests returned the expected responses, including rejection of anonymous WebDAV access. |
| Leave room for the system on the cloud volume | [Filesystem measurements and a chunked WebDAV upload](tests/segunda-ronda.md) | A 240 GiB volume with a 200 GiB user quota. The server reassembled 17 chunks into a 136 MiB file whose SHA-256 digest matched the original. |
| Run the conversion engine on the workstation | [A two-page DOCX and a résumé exported from the editor](tests/quinta-ronda.md) | Both PDFs downloaded in 101 and 75 seconds respectively. I checked page order, accented characters and the résumé content. |

## Network and trust boundaries

![The workstation reaches local services through the internal bridge. Android reaches only Nextcloud over Tailscale.](images/arquitectura.svg)

The workstation manages the Proxmox host and has a route to the internal bridge. The NAS retains its own storage and permissions. The new containers have no Samba shares mounted. PairDrop stays on the home network. Nextcloud is the only application available through Tailscale.

| Container | Services | Memory limit | Typical use |
|---|---|---:|---|
| Portal | Homepage · OmniTools · BentoPDF | 512 MiB | Entry point for the workstation |
| Analysis | OliveTin · Gitleaks | 512 MiB | Scan read-only copies of my projects |
| Transfers | PairDrop | 256 MiB | Connect browsers on the LAN |
| Cloud | Tailscale · Nextcloud | 1,280 MiB | Keep running for remote access |
| Automation | Semaphore UI · Ansible | 512 MiB | Practice with a local inventory |
| Documents | Reactive Resume | 1,536 MiB | Run one editing session at a time |
| Power | UpSnap | 256 MiB | Start on demand |

OliveTin and Gitleaks count as one scanning service. Ansible runs the tasks managed through Semaphore. The [platform inventory](docs/inventario.md) accounts for the existing NAS and virtual machine separately.

![A request travels from an authorized device through Tailscale Serve and Apache to Nextcloud](images/acceso.svg)

## From a browser action to a usable file

| BentoPDF · Word to PDF | Reactive Resume · Draft review |
|---|---|
| [![Word to PDF conversion completed](images/capturas/listo-word-final.png)](images/capturas/listo-word-final.png) | [![The draft passed 22 checks](images/capturas/cv5-revisado.png)](images/capturas/cv5-revisado.png) |
| **OmniTools · Structured data** | **Nextcloud · HTTPS responses** |
| [![JSON converted to CSV](images/capturas/omni-csv.png)](images/capturas/omni-csv.png) | [![Test report for 14 endpoints](images/capturas/nube-rutas.png)](images/capturas/nube-rutas.png) |

BentoPDF returned HTTP 200 even when the conversion stalled at 69%. A later attempt initialized the engine but still produced no file. The [local launcher](scripts/bento-local.py) verifies the resources, keeps the browser interface and passes the DOCX to a process on the same PC. I checked both pages of the finished PDF.

The résumé editor’s PDF preserves the template. The Word export is editable and has a different layout. The [editing and export report](tests/quinta-ronda.md) compares both results.

<details>
<summary><strong>Compare the draft, history and exported documents</strong></summary>

| Résumé sections | Saved versions |
|---|---|
| ![Experience and sections](images/capturas/cv5-secciones.png) | ![Two named versions](images/capturas/cv5-historial-final.png) |
| **Direct PDF export** | **Word file converted with BentoPDF** |
| ![Direct export with the Bronzor template](images/capturas/cv5-pdf.png) | ![PDF converted from Word](images/capturas/combo-resultado-1.png) |

</details>

[**Browse the 46 screenshots and their SHA-256 digests →**](tests/galeria.md)

## Troubleshooting a transfer

| Homepage · Eight shortcuts | PairDrop · Peer discovery |
|---|---|
| [![Dashboard with local identifiers hidden](images/capturas/portal.png)](images/capturas/portal.png) | [![Two browser sessions on the same PC](images/capturas/pairdrop.png)](images/capturas/pairdrop.png) |

PairDrop required three separate checks. Could both devices open the page? Could they discover each other? Did the file arrive? The phone could reach the router, but the host’s packet capture showed no attempts from the phone. The PC could reach both devices. A temporary relay on the PC let the phone join the room and send a file. I removed the relay after the test. Direct access from that phone remained unavailable.

[Network diagnostics](tests/README.md) · [Incident procedures](docs/gestion-servicios.md) · [Access controls](docs/seguridad.md)

> **Availability limit.** The NAS and the cloud have separate volumes and permissions on a single HDD. A drive failure would affect both. Independent recovery has yet to be verified. Local HTTP interfaces are reserved for test data.

## Repository structure

[Change history](CHANGELOG.md) · [Publication checklist](SECURITY.md) · [Components and credits](docs/creditos.md)

```text
homelab-proxmox/
├── README.md · README-EN.md     Project overview in Spanish and English
├── index.html                  Offline visual tour
├── CHANGELOG.md · SECURITY.md   Changes and publication criteria
├── docs/                       Design, inventory, user guides and operations
├── images/                     Cover, diagrams and sample documents
│   └── capturas/               Screenshots by task
├── tests/                      Measurements, methods and gallery
└── scripts/                    Validation and lab utilities
```

Run the offline checks from the repository root with Python 3.12 or later. The verifier uses only the standard library.

```bash
python -I -X utf8 scripts/verificar-repo.py
```

The repository includes the design, procedures and validation scripts. A new deployment requires your own software images, network addresses and credentials. The examples use synthetic data.

---

## 👨‍💻 Author

**Fred Castillo**

*Tecnólogo en Seguridad Informática*<br>
*Red Team | Seguridad Ofensiva*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Fred%20Castillo-0077B5?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/fredcastillo11/)
[![GitHub](https://img.shields.io/badge/GitHub-fredcastillo-100000?style=for-the-badge&logo=github)](https://github.com/fredcastillo)
[![Docker Hub](https://img.shields.io/badge/Docker_Hub-fredcastillo-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://hub.docker.com/u/fredcastillo)
