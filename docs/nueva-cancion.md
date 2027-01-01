# Subir una canción nueva

[← README](../README.md) · Antes, una sola vez: [instalar la CLI de video](../README.md#preparar-una-vez) y [configurar Google](google.md)

En los ejemplos la pieza se llama `ballade`.

## 1. Grabación en Drive

En tu carpeta de grabaciones, crea una subcarpeta `Ballade` con un MIDI y, si quieres, un audio (`wav`, `flac`, `mp3` o `m4a`).

## 2. Carpeta de la pieza

Crea `pieces/ballade/piece.toml`:

```toml
[piece]
title = "Ballade"
composer = "Friedrich Burgmüller"
midi = "recording.mid"

[audio]
source = "file"
file = "recording.mp3"   # render usa el audio que haya bajado fetch
```

Sin audio grabado, quita `[audio]` y el MIDI se sintetiza. Opcionales en la misma carpeta:

| Archivo | Para qué |
| --- | --- |
| `publish.toml` | Solo lo que cambia respecto a [`config/publish.toml`](../config/publish.toml), por ejemplo `tags` |
| `score.musicxml` + `SOURCE.md` | Separar las manos por color (`score = "score.musicxml"` en `[piece]`). Solo partituras con licencia libre, anotada en `SOURCE.md` |
| `narration.toml` | Tarjetas de texto en el video ([formato](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/docs/configuracion.md)) |

## 3. Generar y revisar

```bash
uv run piano-scripts fetch ballade
uv run piano-scripts render ballade
```

Revisa `output/ballade/ballade.mp4` y la miniatura `ballade.jpg`.

## 4. Subir

```bash
uv run piano-scripts upload ballade --to youtube --dry-run   # ver qué se enviará
uv run piano-scripts upload ballade --to youtube             # pregunta y sube
```

Sale **público** y en la lista de `config/publish.toml`. Para revisarlo antes en YouTube, agrega `--privacy private` y luego hazlo público con `uv run piano-scripts update ballade --privacy public` ([detalle](youtube.md#cambiar-o-borrar)).

## 5. Guardar

Haz commit de la carpeta de la pieza: `publish.toml` queda con el enlace (`youtube_url`). Grabaciones y videos no van en git.
