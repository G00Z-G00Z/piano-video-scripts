# Especificación: scripts del canal

**Creada**: 2026-12-30 | **Estado**: implementada y probada con Drive y YouTube

**Origen**: Edu: este repo es personal (no se instala). Guarda guiones y configuración de cada partitura, usa la CLI de video, y tiene utilidades para bajar de Drive (opcional), generar cosas comunes como fondos, y subir a Drive o YouTube. Aquí hay más libertad de procesamiento. Más adelante el flujo pasará a n8n o a una rutina de Claude.

## Qué vive dónde

| Dónde | Qué |
| --- | --- |
| Este repo (público) | `config/channel.toml` (canal), `config/publish.toml`, y por pieza `piece.toml`, `narration.toml`, `publish.toml`, partitura y fondo |
| Drive | Grabaciones, una subcarpeta por pieza; videos subidos |
| Tu compu, fuera de git | Grabaciones bajadas, videos, registros, credenciales y `config/local.toml` |

## Escenarios de usuario

### Historia 1: generar el video de una pieza (P1)

1. **Dado** una pieza con su grabación en su carpeta, **cuando** corro `render <pieza>`, **entonces** usa la [CLI de video](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/specs/002-cli-instalable/contracts/cli.md) con la configuración del canal y deja el video en `output/<pieza>/`.
2. **Dado** argumentos extra (`--speed 0.4`), **entonces** llegan tal cual a la CLI de video.
3. **Dado** `render <pieza> --preview 20`, **entonces** obtengo el cuadro del segundo 20.

### Historia 2: subirlo (P1)

1. **Dado** un video generado, **cuando** corro `upload <pieza>`, **entonces** muestra qué va a subir, pregunta sí o no y lo deja en la carpeta de videos de Drive.
2. **Dado** `--to youtube`, **entonces** sube a YouTube con la privacidad de los TOML ([spec 002](../002-datos-de-youtube/spec.md)).
3. **Dado** `--privacy private`, **entonces** sube como privado, diga lo que diga el TOML, después de la misma pregunta.
4. **Dado** que respondo no, o no hay terminal y no puse `--yes`, **entonces** no sube nada.
5. **Dado** el mismo archivo ya subido a ese destino, **entonces** no lo repite salvo `--again`.

### Historia 3: traer la grabación de Drive (P2)

1. **Dado** la carpeta de grabaciones configurada, **cuando** corro `fetch <pieza>`, **entonces** baja el MIDI y el audio como `recording.mid` y `recording.<ext>` en la carpeta de la pieza.
2. **Dado** que ya están y no cambiaron, **entonces** no los baja de nuevo.

### Historia 4: fondos (P3)

1. **Dado** dos colores, **cuando** corro `background <pieza> --colors "#101a3c,#0f4c5c"`, **entonces** genera un fondo 1920×1080 en la pieza.

### Casos límite

- Falta `piano-video` en el equipo: el error dice cómo instalarlo.
- Permiso de Google caducado o sin alcance suficiente: el error dice cómo renovarlo.
- Se corta la subida: no se reintenta a ciegas.
- Varias grabaciones MIDI o ninguna en la carpeta de Drive: error que las nombra.

## Requisitos funcionales

- **FR-001**: DEBE ofrecer `auth`, `fetch`, `render`, `upload` y `background`, sobre una pieza por llamada.
- **FR-001a**: `fetch --name` DEBE recordar el nombre de la subcarpeta de Drive en `drive.toml` de la pieza.
- **FR-002**: DEBE generar el video solo a través de `piano-video`.
- **FR-003**: `upload` DEBE subir a `drive` (por defecto) o `youtube`. La carpeta de Drive se llama `piano-videos` salvo que `drive_folder` diga otra.
- **FR-004**: En YouTube la privacidad DEBE ser `private` salvo que se pida otra al llamar o en un `publish.toml` (el del canal pide `public`).
- **FR-005**: `upload` DEBE pedir confirmación antes de tocar las credenciales; `--yes` la salta.
- **FR-006**: DEBE anotar cada subida y no repetir archivo y destino salvo `--again`.
- **FR-007**: DEBE pedir los permisos mínimos: leer Drive, escribir solo sus propios archivos en Drive y manejar YouTube (ampliado en la [spec 002](../002-datos-de-youtube/spec.md)).
- **FR-008**: Ningún identificador de carpeta ni credencial DEBE quedar en git.
- **FR-009**: Cada comando DEBE terminar con 0 si salió bien y distinto de 0 si no.

## Criterios de éxito

- **SC-001**: De la grabación al video en Drive son tres comandos: `fetch`, `render`, `upload`.
- **SC-002**: Nada llega a Drive ni a YouTube sin confirmación.

## Supuestos

- Los videos subidos a Drive van a una carpeta que crea el propio programa (así no necesita permiso sobre todo tu Drive). n8n o tú los toman de ahí.
- Los guiones se redactan con la skill `escribir-guion` ([spec 003](../003-cambiar-borrar-y-skills/spec.md)) y Edu los aprueba.

## Fuera de alcance

Publicar desde n8n, correos de revisión, guion automático e Instagram.
