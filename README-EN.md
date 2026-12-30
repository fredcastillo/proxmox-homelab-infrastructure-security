![Homelab running Proxmox VE on a Dell Inspiron 5559](images/portada.gif)

[Español](README.md) · [Hardware](docs/inventario.md) · [Security](docs/seguridad.md) · [Evidence](tests/galeria.md) · [Scripts](scripts/README.md)

# A ten-service homelab on 4 GiB of RAM

A Dell Inspiron 5559 was already serving files through Samba. The goal was to add a private document cloud, browser utilities, file transfer, project checks and automation while keeping the NAS independent. The machine has an Intel Core i5-6200U, two cores, four threads and a single 1 TB hard drive.

Seven new unprivileged Debian 13.6 containers run on Proxmox VE 9.2.3. Their combined memory limits reach 4,864 MiB on a host with 3,805 MiB usable. That constraint determines when to start the résumé editor, where document conversion runs and which services should stay available when leaving home.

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
