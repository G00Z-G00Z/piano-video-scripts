# Especificación: de Drive a YouTube

**Creada**: 2026-12-30 | **Estado**: `auth` y `publish` con confirmación están implementados, sin probar contra una cuenta real. Lo demás está pendiente.

**Origen**: pedido de Edu, [plan](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/claude/project-thread-v0tq13/docs/plan.md), diseño de n8n y Drive, y el PR #1.

## Qué vive dónde

| Dónde | Qué |
| --- | --- |
| Este repo (público) | Configuración del canal y, por pieza, `piece.toml`, `narration.toml` (el guion), `publish.toml`, partitura y fondo |
| Drive | Grabaciones (MIDI y audio) |
| Carpeta local fuera de git | Descargas, videos, estado y credenciales |

El ETL junta lo del repo con la grabación de Drive para formar la [carpeta de la pieza](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/claude/project-thread-v0tq13/specs/001-cli-de-video/contracts/carpeta-de-pieza.md).

## Escenarios de usuario

### Historia 1: de una grabación en Drive a un video público (P1)

Dejo la grabación en Drive, corro un comando, reviso el video en mi computadora, lo apruebo y queda público en mi canal.

**Prueba independiente**: con una pieza configurada y su grabación en Drive, `run` genera el video; `publish` pregunta y, si respondo que sí, lo sube e imprime el enlace.

1. **Dado** una pieza nueva y completa, **cuando** corro `run`, **entonces** descarga la grabación, genera el video y lo deja esperando mi revisión.
2. **Dado** un video revisado, **cuando** corro `publish` y confirmo, **entonces** queda subido como público y anotado.
3. **Dado** que respondo que no, o no hay terminal y no puse `--yes`, **entonces** no sube nada y lo dice.
4. **Dado** que nada cambió, **cuando** vuelvo a correr, **entonces** no descarga, genera ni sube nada.
5. **Dado** una pieza sin configuración o sin grabación, **entonces** la marca como incompleta, dice qué falta y sigue con las demás.

### Historia 2: correr una etapa sola (P2)

1. **Dado** una pieza ya descargada, **cuando** corro `render`, **entonces** solo genera el video.
2. **Dado** un video ya generado, **cuando** corro `publish --dry-run`, **entonces** muestra título, descripción y privacidad sin conectarse.
3. **Dado** `status`, **entonces** veo en qué etapa va cada pieza.

### Historia 3: automatizarlo (P3)

Más adelante, un cron o n8n lo llama.

1. **Dado** `run --json`, **entonces** la salida lista cada pieza con su estado, enlace y error.

### Casos límite

- El render falla: la pieza queda en `render_failed` y se reintenta en la siguiente corrida.
- Se corta la conexión al subir: no se reintenta a ciegas; se pide revisar YouTube Studio.
- Permiso de Google caducado: error con el comando para renovarlo.
- Cambió la grabación de una pieza ya subida: se genera y sube como video nuevo, con aviso.
- Dos corridas a la vez: la segunda termina sin hacer nada.

## Requisitos funcionales

- **FR-001**: DEBE leer grabaciones de una carpeta de Drive (una subcarpeta por pieza) o de una carpeta local.
- **FR-002**: DEBE detectar cambios por el contenido de los archivos, no por el nombre.
- **FR-003**: DEBE generar el video con la [CLI de video](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/claude/project-thread-v0tq13/specs/002-cli-instalable/spec.md).
- **FR-004**: DEBE armar título, descripción, etiquetas y miniatura desde su configuración y el [`publish.toml`](contracts/publish-toml.md) de la pieza.
- **FR-005**: DEBE subir como `public` por defecto y avisar si YouTube aplica otra privacidad.
- **FR-006**: DEBE anotar cada subida (identificador, enlace, hash, fecha) y no repetir el mismo archivo salvo `--again`.
- **FR-007**: DEBE ofrecer `auth`, `fetch`, `render`, `publish`, `run` y `status`. `run` llega hasta el render; nunca publica.
- **FR-008**: DEBE pedir los permisos mínimos de Google para el camino de publicación elegido.
- **FR-009**: DEBE validar los datos de YouTube antes de generar el video.
- **FR-010**: `publish` DEBE mostrar archivo, título, descripción, etiquetas y privacidad y pedir confirmación (sí o no) antes de tocar las credenciales. `--yes` confirma sin preguntar; sin terminal y sin `--yes` no sube nada.

## Entidades

- **Pieza remota**: subcarpeta de Drive y sus archivos con su huella.
- **Estado de pieza**: `incomplete`, `fetched`, `rendered`, `render_failed`, `uploaded`, `publish_failed`.
- **Subida**: identificador, enlace, hash, privacidad, fecha.

## Criterios de éxito

- **SC-001**: De la grabación en Drive al video público, mis pasos son: correr `run`, ver el video, correr `publish` y confirmar.
- **SC-002**: Correr `run` diez veces seguidas genera cada video una sola vez y no sube nada.
- **SC-003**: Ningún video llega a YouTube sin mi confirmación.

## Decisión pendiente: quién sube

- **A**: el ETL sube directo a YouTube (el código del PR #1 ya lo hace).
- **B**: el ETL deja el video aprobado en Drive y n8n lo sube. Necesita permiso de escritura en Drive.

Si algo automático publica, la aprobación tiene que pasar antes (por ejemplo por correo) y solo entonces usar `--yes`.

`publish` se diseña con un destino intercambiable para no atarse todavía. Se empieza por A porque ya hay código.

## Decidido (2026-12-30)

- La CLI de video corre con Docker.
- Edu aprueba cada publicación: confirmación de sí o no, o `--yes`.
- Este repo es donde se corre todo.

## Supuestos (por confirmar)

- **S-1**: El guion se escribe en `narration.toml` dentro del repo. Redactarlo con Claude a partir de comentarios de Edu queda fuera de esta versión.

## Fuera de alcance

Revisiones por correo, Instagram Reels y los workflows de n8n.
