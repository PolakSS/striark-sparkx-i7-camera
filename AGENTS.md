# STRIARK Camera — repository instructions

## Scope
- This repository is a standalone, local extension for the Creality SPARKX i7 camera, using native printer facilities. It is not firmware and must not fork or redistribute vendor firmware or an exact copy of the vendor UI.
- Keep the supported firmware and tested version explicit. Do not claim a new hardware test unless it actually occurred.
- User-facing documentation and UI strings must be kept in sync in English, Russian and Spanish. CLI diagnostics may remain in English.

## Safety and compatibility
- Prefer the existing native WebRTC, Creality WebSocket and Moonraker APIs; do not add another capture or encoder process.
- Never bypass root authentication or include a default printer password. Require an explicit printer IPv4 address and authorized SSH access.
- Do not install, remove, restart services or change recording preferences while a printer is printing. Do not send or modify motion/heater G-code for the camera integration.
- Treat unknown firmware, paths, signatures or unrelated camera names as incompatibility. No force flag that skips safety checks.
- Preserve other webcam entries and do not edit native recording preferences directly. The UI reads and writes only supported light and time-lapse keys. Native single-video deletion is allowed only after explicit confirmation and a fresh print-idle check, with matching reviewed web-server and master-server binary hashes at install time, an exact catalog path under the media directory, and read-only post-action verification. Never guess commands, delete files directly or edit the native catalog.
- Keep backups on the printer and verify hashes before rollback. Restore on failure and report if restoration fails. Keep service restarts minimal.
- Media URLs allow only numeric MP4 or PNG names from the documented media directories. Never expose config, logs, account data, print files or arbitrary path reads. Do not port-forward printer APIs.
- Never commit real printer IP addresses, serial numbers, SSH keys, logs, G-code, print history, vendor code, or printer backups. Tests and screenshots use synthetic data.

## Structure
- `install.py`: CLI, printer page validation, SSH wrapper, and explicit `--on-printer` mode. The on-printer mode must check authorized root, the Creality data mount and local IPv4 ownership, then use the identical guarded transaction. Never bypass these checks or require installing packages on the printer.
- `src/remote.py`: guarded remote installation/rollback.
- `src/camera.html`: original localized UI layer.
- `tests/`: offline compatibility and transaction tests.
- `docs/`: sanitized demonstrations and explanatory material.

## Development
Run `python3 -m unittest discover -s tests -v` before a commit. Keep changes small and preserve existing installations. Test fresh and upgraded installations on an idle physical i7 before declaring a stable release. Offline tests are not a substitute for hardware validation.
