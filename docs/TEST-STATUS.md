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
| Direct SSH-shell `--on-printer` mode | Added; offline tests for local execution, rollback payload and safety checks. Physical printer test pending. |
| Other firmware versions, printers and client OS versions | Not tested. |

EN: Publish real screenshots only after checking that no private settings, network details, identifying account names or serial numbers are visible. Label the software version and hardware actually used.

RU: Публикуйте реальные скриншоты только после проверки отсутствия приватных настроек, сетевых адресов, идентификаторов аккаунтов и серийных номеров. Указывайте фактическую версию и оборудование.

ES: Publicá capturas reales solo después de comprobar que no se ven configuraciones privadas, detalles de red, nombres de cuentas ni números de serie. Indicá la versión y el hardware realmente usados.
