# Compatibility / Совместимость / Compatibilidad

| Test | Result / Результат / Resultado |
|---|---|
| Real SPARKX i7, firmware 1.1.5.10, prior v1.1.1 interface | Confirmed by the project maintainer. |
| Native `videoElapse` change and restore on idle printer | Confirmed on the same printer. |
| OrcaSlicer 2.5.4 job → native MP4 | Confirmed. |
| Native gallery list, MP4 and cover HTTP routes | Confirmed with prior v1.1.x. |
| v1.2.0-beta.1 synthetic page/nginx/Moonraker signatures, locale parity, transaction/rollback simulations | Offline tests passed. |
| v1.2.0-beta.1 upgrade from v1.1.1 on SPARKX i7, firmware 1.1.5.10 | Passed: preflight, backup, media HTTP verification and camera registration; no Moonraker restart or nginx reload. |
| v1.2.0-beta.1 rollback on the same printer | Passed: backup and rollback completed, without restarting Moonraker or reloading nginx. |
| v1.2.0-beta.1 Russian UI: manual live playback, gallery and MP4 playback | Maintainer screenshots confirm these views on the real printer; full localized UI/function verification still pending. |
| v1.2.0-beta.1 first installation on clean hardware | Not yet tested. |
| Windows 10/11 PowerShell and native OpenSSH client | Earlier Windows/Python 3.12 offline CI passed. Real printer SSH, installation and embedded Orca video not yet tested from Windows. |
| Direct SSH-shell `--on-printer`: ZIP download and extraction | Passed on the real SPARKX i7 with firmware 1.1.5.10 and built-in Python 3.9.12; Git and a standalone unzip utility were absent. No extra packages were installed. |
| Direct SSH-shell `--on-printer`: preflight, camera registration change to Spanish and rollback | Passed on the already patched printer. Video and cover HTTP verification succeeded; no Moonraker restart or nginx reload. Rollback restored the previous registration. |
| v1.2.0-beta.1 Spanish UI: gallery and MP4 playback | Maintainer screenshots confirm the gallery, playback and Spanish download button. Full localized UI/function verification remains pending. |
| Direct Git clone on the printer; first install using `--on-printer` on factory configuration | Not tested. |
| Offline CI for direct SSH mode (17 tests) | Passed on Ubuntu/Python 3.8 and 3.12 and Windows/Python 3.12. |
| v1.2.0-beta.2 gallery layout, compact list, persistence and playback navigation | Offline installer/JavaScript checks passed. Optional synthetic browser regression in tests/test_gallery_browser.cjs; rendering and physical printer validation pending. |
| v1.2.0-beta.3 native deletion protocol | Offline analysis of the locally supplied native binaries confirms matching the full video path, deleting MP4 and cover, and updating the catalog. No physical deletion has been performed. |
| v1.2.0-beta.3 deletion guards and results | Offline synthetic tests cover firmware fingerprint gating, catalog paths, confirmation, current idle status, one mutation, media/catalog verification and timeout. Browser and physical printer validation pending. |
| Other firmware versions, printers and client OS versions | Not tested. |

EN: Publish real screenshots only after checking that no private settings, network details, identifying account names or serial numbers are visible. Label the software version and hardware actually used.

RU: Публикуйте реальные скриншоты только после проверки отсутствия приватных настроек, сетевых адресов, идентификаторов аккаунтов и серийных номеров. Указывайте фактическую версию и оборудование.

ES: Publicá capturas reales solo después de comprobar que no se ven configuraciones privadas, detalles de red, nombres de cuentas ni números de serie. Indicá la versión y el hardware realmente usados.
