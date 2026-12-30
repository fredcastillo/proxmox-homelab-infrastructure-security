# How to use the ten services

[Home](../README-EN.md) · [Español](servicios.md) · [Test results](../tests/README.md) · [Operations](operacion.md)

## Choose a task

| I want to… | Start here |
|---|---|
| Find an application in the lab | [1. Homepage](#1-homepage) |
| Turn structured data into a spreadsheet | [2. OmniTools](#2-omnitools) |
| Convert a document between Word and PDF | [3. BentoPDF](#3-bentopdf) |
| Check a project for credentials before sharing it | [4. OliveTin and Gitleaks](#4-olivetin-and-gitleaks) |
| Send a file to a nearby device | [5. PairDrop](#5-pairdrop) |
| Upload a photo away from home and open it later on my PC | [6. Tailscale](#6-tailscale) for the connection and [7. Nextcloud](#7-nextcloud) for storage |
| Practice running an Ansible query | [8. Semaphore UI](#8-semaphore-ui) |
| Design and download a résumé | [9. Reactive Resume](#9-reactive-resume) |
| Check the remote wake-up service | [10. UpSnap](#10-upsnap) |

## Before you start

Proxmox uses **CT** to identify a container. Applications in the same CT start and stop together. All seven new containers start manually. Before shutting one down, check [which tasks depend on it](gestion-servicios.md#1-qué-mantener-disponible).

1. Make sure the server is on. In Proxmox, select the CT you need and choose **Start** if it is stopped. Wait for the application to respond.
2. At home, open Homepage on the authorized PC. For remote file access, leave the cloud CT running and connect Tailscale. You can open Nextcloud directly even when the portal is offline.
3. Use fictional data on local HTTP pages. Reserve real credentials and sensitive documents for verified, encrypted connections.
4. With 4 GiB of RAM, run one demanding application at a time. Save your work, check your downloads and wait for tasks to finish before choosing **Shutdown** on a CT you no longer need.

The screenshots show the lab’s Spanish interface. Where helpful, the steps below include the labels you will see there. Supporting technical notes are in Spanish.

## 1. Homepage

Homepage is the lab’s application directory. If you need to convert a document and can’t remember the address for BentoPDF, open the dashboard and select its card. The shortcuts are grouped by task so you can find a tool without memorizing addresses or ports. A card stays visible even when its application is offline.

![The eight shortcuts in the lab dashboard](../images/capturas/portal.png)

1. Open the portal on the authorized PC while connected to the home network.
2. Under **Herramientas** (Tools), open **OmniTools**. Return to the portal and open **BentoPDF**. Both applications share the portal’s container.
3. If only one shortcut fails, check its application’s CT. If the whole portal is unreachable, check the portal CT and the route from the PC to the internal bridge.

**Check the result.** Each shortcut should open the application’s own menu. Use Proxmox to start or stop containers.

## 2. OmniTools

OmniTools is a collection of browser utilities for working with text, images and data. For example, a JSON inventory describes each computer as a set of fields. The JSON to CSV tool turns those fields into columns and creates one row per computer, so you can sort, filter and compare the inventory in a spreadsheet.

1. Open **JSON Tools → JSON to CSV**. Choose **Array of objects** to load the built-in example, then replace it with the sample inventory below.

```json
[
  {"equipo":"Taller","paginas":2},
  {"equipo":"Biblioteca","paginas":8}
]
```

2. Under **Output CSV**, choose a comma as the delimiter, keep the header row enabled and select **Download**.
3. Import the file into a spreadsheet. If all the values appear in one column, select a comma as the delimiter during import.

**Check the result.** The sheet should have two columns, `equipo` and `paginas`, and two data rows. Taller has 2 pages and Biblioteca has 8. [View the sample output](../images/capturas/omni-csv.png).

## 3. BentoPDF

BentoPDF helps you prepare documents for reading, editing or sharing. You can merge several PDFs, extract selected pages or convert a Word file into a fixed-layout document. In this lab, you start DOCX to PDF conversion in the browser and the PC processes the file. Converting a PDF back to Word gives you editable text, though the layout may change.

[Conversion tests](../tests/quinta-ronda.md) · [Screenshots](../tests/galeria.md)

### Word to PDF

1. On the workstation, [prepare the conversion engines and resources](../scripts/README.md). Open PowerShell in the repository root and run the block below. Keep the window open.

```powershell
$Servidor = Read-Host 'Private IPv4 address of the tools container'
$Manifiesto = (Resolve-Path .\scripts\bentopdf-2.8.12.sha256).Path
$Motor = (Resolve-Path .\motor-verificado).Path
$Motores = (Get-Location).Path
python.exe -I -X utf8 .\scripts\bento-local.py $Servidor $Manifiesto --motor $Motor --docx $Motores --abrir-word
```

2. Select a trusted DOCX file of up to 20 MiB and choose **Convertir a PDF**. Look for **Convirtiendo DOCX en este PC** and the elapsed time.
3. Open the PDF in Downloads and check its pages, accents and tables. If you restarted the local session, reload the tab with Ctrl+F5.
4. Press Ctrl+C in the console to stop the launcher when you finish. The default session lasts 45 minutes and processes one document at a time.

Select only DOCX files. Mixing formats activates the original browser engine. The LAN installation keeps its existing behavior.

### PDF to Word

1. Start the [local server with verified resources](../tests/cuarta-ronda.md). Open the PDF to Word address printed in the console and select a copy of a test PDF.
2. Choose **Convertir a DOCX** and wait for the download. Open both files and compare page count, bold text, accents, column widths and paragraph breaks.
3. If the browser reports an isolation or `SharedArrayBuffer` issue, keep its protections enabled. If you have the source document, export it from LibreOffice Writer. You can also open the PDF in Word if you have a license.

**Check the result.** Both tables survived the two-page test. Four paragraphs became two. Review the text before reusing the editable document.

<details>
<summary>Optional command-line conversion for a local file</summary>

With the [test dependencies](../scripts/README.md) installed, run this block from the repository root. Enter the full path to a trusted file without quotation marks.

```powershell
$archivo = Read-Host 'Full path to the DOCX or PDF'
node.exe .\scripts\convertir.cjs $archivo
```

The tool writes the result next to the original with the suffix `-exportado.pdf` or `-editable.docx`. It stops if the output file already exists.

</details>

## 4. OliveTin and Gitleaks

OliveTin makes a predefined command available as a button in the browser. Here the button runs Gitleaks, a scanner that flags possible passwords, tokens and access keys left in files. Before sharing a project, you can check a read-only copy and see a count of findings without displaying their values on the dashboard.

1. Choose a copy of a project you own. Place it in `/srv/entrada` inside the analysis CT. Give the `olivetin` account read-only access. Keep NAS mounts and repository access keys out of this folder.
2. In OliveTin, select **Revisar proyectos con Gitleaks**. The action scans supported files in the folder without running the project.
3. Once the action finishes, read the summary from the analysis CT’s private console.

```bash
cat /var/lib/olivetin/resumen.json
```

**Check the result.** The timestamp should match the latest run. If it is older, check read permissions and job status. Zero findings covers only the material scanned. The scan skips Git history and applies a 10 MB limit per file.

Review any matches privately. If you confirm that a real credential was exposed, revoke it with the issuing service and replace it.

## 5. PairDrop

PairDrop transfers a file between two devices while both browsers are open. You can send a photo from your phone to your PC and accept the download there without uploading it to the cloud first. If you want to keep a copy on the server and retrieve it later while away from home, use Nextcloud.

![Two sessions on one PC with a discovered peer](../images/capturas/pairdrop.png)

### Send a file

1. Start the PairDrop CT and connect both devices to the home network. On the PC, open PairDrop from Homepage over HTTP on port 3000 of the host.
2. On the phone, open the same address. If the PC appears, confirm the name shown on its screen, select it and send a small test file.
3. If both pages load but the devices cannot see each other, create a temporary room on the PC. On the phone choose **Join a temporary public room** and enter the five letters. The six-digit code pairs devices. If the room closes, create another. [PairDrop room guide](https://github.com/schlagmichdoch/PairDrop#temporary-public-rooms).
4. Accept the download on the receiving device, open the file and verify its contents. Close the room. Separate browser sessions can appear as different participants.

### If the phone cannot open the page

In this lab, the Android phone could reach the PC, and the PC could reach the host. The phone could not reach the host directly. The [verified Android-to-Windows transfer](../tests/README.md) used a temporary relay on the PC restricted to that phone for the session. The relay was removed afterward. Repeating that route requires a new authorized relay session.

- While the relay is active, the PC keeps the host address. The phone uses the PC’s address and temporary port. Both must reach the same PairDrop server. If the QR code points to an address the phone cannot reach, enter the room code on the page that does load.
- For `ERR_ADDRESS_UNREACHABLE`, check the Wi-Fi address and gateway. Temporarily turn off cellular data and test the same host over HTTPS on port 8006. If a certificate warning appears, close the tab without accepting it.
- If both ports fail, check connectivity to the host and Wi-Fi client isolation. If Proxmox responds, check port 3000 and the [forwarding rule](operacion.md). Turn cellular data back on after testing.

## 6. Tailscale

Tailscale connects authorized devices over a virtual private network (VPN). When your phone is on cellular data, the VPN lets it reach Nextcloud using the server’s private HTTPS name. In this lab, remote access is limited to the cloud. The Proxmox console, the NAS and the other applications stay on the home network.

1. On Windows, open Tailscale from the system tray. On [Android](https://play.google.com/store/apps/details?id=com.tailscale.ipn), open the app and connect the VPN.
2. Check for **Connected** and confirm that the cloud server is online in the same private network. You do not need an exit node.
3. Open the full HTTPS address for Nextcloud. The IP alone may fail. When replacing a phone, review the new client’s authorization. If you lose a device, revoke it in Tailscale and remove its sessions in Nextcloud.

**Check the result.** With Wi-Fi off and cellular data enabled, the phone should reach the Nextcloud sign-in page or an existing session. Continue to [step 7](#7-nextcloud) to open a file.

## 7. Nextcloud

Nextcloud is a file storage service running on your own server. You can create folders, upload a photo from your phone and open it later on your PC, even if the phone is off. Tailscale provides the private connection, while Nextcloud manages the files in your account. The 200 GiB personal quota is separate from the shared folders on the NAS.

[Access and HTTPS checks](../tests/galeria.md) · [Internal diagnostics](../tests/cuarta-ronda.md)

1. With Tailscale connected, open the cloud’s HTTPS name. Use your daily account, password and authenticator code. The diagnostic port is for internal use.
2. On the phone, open **Files**, select **+**, create a folder called **Test** and upload a sample image. Wait for the upload to finish.
3. On your PC, sign in to Nextcloud with the same account, open **Test** and view the image. To use the [Android app](https://play.google.com/store/apps/details?id=com.nextcloud.client), select **Log in**, enter the full HTTPS name and authorize the app in the browser.
4. Check the storage indicator. The **200 GiB** quota may appear as **200 GB**. For large files, try the sync client. Per-request limits are separate from the account quota. Keep a separate copy of important documents.

**Check the result.** The image should open on the second device. The lab verified file access and an upload from Android over cellular data. A separate server-side WebDAV test uploaded 136 MiB in 17 chunks.

## 8. Semaphore UI

Semaphore UI is a dashboard for organizing automation jobs. Ansible runs the instructions, and an inventory lists the machines they apply to. The first exercise queries the operating system of the automation container itself. It gives you a way to practice choosing a target, repeating a task and checking the result before managing other systems.

1. Start the automation CT. To practice without sending passwords over HTTP, open that CT’s console in Proxmox. The example uses the service account and inventory from the [operations guide](operacion.md#analizador-e-inventario).
2. In the CT console, run the following as root to check the targets. Names starting with `@` are groups.

```bash
inv=/var/lib/semaphore/inventario.ini
runuser -u semaphore -- env LC_ALL=C.UTF-8 ansible-inventory -i "$inv" --graph
```

3. Continue only if `localhost` is the sole host. Run this read-only query in the same console.

```bash
runuser -u semaphore -- env LC_ALL=C.UTF-8 ansible localhost \
  -i "$inv" -c local -m ansible.builtin.command -a "uname -s"
```

4. If you have encrypted access to the dashboard, sign in with your Semaphore account, open **Homelab - Ensayo local** and check **Inventarios → Solo localhost**. Keep NAS and cloud credentials out of this exercise.

**Check the result.** The console should show `localhost` and `Linux`. The test queries the container itself through Ansible. The dashboard manages the inventory and jobs. This lab has no task template configured to modify other machines.

## 9. Reactive Resume

Reactive Resume is a résumé editor that keeps the content separate from the layout. You can enter your experience once, save a version, try another template and compare the results before downloading. This lab uses a fictional profile because the local editor runs over HTTP. The PDF preserves the template, while the Word export lets you keep editing the text.

[Verified editing and exports](../tests/quinta-ronda.md) · [Screenshots](../tests/galeria.md)

1. Start the editor CT and choose **Español** to match the screenshots. Use a unique test password.
2. Choose **Iniciar sesión** to sign in or **Construye tu currículum** to register. Select **Empezar en blanco**. To rename the draft, open the title menu and select **Rebautizar**.
3. Under **Escribir → Lo esencial**, enter a name, headline, contact details and location. In **Secciones**, add a summary, experience and skills. Press Enter after each keyword.
4. For the experience dates, try `2024-01` and `2026-06`. Wait for **Guardado**. In **Historial de versiones**, save a first version named **Base**.
5. Under **Diseño → Plantilla**, select **Bronzor** and choose **Usar esta plantilla**. Check dates and contact details in **Revisión**. The sample passed all 22 checks.
6. Save a second version under a different name. Keep the document as a draft, sign out, sign back in and open **Documentos**.
7. Choose **Descargar PDF** to preserve the layout. For an editable copy, open the adjacent arrow and choose **Word (.docx)**.

**Check the result.** Find both versions in the history. Verify that the PDF preserves the template and that the Word file includes your sections before shutting down the CT.

## 10. UpSnap

UpSnap sends a wake-up signal across the network to a computer that supports Wake-on-LAN. For example, you could wake a wired desktop from another room. The target computer must support the feature and be able to receive the signal. The lab verified the application and its permission to send pings. Waking a physical computer remains untested.

1. Start the CT and request `/api/health` from the UpSnap server. An HTTP 200 response indicates that the application is available.
2. To check the ping permission, run these commands inside the CT.

```bash
id -g upsnap
sysctl -n net.ipv4.ping_group_range
```

3. Compare the UpSnap group ID with the start and end of the allowed range. In this setup all three numbers should match. The permission was checked after restarting the CT.
4. For a future wake-up test, choose a computer you own with Ethernet and Wake-on-LAN enabled in both firmware and the network adapter. Confirm that broadcasts can reach its network segment. Once you have encrypted access, register its name, IP and MAC address.
5. Put the machine to sleep or in a supported power-off state. Send a single wake-up request and physically check whether it wakes up.

**Check the result.** Ping alone can be misleading. If the machine stays asleep, check its adapter settings and the network path. The service bridge is internal. UpSnap shuts down with Proxmox, so it cannot wake its own host.

---

[Back to tasks](#choose-a-task) · [What to keep running](gestion-servicios.md) · [Browse screenshots](../tests/galeria.md)
