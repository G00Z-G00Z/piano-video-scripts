---
name: usar-cli
description: Referencia de los comandos piano-scripts y piano-video. Úsalo si preguntan cómo usar la CLI, qué opciones hay o qué significa un error.
---

# Usar la CLI

Desde la raíz del repo. `<pieza>` es el nombre en `pieces/` y va antes de las opciones.

| Comando | Qué hace | Skill |
| --- | --- | --- |
| `uv run piano-scripts auth` | Autoriza Drive y YouTube | `preparar-entorno` |
| `uv run piano-scripts fetch <pieza>` | Baja la grabación de Drive | `descargar-grabacion` |
| `uv run piano-scripts background <pieza> --colors "#a,#b"` | Fondo degradado | `generar-fondo` |
| `uv run piano-scripts render <pieza> [--preview SEG]` | Video o un cuadro | `generar-video` |
| `uv run piano-scripts upload <pieza> [--to youtube]` | Sube a Drive o YouTube | `publicar-video` |
| `uv run piano-scripts update <pieza>` | Cambia datos en YouTube | `actualizar-video` |
| `uv run piano-scripts delete <pieza>` | Borra en YouTube | `borrar-video` |

`piano-video validate|show|preview|render|thumbnail pieces/<pieza> --config config/channel.toml` es la CLI de video directa; `render` de `piano-scripts` le pasa tal cual las opciones extra (`--speed 0.4`).

Para opciones exactas usa `--help` en el comando; no las inventes. Detalle: [README](../../../README.md), [docs/youtube.md](../../../docs/youtube.md) y la [guía de la CLI de video](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/docs/uso.md) ([configuración](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/docs/configuracion.md)).

Códigos de salida: 0 bien, 1 falló, 2 argumentos o configuración mal, 130 interrumpido.
