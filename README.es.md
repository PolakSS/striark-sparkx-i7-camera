# STRIARK Camera para SPARKX i7

[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md)

Extensión local de cámara y timelapses para **Creality SPARKX i7**, pensada para Fluidd, incluso en la pestaña Device de OrcaSlicer. Usa la cámara WebRTC, los controles de luz, la grabación y los archivos MP4 nativos de la impresora.

**Estado: v1.2.0-beta.1 — primera versión preliminar pública.** La interfaz anterior v1.1.1, los controles nativos de timelapse y las rutas de video fueron probados en una SPARKX i7 real con firmware **1.1.5.10**, incluida una impresión desde OrcaSlicer 2.5.4 que produjo un MP4. La actualización desde v1.1.1 a esta beta pública y la reversión a la versión anterior se probaron correctamente en esa impresora física, sin reiniciar Moonraker ni recargar nginx. Todavía no se probó una instalación limpia con la configuración original del firmware. No se probaron otros firmwares, plataformas ni modelos. Hacé una copia de seguridad y ejecutá primero la comprobación.

## Funciones

- Video WebRTC con proporciones conservadas, reproducción manual, recarga y apertura en otra ventana.
- Control nativo de la luz y activación de timelapse entre impresiones.
- Contador de capturas durante la impresión cuando el Moonraker de la impresora lo admite.
- Galería local con portadas, nombres, duración, tamaño, reproducción y descarga de MP4.
- Interfaz en español, inglés y ruso; selección automática o explícita de idioma.
- Instalación con comprobaciones de compatibilidad, copias de seguridad y reversión.
- Sin procesos adicionales de grabación ni paquetes nuevos en la impresora. No hace falta una cuenta de Creality Cloud para los controles locales añadidos.

## Antes de instalar

- Una SPARKX i7 en tu red local con **acceso root por SSH autorizado**. Obtenelo por el procedimiento admitido por la impresora; el proyecto no desbloquea la impresora ni evita la autenticación.
- Fluidd local (puerto 4408), Moonraker (7125), la página de cámara nativa (8000) y WebSocket de Creality (9999) funcionando. Comprobá la versión del firmware desde la impresora.
- Python 3.8+ y cliente SSH en macOS/Linux. No hacen falta paquetes pip. Windows y otros modelos no fueron probados.
- Dejá la impresora inactiva y no inicies una impresión durante la instalación o reversión. Conservá tu propia copia de la configuración. Las actualizaciones de firmware pueden modificar los archivos del sistema.
- **No expongas esos puertos a Internet.** Las API locales existentes y las rutas de multimedia añadidas no tienen una autenticación nueva.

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

- **Pantalla negra en Orca:** probá los botones Reproducir, recargar o abrir aparte. Verificá la misma página en un navegador normal. El WebView integrado puede impedir WebRTC o el inicio automático; la compatibilidad no está garantizada. Los MP4 son independientes del video en vivo.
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
