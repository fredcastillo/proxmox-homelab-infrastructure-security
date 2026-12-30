![Homelab running Proxmox VE on a Dell Inspiron 5559](images/portada.gif)

[Español](README.md) · [Hardware](docs/inventario.md) · [Security](docs/seguridad.md) · [Evidence](tests/galeria.md) · [Scripts](scripts/README.md)

# Proxmox VE Homelab · Ten services on 4 GiB of RAM

I turned a Dell Inspiron 5559 into **a private cloud and a lab for infrastructure and security**. I wanted to keep my files at home, access them from my phone, and learn to manage the services I use every day with the hardware I already had.

The laptop was already serving files on my home network. To open a document or upload a photo while away from home, I installed Nextcloud and set up private HTTPS access through Tailscale. I can now reach my cloud from Android while keeping the NAS and the Proxmox console on my home network.

I then added tools to convert documents, transfer files, detect exposed credentials in my projects, and practice automation with Ansible. I grouped the ten services into **seven unprivileged LXC containers**. With just 4 GiB of RAM, I can keep the cloud available and start the more demanding applications when I need them.

> **To explore the lab without installing anything**, extract the ZIP and open [index.html](index.html). It includes diagrams, images you can enlarge, and test results. To use the services, start with the [step-by-step guide in Spanish](docs/servicios.md).

## Service boundaries

| Workload | Access and operational decision |
|---|---|
| Homepage, OmniTools and BentoPDF | An eight-link portal and two browser utilities share one 512 MiB container. The workstation processes DOCX conversions. |
| OliveTin with Gitleaks | A fixed action scans a read-only project copy and publishes only a summary. |
| PairDrop | Local signaling and WebRTC. A temporary workstation relay let Android reach the page. The relay was removed after the transfer. Direct access from that phone remained unavailable. |
| Tailscale and Nextcloud | Only the cloud is served through the private network. Access uses HTTPS and the daily account uses TOTP. |
| Semaphore UI with Ansible | The inventory contains only localhost. |
| Reactive Resume | Start on demand, edit a synthetic draft, verify history and downloads, then shut down the guest. |
| UpSnap | Application health and group-scoped ICMP permissions are checked separately. |

![Access to the private cloud through Serve and Apache](images/acceso.svg)

## What the measurements show

- The cloud volume grew from 24 to 240 GiB. The daily user has a 200 GiB quota. An internal WebDAV transfer reassembled 17 chunks of 8 MiB each and matched the source digest.
- An authorized Windows client obtained all 14 expected HTTPS responses. Separately, a phone on cellular data opened a file and uploaded another one.
- The local conversion workflow produced two PDF downloads in 101 and 75 seconds. The editor’s own PDF preserved its template, while conversion from Word preserved the DOCX layout.
- The NAS and cloud share one physical disk. Independent recovery has not been established. Local HTTP interfaces are used with synthetic data.

| Portal | PairDrop discovery |
|---|---|
| ![Eight application links with local identifiers hidden](images/capturas/portal.png) | ![Two independent browser sessions on the same workstation](images/capturas/pairdrop.png) |

Open [index.html](index.html) after extracting the archive to browse the 46 images offline. The operational documentation is in Spanish. Start with the [deployment sequence](docs/despliegue.md), [service manual](docs/servicios.md), [acceptance criteria](docs/gestion-servicios.md) and [conversion evidence](tests/quinta-ronda.md). All private endpoints, user credentials and live volumes stay outside this package.

Run the offline checks from the repository root using Python 3.12 or later.

```bash
python -I -X utf8 scripts/verificar-repo.py
```

## 👨‍💻 Author

**Fred Castillo**

*Tecnólogo en Seguridad Informática*<br>
*Red Team | Seguridad Ofensiva*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Fred%20Castillo-0077B5?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/fredcastillo11/)
[![GitHub](https://img.shields.io/badge/GitHub-fredcastillo-100000?style=for-the-badge&logo=github)](https://github.com/fredcastillo)
[![Docker Hub](https://img.shields.io/badge/Docker_Hub-fredcastillo-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://hub.docker.com/u/fredcastillo)
