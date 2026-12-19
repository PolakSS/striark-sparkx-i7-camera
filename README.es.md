# STRIARK Camera para SPARKX i7

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md)

Extensión local de cámara y timelapses para **Creality SPARKX i7**, pensada para Fluidd, incluso en la pestaña Device de OrcaSlicer. Usa la cámara WebRTC, los controles de luz, la grabación y los archivos MP4 nativos de la impresora.

![Cámara en vivo de STRIARK en OrcaSlicer](docs/screenshots/live-camera.webp)

*Vista en vivo en una SPARKX i7 real: STRIARK Camera v1.2.0-beta.1, firmware 1.1.5.10, interfaz en ruso.*

| Galería de timelapses (español) | Reproducción y descarga de MP4 (español) |
| --- | --- |
| [![Galería de timelapses (español)](docs/screenshots/gallery-es.webp)](docs/screenshots/gallery-es.webp) | [![Reproducción y descarga de MP4 (español)](docs/screenshots/playback-es.webp)](docs/screenshots/playback-es.webp) |

**Estado: v1.2.0-beta.3 — versión preliminar del borrado nativo de videos, pendiente de validación en hardware.** Los resultados de hardware descritos abajo corresponden a v1.2.0-beta.1 y anteriores. La interfaz anterior v1.1.1, los controles nativos de timelapse y las rutas de video fueron probados en una SPARKX i7 real con firmware **1.1.5.10**, incluida una impresión desde OrcaSlicer 2.5.4 que produjo un MP4. La actualización desde v1.1.1 a esta beta pública y la reversión a la versión anterior se probaron correctamente en esa impresora física, sin reiniciar Moonraker ni recargar nginx. En esa misma impresora también se probó el método recomendado por SSH y ZIP con Python 3.9.12 incorporado, sin Git ni unzip: descarga, extracción, comprobación previa, cambio del registro de la cámara al español, verificación de multimedia y reversión correctos. No se reiniciaron servicios. Todavía no se probó una instalación limpia con la configuración original del firmware. No se probaron otros firmwares, plataformas ni modelos. Hacé una copia de seguridad y ejecutá primero la comprobación.

## Funciones

- Video WebRTC con proporciones conservadas, reproducción manual, recarga y apertura en otra ventana.
- Control nativo de la luz y activación de timelapse entre impresiones.
- Contador de capturas durante la impresión cuando el Moonraker de la impresora lo admite.
- Galería local con miniaturas desplazables o lista compacta (recuerda la vista), nombres, fecha, duración, tamaño, reproducción y descarga de cada MP4. El borrado individual con confirmación y verificación solo está disponible con el par de binarios revisado y entre impresiones.
- Interfaz en español, inglés y ruso; selección automática o explícita de idioma.
- Instalación con comprobaciones de compatibilidad, copias de seguridad y reversión.
- Sin procesos adicionales de grabación ni paquetes nuevos en la impresora. No hace falta una cuenta de Creality Cloud para los controles locales añadidos.


### Eliminar un timelapse
La papelera está disponible en ambas vistas si web-server y master-server del firmware instalado coinciden con las huellas revisadas. Seleccioná un video guardado y confirmá el nombre y la fecha. El comando nativo de la impresora elimina el MP4 local y su portada, actualiza el catálogo, y la interfaz verifica el catálogo y las rutas multimedia. No modifica directamente el catálogo ni los archivos. La reversión del instalador no recupera los timelapses borrados: descargá los videos que quieras conservar. No se afirma ni se verificó el borrado en la nube. Si no se confirma, actualizá la galería y verificá el video antes de repetir. Volvé a ejecutar el instalador después de cambiar el firmware. El protocolo se confirmó mediante análisis sin conexión; esta beta aún no fue probada en una impresora física.

## Antes de instalar

- Una SPARKX i7 en tu red local con **acceso root por SSH autorizado**. Obtenelo por el procedimiento admitido por la impresora; el proyecto no desbloquea la impresora ni evita la autenticación.
- Fluidd local (puerto 4408), Moonraker (7125), la página de cámara nativa (8000) y WebSocket de Creality (9999) funcionando. Comprobá la versión del firmware desde la impresora.
- Se recomienda una sesión SSH root autorizada (incluido PuTTY) y el Python 3.8+ que ya tiene la impresora. No necesitás Python, Git ni paquetes pip en tu PC. El método alternativo desde la computadora requiere Python 3.8+ y OpenSSH en la PC; todavía no se probó ese método desde Windows en hardware real.
- Dejá la impresora inactiva y no inicies una impresión durante la instalación o reversión. Conservá tu propia copia de la configuración. Las actualizaciones de firmware pueden modificar los archivos del sistema.
- **No expongas esos puertos a Internet.** Las API locales existentes y las rutas de multimedia añadidas no tienen una autenticación nueva.

