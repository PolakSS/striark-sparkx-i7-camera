# Changelog / История изменений / Cambios

## 1.2.0-beta.1 — First public preview / Первая публичная бета / Primera beta pública

**EN:** Standalone installer for known legacy webcam and nginx signatures; upgrade path for v1.0/v1.1.x; explicit IP; English, Russian and Spanish interface and guides; private transaction backups and guarded rollback; synthetic offline tests. Fresh hardware installation of this version is not yet validated.

**RU:** Самостоятельный установщик для известных сигнатур старого Moonraker и nginx; обновление v1.0/v1.1.x; явный IP; интерфейс и руководства на трёх языках; приватные копии транзакций и защищённый откат; синтетические офлайн-тесты. Чистая установка этой версии на реальном принтере ещё не проверена.

**ES:** Instalador independiente para firmas conocidas de Moonraker antiguo y nginx; actualización desde v1.0/v1.1.x; IP explícita; interfaz y guías en tres idiomas; copias privadas y reversión protegida; pruebas sintéticas sin conexión. La instalación limpia de esta versión aún no fue validada en hardware.

**Hardware validation / Проверка на принтере / Validación en hardware (2026-12-16):**

- EN: Upgrade from v1.1.1 and rollback completed on a real SPARKX i7 with firmware 1.1.5.10, without restarting Moonraker or reloading nginx. Fresh installation and all localized UI behaviors remain to be verified on hardware.
- RU: Обновление с v1.1.1 и откат выполнены на реальном SPARKX i7 с прошивкой 1.1.5.10, без перезапуска Moonraker и перезагрузки nginx. Чистая установка и полная проверка локализованного интерфейса на принтере ещё предстоят.
- ES: Actualización desde v1.1.1 y reversión completadas en una SPARKX i7 real con firmware 1.1.5.10, sin reiniciar Moonraker ni recargar nginx. Queda pendiente verificar la instalación limpia y todas las funciones de la interfaz localizada en hardware.

**Windows onboarding / Установка с Windows / Instalación desde Windows:**

- EN: Added Windows 10/11 instructions for ZIP, PowerShell, Python and OpenSSH; Windows offline CI and local SSH payload tests. Hardware verification on Windows is pending.
- RU: Добавлена инструкция для Windows 10/11 через ZIP, PowerShell, Python и OpenSSH; настроены офлайн-тесты Windows и тесты подготовки данных для SSH. Проверка реального принтера с Windows ещё предстоит.
- ES: Se añadieron instrucciones para Windows 10/11 con ZIP, PowerShell, Python y OpenSSH, CI sin conexión en Windows y pruebas de preparación de datos para SSH. Falta verificar el hardware desde Windows.

**SSH-shell onboarding / Установка внутри SSH-сеанса / Instalación desde una sesión SSH:**

- EN: Added explicit `--on-printer` execution with root, data-volume and local-address guards, reusing the exact same transaction code without nested SSH. Git/ZIP acquisition options and offline tests added; physical test pending. The earlier Windows/Python 3.12 offline CI passed.
- RU: Добавлен явный режим `--on-printer` с проверками root, раздела данных и принадлежности IP; тот же код транзакций без второго SSH. Описаны варианты Git/ZIP, добавлены офлайн-тесты; проверка на принтере предстоит. Предыдущие тесты Windows/Python 3.12 прошли.
- ES: Se añadió `--on-printer` con comprobaciones de root, volumen de datos y dirección local, reutilizando la misma transacción sin otra conexión SSH. Opciones Git/ZIP y pruebas sin conexión; falta la prueba física. El CI anterior de Windows/Python 3.12 pasó.

## 1.1.1 — Prior private hardware-tested UI / Прежняя проверенная версия интерфейса / Interfaz privada anterior probada en hardware

Reserved space for Fluidd's camera label and fullscreen control. Native time-lapse playback, covers, gallery, LED and capture counter implemented in v1.1.x. Tested on an i7 running 1.1.5.10. These builds are not distributed separately because they were tailored to one local setup. The public beta derives from this work.

Оставлено место для подписи камеры и полноэкранной кнопки Fluidd. В v1.1.x реализованы галерея, просмотр таймлапсов, подсветка и счётчик захватов. Проверено на i7 с 1.1.5.10. Частные сборки не распространяются отдельно.

Se reservó espacio para la etiqueta de cámara y el botón de pantalla completa de Fluidd. En v1.1.x se incorporaron galería, reproducción, luz y contador de capturas. Probado en un i7 con 1.1.5.10. Las compilaciones privadas no se distribuyen por separado.
