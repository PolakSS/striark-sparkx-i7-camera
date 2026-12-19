# Changelog / История изменений / Cambios

## 1.2.0-beta.3 — Native video deletion / Штатное удаление видео / Borrado nativo de videos

**EN:** Single-video deletion from both gallery views via the reviewed native Creality protocol, gated by matching native binary fingerprints, explicit confirmation, and a fresh idle check. The UI verifies the updated catalog and missing media files rather than assuming success. Playback also uses the physical video path for native-renamed entries. No vendor binaries are distributed. Hardware validation pending.

**RU:** Удаление выбранного таймлапса из обоих видов галереи через изученный штатный протокол Creality. Условия: совпадение контрольных сумм системных бинарников, явное подтверждение и свежая проверка простоя. Интерфейс проверяет каталог и отсутствие медиафайлов. Воспроизведение переименованных штатными средствами видео использует физический путь. Бинарники прошивки не распространяются. Проверка на принтере предстоит.

**ES:** Borrado individual desde ambas vistas mediante el protocolo nativo de Creality revisado, condicionado a huellas de binarios coincidentes, confirmación explícita y comprobación reciente de inactividad. La interfaz verifica el catálogo actualizado y la ausencia de los archivos. La reproducción de entradas renombradas usa la ruta física. No se distribuyen binarios del firmware. Pendiente de validación en hardware.

## 1.2.0-beta.2 — Gallery / Галерея / Galería

**EN:** Scrollable thumbnails at a consistent size, compact list mode, remembered view, visible dates and sizes, preserved playback and downloads. File deletion remains pending verification of the native Creality protocol. Hardware validation pending.

**RU:** Прокручиваемая сетка без сжатия карточек, компактный список, сохранение выбранного вида, видимые даты и размеры, сохранены воспроизведение и скачивание. Удаление файлов отложено до проверки штатного протокола Creality. Проверка на принтере предстоит.

**ES:** Miniaturas desplazables sin comprimir tarjetas, modo de lista compacto, vista recordada, fechas y tamaños visibles, reproducción y descargas conservadas. El borrado queda pendiente de verificar el protocolo nativo de Creality. Falta la validación en hardware.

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

- EN: Added explicit `--on-printer` execution with root, data-volume and local-address guards, reusing the exact same transaction code without nested SSH. ZIP acquisition, preflight, Spanish camera registration, media verification and rollback verified on an already patched physical SPARKX i7 (firmware 1.1.5.10, built-in Python 3.9.12, no Git or unzip), without restarting Moonraker or reloading nginx. ZIP is now the recommended method. All 17 offline tests passed in Ubuntu and Windows CI; a clean physical installation is still pending.
- RU: Добавлен явный режим `--on-printer` с проверками root, раздела данных и принадлежности IP; тот же код транзакций без второго SSH. Скачивание и распаковка ZIP, предварительная проверка, смена языка регистрации камеры на испанский, проверка медиа и откат проверены на уже модифицированном физическом SPARKX i7 (прошивка 1.1.5.10, штатный Python 3.9.12, без Git и unzip), без перезапуска Moonraker и перезагрузки nginx. ZIP теперь рекомендуемый способ. Все 17 офлайн-тестов прошли в CI Ubuntu и Windows; чистая установка ещё предстоит.
- ES: Se añadió `--on-printer` con comprobaciones de root, volumen de datos y dirección local, reutilizando la misma transacción sin otra conexión SSH. Descarga y extracción ZIP, comprobación, cambio del registro de cámara al español, verificación de multimedia y reversión comprobados en una SPARKX i7 física ya modificada (firmware 1.1.5.10, Python 3.9.12 incorporado, sin Git ni unzip), sin reiniciar Moonraker ni recargar nginx. ZIP es ahora el método recomendado. Las 17 pruebas sin conexión pasaron en CI de Ubuntu y Windows; falta probar una instalación limpia en hardware.

## 1.1.1 — Prior private hardware-tested UI / Прежняя проверенная версия интерфейса / Interfaz privada anterior probada en hardware

Reserved space for Fluidd's camera label and fullscreen control. Native time-lapse playback, covers, gallery, LED and capture counter implemented in v1.1.x. Tested on an i7 running 1.1.5.10. These builds are not distributed separately because they were tailored to one local setup. The public beta derives from this work.

Оставлено место для подписи камеры и полноэкранной кнопки Fluidd. В v1.1.x реализованы галерея, просмотр таймлапсов, подсветка и счётчик захватов. Проверено на i7 с 1.1.5.10. Частные сборки не распространяются отдельно.

Se reservó espacio para la etiqueta de cámara y el botón de pantalla completa de Fluidd. En v1.1.x se incorporaron galería, reproducción, luz y contador de capturas. Probado en un i7 con 1.1.5.10. Las compilaciones privadas no se distribuyen por separado.
