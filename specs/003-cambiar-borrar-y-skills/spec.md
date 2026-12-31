# Especificación: cambiar y borrar videos, y skills

**Creada**: 2026-12-31 | **Estado**: implementada; `update` y `delete` solo probados con dobles, no contra YouTube

**Origen**: Edu (2026-12-31): skills atómicas para crear, actualizar y borrar un video, descargar, usar la CLI, investigar, escribir el guion, buscar o generar fondos, elegir el ambiente y conocer el repo; instaladas con `npx skills`. Amplía las specs [001](../001-drive-a-youtube/spec.md) y [002](../002-datos-de-youtube/spec.md).

## Historias

1. **Dado** una pieza con `youtube_url`, **cuando** corro `update <pieza>`, **entonces** veo antes y después de cada dato distinto y solo cambia si digo que sí.
2. **Dado** que no pido `--privacy`, **entonces** la visibilidad no cambia, diga lo que diga el TOML.
3. **Dado** `delete <pieza>`, **entonces** veo título, canal, fecha, privacidad, vistas y enlace antes de confirmar. Sin terminal solo borra con `--confirm` y el id de ese video.
4. **Dado** que pido a Claude un video nuevo, **entonces** pregunta dónde está la grabación (Drive, local o sin grabar) y qué ambiente quiero, y sigue las skills.

## Requisitos

- **FR-001**: `update` DEBE cambiar título, descripción, etiquetas, categoría e idioma según los TOML, sin borrar los demás campos editables; la miniatura solo con `--thumbnail`.
- **FR-002**: `update` y `delete` DEBEN tener `--dry-run`, que lee el video y no cambia nada.
- **FR-003**: `delete` NO DEBE tener una forma de saltarse la confirmación que no nombre el video. Al borrar, quita el registro de la subida y `youtube_url` si coincide.
- **FR-004**: Cada skill DEBE hacer una tarea y enlazar a las otras en vez de repetirlas. La fuente vive en `skills/` y la copia instalada en `.claude/skills/`, iguales.

## Fuera de alcance

Reemplazar el archivo de un video (YouTube no lo permite), cambiar la lista de reproducción, borrar en Drive.
