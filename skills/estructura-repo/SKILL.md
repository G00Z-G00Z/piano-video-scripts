---
name: estructura-repo
description: Dónde vive cada cosa en los repos del canal de piano. Úsalo antes de buscar, crear o mover archivos, o si preguntan cómo está organizado el proyecto.
---

# Estructura

Dos repos públicos:

| Repo | Qué hace |
| --- | --- |
| `piano-video-scripts` (este) | El canal: piezas, guiones, configuración, Drive y YouTube |
| [`piano-video-pipeline`](https://github.com/G00Z-G00Z/piano-video-pipeline) | La CLI `piano-video` que genera el video. No sube nada |

## Este repo

| Ruta | Contenido |
| --- | --- |
| `pieces/<pieza>/piece.toml` | Título, compositor, MIDI, audio y estilo de la pieza |
| `pieces/<pieza>/notas.md` | Investigación con fuentes, comentarios de Edu y notas de estudio |
| `pieces/<pieza>/narration.toml` | Tarjetas de texto del video (español e inglés) |
| `pieces/<pieza>/drive.toml` | Nombre de la subcarpeta de Drive, si no es el de la pieza |
| `pieces/<pieza>/publish.toml` | Solo lo que cambia al subir; `youtube_url` del video |
| `pieces/<pieza>/SOURCE.md` | Fuente y licencia de partitura y fondo |
| `pieces/<pieza>/recording.*` | Grabación. **Nunca en git** |
| `config/channel.toml` | Estilo y nombre del pianista para todo el canal |
| `config/publish.toml` | Valores por defecto al subir |
| `config/local.toml` | Carpeta de grabaciones de Drive. Fuera de git |
| `secrets/` | Credenciales de Google. Fuera de git; no las muestres |
| `output/<pieza>/` | Video, miniatura, vista previa y registro de subidas. Fuera de git |
| `src/`, `tests/`, `specs/` | CLI `piano-scripts` (specs primero: ver `.specify/memory/constitution.md`) |
| `skills/` | Fuente de estas skills; `.claude/skills/` es la copia instalada |

## Para cambiar una skill

Edita `skills/<nombre>/SKILL.md` y reinstala: `npx skills add ./skills -a claude-code -y`. Haz commit de las dos carpetas y de `skills-lock.json`.

## Reglas

Repo público: nada de videos, grabaciones, credenciales, ids de carpetas ni correos. Nada se sube, cambia o borra sin que Edu lo apruebe.
