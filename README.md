# STRIARK Camera for SPARKX i7

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md)

A local camera and time-lapse extension for **Creality SPARKX i7**, designed for the Fluidd interface embedded in OrcaSlicer. It uses the printer's existing WebRTC camera, lighting controls, native recording and MP4 files.

![STRIARK Camera live view in OrcaSlicer](docs/screenshots/live-camera.webp)

*Live camera on a real SPARKX i7: STRIARK Camera v1.2.0-beta.1, firmware 1.1.5.10, Russian UI.*

| Time-lapse gallery (Russian UI) | MP4 playback and download (Spanish UI) |
| --- | --- |
| [![Time-lapse gallery (Russian UI)](docs/screenshots/gallery-ru.webp)](docs/screenshots/gallery-ru.webp) | [![MP4 playback and download (Spanish UI)](docs/screenshots/playback-es.webp)](docs/screenshots/playback-es.webp) |

**Status: v1.2.0-beta.3 — native video deletion preview, pending hardware validation.** The hardware results below refer to v1.2.0-beta.1 and earlier. The earlier v1.1.1 interface, native time-lapse APIs and media routes were tested on a real SPARKX i7 running firmware **1.1.5.10**, including an OrcaSlicer 2.5.4 print that produced an MP4. The public beta successfully upgraded v1.1.1 and rolled back to the previous version on that physical printer; both operations completed without restarting Moonraker or reloading nginx. The recommended SSH-only ZIP workflow was also tested on the same printer with its built-in Python 3.9.12, without Git or unzip: download, extraction, preflight, a camera-language registration change to Spanish, media verification and rollback all succeeded. No services were restarted. A fresh installation on a printer with the original firmware configuration has not yet been tested. Other firmware, platforms and printers are unverified. Back up and use the preflight first.

## Features

- Live WebRTC camera with aspect-ratio preservation, explicit playback/retry and a separate-window link.
- Native LED light control and time-lapse preference (change between prints).
- Capture counter during printing, when supported by the printer's Moonraker.
- Local gallery with scrollable thumbnails or a compact list (remembers your view), filenames, date, duration, file size, MP4 playback and per-video downloads. Single-video deletion with explicit confirmation and verification is available only with the reviewed native binary pair and while the printer is idle.
- English, Russian and Spanish UI; automatic browser-language selection or explicit language.
- Guarded installer, compatibility signatures, persistent backups and a verified rollback path.
- No additional recording process or package installation on the printer. No Creality Cloud account is required for the added local controls.


### Deleting a time-lapse
The trash button is available in both gallery layouts only if the installed firmware's web-server and master-server match the reviewed fingerprints. Select a saved video and confirm its name/date. The printer's native command deletes the local MP4 and cover and updates the catalog; the UI then checks the refreshed catalog and media routes. It does not directly modify the catalog or filesystem. Deletion cannot be undone by the installer rollback; download any video you wish to keep. No cloud deletion is advertised or verified. If deletion is unconfirmed, refresh and inspect the video before repeating. Re-run the installer after firmware changes. Native protocol was established by offline analysis; this beta has not yet been tested on a physical printer.

## Before installing

- SPARKX i7 on your local network, with working **root SSH access that you are authorized to use**. Obtain access using the printer's supported procedure; this project does not unlock or bypass authentication.
- Working local Fluidd on port 4408 and Moonraker on 7125. The existing native camera page on 8000 and Creality control WebSocket on 9999 must work. Verify the firmware version from the printer.
- Recommended: an authorized root SSH session (including PuTTY) and the printer's existing Python 3.8+. No Python, Git or pip packages are needed on the PC. The alternative PC-based method requires Python 3.8+ and OpenSSH on your computer; hardware installation from a Windows PC in that mode is still untested.
- Keep the printer idle and do not start a print while installing or rolling back. Retain your own configuration backup. Firmware files can change after an update.
- Do **not** expose these ports to the Internet. The printer's existing local APIs and added media URLs are not protected by new authentication.

## Recommended installation — SSH and ZIP on the printer (including PuTTY)

This option needs no Python, Git or installer on your PC, only an authorized SSH client. It uses the same compatibility checks, backup and rollback code as the PC-based method. **The ZIP workflow, preflight, language registration change and rollback were verified on a real SPARKX i7 running firmware 1.1.5.10 and Python 3.9.12; a fresh factory-configuration installation is not yet verified.** Keep the printer idle throughout. Use the printer's LAN address, not localhost.

From your PC, connect with `ssh root@192.168.1.100` (replace the example), or open an SSH session in PuTTY using the same address and authorized root account. Verify the SSH host fingerprint before accepting it. Run the following commands **inside the printer's SSH shell**, not on your PC:

```sh
python3 --version
command -v git
df -h /mnt/UDISK
```

Python 3.8+ and enough free space on the mounted data volume are required. Git and a separate unzip utility are not needed. On the tested printer, Git was absent. Choose the following ZIP approach first:

- **Recommended: download the ZIP using built-in Python.** [Download the complete ZIP](https://github.com/PolakSS/striark-sparkx-i7-camera/archive/refs/heads/main.zip) to the printer using Python's standard library (requires working HTTPS certificate verification and Internet access):

  ```sh
  mkdir /mnt/UDISK/striark-camera-zip && cd /mnt/UDISK/striark-camera-zip
  ```

  Continue only if that new directory was created and entered successfully:

  ```sh
  python3 -c 'import urllib.request; urllib.request.urlretrieve("https://github.com/PolakSS/striark-sparkx-i7-camera/archive/refs/heads/main.zip", "source.zip")' && python3 -m zipfile -e source.zip . && cd striark-sparkx-i7-camera-main
  ```

  If the printer cannot reach GitHub, download the ZIP on your PC instead and transfer it as `source.zip` to the newly created directory using an authorized SCP/SFTP client (e.g. WinSCP, if the printer supports its selected protocol). Then run the extraction and `cd` steps above. Do not install Git or extra packages on the printer, bypass TLS verification, or run a downloaded shell script blindly. If transfer is unavailable, use the PC-based installation below.

- **Optional alternative (not tested on the printer): Git**, if it is already installed and the printer can reach GitHub over HTTPS:

  ```sh
  cd /mnt/UDISK && git clone --depth 1 https://github.com/PolakSS/striark-sparkx-i7-camera.git striark-camera-source && cd striark-camera-source
  ```

  Stop if the command fails or that directory already exists. For an existing clone, enter it and use `git pull --ff-only` to update.

For ZIP-based updates, download and extract the new archive into a new directory rather than overwriting the existing source. Keep the previous source and backups.

Review the downloaded source, then use the **actual LAN IPv4 of this printer** in the following commands. First run the check; install only if it succeeds.

```sh
python3 install.py 192.168.1.100 --on-printer --check
```

```sh
python3 install.py 192.168.1.100 --on-printer --lang en
```

The installer verifies root access, the mounted Creality data volume and that the address belongs to this printer, then uses the normal guarded transaction. It does not open a second SSH connection. Refresh Fluidd / OrcaSlicer and save the printed rollback ID. To roll back on an idle printer, from the same source directory:

```sh
python3 install.py 192.168.1.100 --on-printer --rollback BACKUP_ID_FROM_INSTALLER
```

This restores the previous transaction state, not necessarily original firmware. Keep the source and backup; use the precise ID printed by your installation.

## Alternative: PC-based Windows 10/11 installation

For most Windows users, the recommended SSH/ZIP method above only requires PowerShell's OpenSSH client (or PuTTY). If you cannot download or transfer the ZIP to the printer, use this alternative PC-based Python installer. You don't need Git, WSL or a Linux terminal. Run the following in normal PowerShell on your PC, not in the printer's shell.

1. Install [Python for Windows](https://www.python.org/downloads/windows/) (Python 3.12 is a good choice for this beta). Reopen PowerShell and check:

   ```powershell
   python --version
   ssh -V
   ```

   If `python` is unavailable but `py` works, use `py -3` instead of `python` in the remaining commands.

2. If `ssh` is missing, install **OpenSSH Client** in Windows Settings → Optional features, or run the following in a PowerShell window opened **as Administrator**:

   ```powershell
   Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
   ```

   See [Microsoft's OpenSSH instructions](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse). Only the client is needed, not the SSH server. Afterwards return to a normal PowerShell window.

3. [Download the complete ZIP](https://github.com/PolakSS/striark-sparkx-i7-camera/archive/refs/heads/main.zip), extract it with Explorer, then open the extracted folder containing `install.py` and `src`. Click Explorer's address bar, type `powershell` and press Enter.

4. Get the printer's IPv4 address from its network settings. In PowerShell, replace the example address and first check your authorized SSH access:

   ```powershell
   $PrinterIP = "192.168.1.100"
   ssh "root@$PrinterIP"
   ```

   On the first connection, verify the SSH host fingerprint using a trusted source before accepting it. Enter the printer's own authorized root password if requested (typing is not displayed). If connected, type `exit` to return to PowerShell. Do not bypass fingerprint or authentication errors.

5. With the printer idle, run the read-only check. Only if it passes, install. Choose `en`, `ru`, `es` or `auto`:

   ```powershell
   python install.py $PrinterIP --check
   ```

   ```powershell
   python install.py $PrinterIP --lang en
   ```

   Save the printed rollback ID. Refresh the Device tab in OrcaSlicer or Fluidd.

6. If needed, restore the previous state while the printer is idle. Substitute the exact ID from your own installation:

   ```powershell
   python install.py $PrinterIP --rollback BACKUP_ID_FROM_INSTALLER
   ```

   After opening a new PowerShell window, set `$PrinterIP` again and return to the extracted folder. To update from a ZIP, download and extract the latest complete repository into a new folder.

**Windows status:** the installer uses the same Python and OpenSSH workflow as macOS/Linux. The earlier Windows/Python 3.12 offline CI passed; SSH authentication, the real printer installation and Orca's embedded video on Windows still need a hardware test. PuTTY's graphical terminal cannot replace the command-line SSH program used by the installer.

## Install or update

Clone the complete repository (the installer needs the `src/` files):

```sh
git clone https://github.com/PolakSS/striark-sparkx-i7-camera.git
cd striark-sparkx-i7-camera
```

Replace the **example** IP below with your printer's actual IPv4 address.

```sh
python3 install.py 192.168.1.100 --check
python3 install.py 192.168.1.100
```

The preflight only reads known layout and source signatures and tests the existing nginx configuration. If the signatures do not match, stop rather than forcing the patch. During installation the proposed nginx configuration is also tested before files are changed.

For a chosen UI language:

```sh
python3 install.py 192.168.1.100 --lang en
# Alternatives: --lang ru, --lang es, --lang auto
```

The CLI diagnostic output is in English. Refresh Fluidd / OrcaSlicer Device and select **SPARKX i7 Camera**. Other camera entries are left in place. The camera page can also be opened directly at:

```text
http://192.168.1.100:4408/striark-camera.html
```

To change the language in a standalone browser tab, add `?lang=en`, `?lang=ru` or `?lang=es` to that URL.

## What changes on the printer

- A local HTML camera page under `/usr/share/fluidd/`, based on the vendor camera page fetched **from your own printer at install time**.
- A narrowly matched compatibility patch to the legacy installed Moonraker webcam serializer if needed. It returns the missing UI fields. A fresh patch requires a Moonraker restart, **not a Klipper restart**; existing compatible installations do not restart Moonraker.
- Two read-only nginx media routes for numeric MP4/PNG filenames under the native time-lapse video and cover directories. Other requests within the new media prefix are rejected. The existing Fluidd API routing remains unchanged.
- One named database camera registration. If that name already belongs to an unrelated camera the installer stops. The original camera entries and native recording preferences are retained.

The native `videoElapse` setting controls recording; the camera page uses the printer's built-in capture and conversion pipeline. The capture count is a count of capture requests/intent, not independent validation of each frame. The video list comes from the native Creality WebSocket API. HTTP media delivery is on the printer itself; no files are copied to our servers. The vendor WebRTC page may still use its original STUN service for negotiation. The added page is HTML, not an MJPEG or JPEG snapshot endpoint.

## Rollback / uninstall

Every changed transaction stores prior files and camera settings in a private backup directory under `/mnt/UDISK/striark-backup/` and prints a **Rollback ID**.

On an idle printer, use the exact ID printed by v1.2:

```sh
python3 install.py 192.168.1.100 --rollback BACKUP_ID_FROM_INSTALLER
```

This restores the state immediately before that transaction, including removal of a camera/page created by a fresh installation. It refuses to overwrite files or camera settings changed since that install, and checks backup hashes. A rollback also creates a backup of the state it replaces. The earlier private v1.0/v1.1.x backup format is not automatically migrated; an upgrade rollback restores that preceding version, not the original firmware. Retain all backups. If a transaction fails, the installer attempts automatic restoration; if restoration fails, stop and inspect the printed backup instead of repeatedly retrying.

## Troubleshooting

- **Black video in Orca:** try the Play, retry or open-separately buttons. Also test the same page in a normal browser. An embedded WebView may reject WebRTC or autoplay. This is not a guarantee of compatibility and the controls may work even if live video does not. Downloaded MP4 files remain separate from live video. [Example: manual Play button](docs/screenshots/manual-play.webp).
- **Time-lapse toggle disabled:** change recording only between prints; the panel checks the current Moonraker state.
- **Missing recordings:** check the printer's native time-lapse setting and printer-specific slicer profile. In the tested firmware, `M5001 P15` requests frame capture when enabled; related `M5001` lines may contain motion commands. **Do not add, remove or execute those commands blindly.** A finished capture is converted to MP4 by the printer. Not all past jobs necessarily have a saved video.
- **No gallery items after a fresh install:** print a small test with a supported profile and native recording enabled. Wait for the print and native MP4 conversion to finish.
- **Preflight fails or firmware was updated:** do not bypass the signature checks. Report your printer model, firmware, installer version, OS, OrcaSlicer version and a sanitized error message in an issue. Do not post SSH credentials, serial numbers, private IPs, logs containing account identifiers, or configuration backups.

## Development

```sh
python3 -m unittest discover -s tests -v
```

The offline tests include representative synthetic source fixtures, locale consistency, fresh install/rollback simulations, automatic restore on failure and idempotent routes. If Node.js is present the tests also check JavaScript syntax. No printer is contacted. See [AGENTS.md](AGENTS.md) and [CHANGELOG.md](CHANGELOG.md).

This is an independent community project, not affiliated with Creality, OrcaSlicer, Moonraker or Fluidd. The [MIT license](LICENSE) covers original STRIARK project code and documentation; vendor firmware and upstream software remain subject to their respective licenses. No firmware images, copied vendor UI or printer backups are distributed.

[STRIARK](https://striark.com/)
