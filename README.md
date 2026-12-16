# STRIARK Camera for SPARKX i7

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md)

A local camera and time-lapse extension for **Creality SPARKX i7**, designed for the Fluidd interface embedded in OrcaSlicer. It uses the printer's existing WebRTC camera, lighting controls, native recording and MP4 files.

**Status: v1.2.0-beta.1 — first public preview.** The earlier v1.1.1 interface, native time-lapse APIs and media routes were tested on a real SPARKX i7 running firmware **1.1.5.10**, including an OrcaSlicer 2.5.4 print that produced an MP4. The public beta successfully upgraded v1.1.1 and rolled back to the previous version on that physical printer; both operations completed without restarting Moonraker or reloading nginx. A fresh installation on a printer with the original firmware configuration has not yet been tested. Other firmware, platforms and printers are unverified. Back up and use the preflight first.

## Features

- Live WebRTC camera with aspect-ratio preservation, explicit playback/retry and a separate-window link.
- Native LED light control and time-lapse preference (change between prints).
- Capture counter during printing, when supported by the printer's Moonraker.
- Local gallery with covers, filenames, duration, file size, MP4 playback and downloads.
- English, Russian and Spanish UI; automatic browser-language selection or explicit language.
- Guarded installer, compatibility signatures, persistent backups and a verified rollback path.
- No additional recording process or package installation on the printer. No Creality Cloud account is required for the added local controls.

## Before installing

- SPARKX i7 on your local network, with working **root SSH access that you are authorized to use**. Obtain access using the printer's supported procedure; this project does not unlock or bypass authentication.
- Working local Fluidd on port 4408 and Moonraker on 7125. The existing native camera page on 8000 and Creality control WebSocket on 9999 must work. Verify the firmware version from the printer.
- Python 3.8+ and an SSH client on macOS/Linux. No pip packages are needed. Windows and other models are not tested.
- Keep the printer idle and do not start a print while installing or rolling back. Retain your own configuration backup. Firmware files can change after an update.
- Do **not** expose these ports to the Internet. The printer's existing local APIs and added media URLs are not protected by new authentication.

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

- **Black video in Orca:** try the Play, retry or open-separately buttons. Also test the same page in a normal browser. An embedded WebView may reject WebRTC or autoplay. This is not a guarantee of compatibility and the controls may work even if live video does not. Downloaded MP4 files remain separate from live video.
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