## Instalación recomendada — SSH y ZIP en la impresora (incluido PuTTY)

No necesitás Python, Git ni un instalador en tu computadora: alcanza con un cliente SSH. Se utilizan las mismas comprobaciones de compatibilidad, copias y reversión que en la instalación desde la PC. **El método ZIP, la comprobación previa, el cambio de idioma del registro y la reversión se verificaron en una SPARKX i7 real con firmware 1.1.5.10 y Python 3.9.12; todavía falta probar una instalación con la configuración original del firmware.** Dejá la impresora inactiva y usá su IP de la red local, no localhost.

Conectate desde tu computadora con `ssh root@192.168.1.100` (reemplazá la dirección de ejemplo) o abrí una sesión SSH en PuTTY con la misma dirección y tu cuenta root autorizada. Verificá la huella SSH con una fuente confiable antes de aceptarla. Ejecutá los siguientes comandos **en la consola SSH de la impresora**, no en tu PC:

```sh
python3 --version
command -v git
df -h /mnt/UDISK
```

Se requieren Python 3.8+ y espacio libre en el volumen de datos montado. No hacen falta Git ni un programa unzip separado. La impresora probada no tenía Git. Elegí primero el método ZIP:

- **Recomendado: descargar el ZIP con Python incorporado.** Podés descargar el [ZIP completo](https://github.com/PolakSS/striark-sparkx-i7-camera/archive/refs/heads/main.zip) en la impresora con la biblioteca estándar de Python (requiere acceso a Internet y verificación HTTPS funcional):

  ```sh
  mkdir /mnt/UDISK/striark-camera-zip && cd /mnt/UDISK/striark-camera-zip
  ```

  Continuá solo si se creó la carpeta nueva y pudiste entrar en ella:

  ```sh
  python3 -c 'import urllib.request; urllib.request.urlretrieve("https://github.com/PolakSS/striark-sparkx-i7-camera/archive/refs/heads/main.zip", "source.zip")' && python3 -m zipfile -e source.zip . && cd striark-sparkx-i7-camera-main
  ```

  Si la impresora no puede acceder a GitHub, descargá el ZIP en tu PC y transferilo como `source.zip` a la carpeta nueva usando un cliente SCP/SFTP autorizado (por ejemplo, WinSCP, si la impresora admite el protocolo seleccionado). Después ejecutá los pasos de extracción y cambio de carpeta del comando anterior. No instales Git ni paquetes adicionales en la impresora, no desactives la verificación TLS ni ejecutes scripts de shell descargados a ciegas. Si la transferencia no está disponible, usá la instalación desde la computadora descrita abajo.

- **Alternativa opcional (no probada en la impresora): Git**, si ya está instalado y la impresora puede acceder a GitHub por HTTPS:

  ```sh
  cd /mnt/UDISK && git clone --depth 1 https://github.com/PolakSS/striark-sparkx-i7-camera.git striark-camera-source && cd striark-camera-source
  ```

  Si falla el comando o ya existe esa carpeta, detenete. Para actualizar un clon existente, entrá en su carpeta y ejecutá `git pull --ff-only`.

Para actualizar mediante ZIP, descargá y extraé el archivo nuevo en otra carpeta, sin sobrescribir los archivos anteriores. Conservá las fuentes anteriores y las copias de seguridad.

Revisá el código descargado y reemplazá la IP de ejemplo por **la IPv4 real de esta impresora en la red local**. Primero ejecutá la comprobación; instalá únicamente si pasa:

```sh
python3 install.py 192.168.1.100 --on-printer --check
```

```sh
python3 install.py 192.168.1.100 --on-printer --lang es
```

El instalador comprueba el acceso root, el volumen de datos Creality montado y que la dirección pertenece a la propia impresora. Luego usa la transacción protegida habitual sin abrir otra conexión SSH. Actualizá Fluidd / OrcaSlicer y conservá el Rollback ID. Para revertir con la impresora inactiva, desde la misma carpeta:

```sh
python3 install.py 192.168.1.100 --on-printer --rollback BACKUP_ID_FROM_INSTALLER
```

Se restaura el estado anterior a la transacción, no necesariamente el firmware original. Conservá los archivos fuente y las copias, y usá el ID exacto de tu instalación.

## Alternativa: instalación desde una computadora Windows 10/11

Para la mayoría de los usuarios de Windows basta el cliente OpenSSH en PowerShell (o PuTTY) para usar el método recomendado por SSH y ZIP de arriba. Si no podés descargar o transferir el ZIP a la impresora, usá este instalador alternativo de Python desde la PC. No necesitás Git, WSL ni una terminal Linux. Ejecutá los comandos siguientes en PowerShell normal en la computadora, no en la consola de la impresora.

1. Instalá [Python para Windows](https://www.python.org/downloads/windows/) (Python 3.12 es una buena opción para esta beta). Volvé a abrir PowerShell y comprobá:

   ```powershell
   python --version
   ssh -V
   ```

   Si `python` no está disponible pero funciona `py`, usá `py -3` en lugar de `python` en los comandos siguientes.

2. Si falta `ssh`, instalá **Cliente OpenSSH** desde Configuración de Windows → Características opcionales o ejecutá lo siguiente en PowerShell abierto **como administrador**:

   ```powershell
   Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
   ```

   Consultá la [guía de OpenSSH de Microsoft](https://learn.microsoft.com/es-es/windows-server/administration/openssh/openssh_install_firstuse). Solo hace falta el cliente, no el servidor SSH. Después volvé a una ventana normal de PowerShell.

3. [Descargá el ZIP completo](https://github.com/PolakSS/striark-sparkx-i7-camera/archive/refs/heads/main.zip), extraelo con el Explorador y abrí la carpeta que contiene `install.py` y `src`. Hacé clic en la barra de direcciones del Explorador, escribí `powershell` y pulsá Enter.

4. Buscá la IPv4 de la impresora en su configuración de red. En PowerShell, reemplazá la dirección de ejemplo y comprobá primero tu acceso SSH autorizado:

   ```powershell
   $PrinterIP = "192.168.1.100"
   ssh "root@$PrinterIP"
   ```

   En la primera conexión, verificá la huella de la clave SSH con una fuente confiable antes de aceptarla. Si se solicita, ingresá la contraseña root autorizada de tu impresora (los caracteres no se muestran). Una vez conectado, escribí `exit` para volver a PowerShell. No omitas errores de huella o autenticación.

5. Con la impresora inactiva, ejecutá la comprobación de solo lectura. Instalá únicamente si pasa la comprobación. Elegí `es`, `en`, `ru` o `auto`:

   ```powershell
   python install.py $PrinterIP --check
   ```

   ```powershell
   python install.py $PrinterIP --lang es
   ```

   Guardá el Rollback ID que se muestra. Actualizá la pestaña Device de OrcaSlicer o Fluidd.

6. Si hace falta, restaurá el estado anterior con la impresora inactiva. Reemplazá el ID por el valor exacto que mostró tu instalación:

   ```powershell
   python install.py $PrinterIP --rollback BACKUP_ID_FROM_INSTALLER
   ```

   Si abrís otra ventana de PowerShell, volvé a definir `$PrinterIP` y entrá en la carpeta extraída. Para actualizar desde ZIP, descargá y extraé la versión completa más reciente en otra carpeta.

**Estado en Windows:** se utiliza el mismo instalador de Python y OpenSSH que en macOS/Linux. Las pruebas anteriores sin conexión en Windows/Python 3.12 pasaron; queda pendiente probar la autenticación SSH, la instalación en una impresora real y el video integrado de Orca en Windows. La terminal gráfica de PuTTY no reemplaza el cliente SSH de línea de comandos que usa el instalador.

## Instalación o actualización

Cloná el repositorio completo (el instalador necesita los archivos `src/`):

```sh
git clone https://github.com/PolakSS/striark-sparkx-i7-camera.git
cd striark-sparkx-i7-camera
```

Reemplazá la dirección IP **de ejemplo** por la IPv4 real de tu impresora.

```sh
python3 install.py 192.168.1.100 --check
python3 install.py 192.168.1.100
```

La comprobación previa solo lee la estructura y las firmas del código y prueba la configuración actual de nginx. Si no coincide, detenete en vez de forzar el parche. Durante la instalación también se valida la configuración propuesta antes de modificar los archivos.

Para seleccionar un idioma:

```sh
python3 install.py 192.168.1.100 --lang es
# Alternativas: --lang en, --lang ru, --lang auto
```

Los mensajes de diagnóstico de la terminal están en inglés. Actualizá Fluidd o Device de OrcaSlicer y seleccioná **SPARKX i7 Camera**. Las demás cámaras no se cambian. También podés abrir la página directamente:

```text
http://192.168.1.100:4408/striark-camera.html
```

Para cambiar el idioma en una pestaña independiente, agregá `?lang=es`, `?lang=en` o `?lang=ru` a esa URL.

## Qué cambia en la impresora

- Una página HTML en `/usr/share/fluidd/`, a partir de la página del fabricante leída **de tu propia impresora en el momento de instalar**.
- Un parche acotado de compatibilidad al serializador de cámaras del Moonraker antiguo instalado, si le faltan los campos requeridos por Fluidd. La primera aplicación del parche requiere reiniciar Moonraker, **no Klipper**. Si ya existe una versión compatible, no se reinicia Moonraker.
- Dos rutas estáticas de nginx de solo lectura para nombres numéricos de archivos MP4/PNG en los directorios nativos de video y portadas. Se rechazan otras solicitudes dentro del nuevo prefijo. Las rutas originales de Fluidd se conservan.
- Un registro de cámara en la base de datos. Si el nombre corresponde a otra cámara, la instalación se detiene. No se cambian las otras cámaras ni las preferencias nativas de grabación.

La opción nativa `videoElapse` controla la grabación; la impresora captura y convierte el video. El contador refleja las solicitudes de captura, no una comprobación independiente de cada fotograma. La galería obtiene la lista a través del WebSocket nativo de Creality. La impresora entrega los archivos por HTTP; no los copiamos a servidores externos. La página WebRTC original puede seguir usando su servicio STUN para negociar la conexión. La página de cámara es HTML, no una instantánea JPEG ni un flujo MJPEG.

## Reversión / desinstalación

Cada transacción con cambios guarda los archivos y la configuración de cámara anteriores en un directorio privado dentro de `/mnt/UDISK/striark-backup/` e indica un **Rollback ID**.

Con la impresora inactiva, usá el ID exacto que mostró la versión v1.2:

```sh
python3 install.py 192.168.1.100 --rollback BACKUP_ID_FROM_INSTALLER
```

Restaura el estado justo antes de la transacción, incluida la eliminación de la página y la cámara creadas durante una instalación inicial. Comprueba los hashes de las copias y se niega a sobrescribir archivos o configuraciones de cámara modificados después de instalar. La reversión también crea una copia de seguridad del estado que reemplaza. El formato de las copias de las versiones privadas v1.0/v1.1.x no se migra automáticamente; revertir una actualización restaura la versión anterior, no el firmware original. Conservá las copias. Si falla una transacción, el instalador intenta restaurar el estado; si falla la restauración, revisá la copia indicada en vez de insistir a ciegas.

## Solución de problemas

- **Pantalla negra en Orca:** probá los botones Reproducir, recargar o abrir aparte. Verificá la misma página en un navegador normal. El WebView integrado puede impedir WebRTC o el inicio automático; la compatibilidad no está garantizada. Los MP4 son independientes del video en vivo. [Ejemplo: botón de reproducción manual](docs/screenshots/manual-play.webp).
- **Botón de timelapse desactivado:** cambiá la preferencia entre impresiones; el panel comprueba el estado de Moonraker.
- **Faltan grabaciones:** comprobá la opción nativa de timelapse y el perfil específico de la impresora. En el firmware estudiado, `M5001 P15` solicita una captura cuando está habilitada la grabación; otras líneas `M5001` pueden incluir movimientos. **No agregues, elimines ni ejecutes esos comandos a ciegas.** La impresora convierte la grabación a MP4 al terminar; no todos los trabajos pasados tienen necesariamente video.
- **Galería vacía al instalar:** terminá una impresión de prueba pequeña con un perfil admitido y timelapse activado. Esperá la conversión nativa del MP4.
- **Falla de comprobación o firmware actualizado:** no evites las verificaciones. Al abrir un issue, indicá el modelo, versión del firmware, versión del instalador, sistema operativo, versión de OrcaSlicer y error sin datos sensibles. No compartas contraseñas SSH, números de serie, IP privadas, identificadores de cuentas ni copias de configuración.

## Desarrollo

```sh
python3 -m unittest discover -s tests -v
```

Las pruebas sin conexión verifican ejemplos sintéticos, coherencia de traducciones, simulaciones de instalación limpia y reversión, restauración automática ante fallos e idempotencia de rutas. Si está instalado Node.js, también comprueban la sintaxis de JavaScript. No se conecta a la impresora. Consultá [AGENTS.md](AGENTS.md) y [CHANGELOG.md](CHANGELOG.md).

Proyecto independiente de la comunidad, sin afiliación con Creality, OrcaSlicer, Moonraker ni Fluidd. La licencia [MIT](LICENSE) se aplica al código original y la documentación de STRIARK; el software de terceros y el firmware conservan sus propias licencias. No se distribuyen imágenes de firmware, interfaces copiadas del fabricante ni copias de impresoras.

[STRIARK](https://striark.com/)
