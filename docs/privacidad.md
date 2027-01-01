# Política de privacidad

[← README](../README.md)

`piano-scripts` es una herramienta personal de línea de comandos. Su autor la usa, en su propio equipo y con su propia cuenta de Google, para bajar sus grabaciones de piano de Google Drive, subir sus videos a Drive o YouTube, y cambiar o borrar los de YouTube. No es un servicio: no tiene servidores ni ofrece cuentas a otras personas.

*English summary: a personal command-line tool that runs on the user's own computer. It uses Google Drive to download the user's piano recordings and upload videos, and YouTube to upload videos, add them to the user's playlists, and edit or delete videos when the user asks and confirms. Data goes only between that computer and Google. No servers, analytics, sharing or selling of data.*

## Qué permisos pide a Google

| Alcance | Uso real |
| --- | --- |
| `drive.readonly` | Lista la carpeta de grabaciones configurada y sus subcarpetas, y descarga sus archivos. El permiso en sí permite leer todo el Drive; el programa solo lee esa carpeta y busca su propia carpeta de videos |
| `drive.file` | Crea la carpeta de videos y sube ahí los videos |
| `youtube` | Sube un video, con su título, descripción, etiquetas, privacidad y, si hay, miniatura; lee los nombres de tus listas de reproducción y agrega el video a una. Con `update` y `delete` lee un video y cambia sus datos o miniatura, o lo borra, siempre tras confirmar. El permiso en sí permite administrar toda la cuenta de YouTube |

## Qué guarda y dónde

Todo queda en el equipo donde se ejecuta:

- el permiso de Google, en `secrets/google-token.json`, legible solo por tu usuario;
- las grabaciones descargadas, en `pieces/`;
- el registro de lo subido (identificador y dirección de cada video), en `output/`.

Nada de eso va en git. El enlace de cada video de YouTube se anota además en el `publish.toml` de la pieza, que sí va en git.

## Con quién se comparte

Con nadie. Los datos van solo entre tu equipo y las APIs de Google. No hay analítica ni telemetría, y no se venden ni se ceden datos. Lo que subes a YouTube queda además sujeto a las políticas de Google y YouTube.

## Cómo retirar el permiso o borrar los datos

Revoca el acceso en <https://myaccount.google.com/permissions> y borra `secrets/google-token.json` y los archivos descargados. Los videos subidos se borran desde Drive o YouTube Studio.

## Contacto

Abre un *issue* en <https://github.com/G00Z-G00Z/piano-video-scripts/issues>.
