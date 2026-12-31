# Subir videos

[← README](../README.md) · Antes: [configurar Google](google.md)

```bash
uv run piano-scripts upload <pieza>                  # a tu Drive (por defecto)
uv run piano-scripts upload <pieza> --to youtube     # a YouTube (público, según config/publish.toml)
```

Sube `output/<pieza>/<pieza>.mp4`. Antes muestra qué va a enviar y pregunta `¿Subir este video? [s/N]`; solo sube con `s` o `si`. Sin terminal (cron, CI) no sube nada salvo con `--yes`, y `--yes` solo se usa si ya aprobaste ese archivo.

| Opción | Para qué |
| --- | --- |
| `--to drive\|youtube` | Destino |
| `--privacy private\|unlisted\|public` | Solo YouTube; en lugar de `privacy` |
| `--video ARCHIVO` | Otro archivo |
| `--dry-run` | Ver qué se subiría, sin conectarse ni pedir credenciales |
| `--again` | Subir aunque ese archivo ya se haya subido a ese destino |
| `--yes` | No preguntar |
| `--output CARPETA` | Carpeta del registro, en lugar de `output/<pieza>` |
| `--config ARCHIVO` | En lugar de `config/publish.toml` |

Al subir a YouTube, el enlace queda en `youtube_url` de `pieces/<pieza>/publish.toml` (haz commit para conservarlo). Si ya había uno, pregunta antes de reemplazarlo.

Cada subida queda en `output/<pieza>/uploads.json`, por archivo y destino. Si generas de nuevo el video, se sube como uno nuevo y avisa del anterior.

## Título, descripción, miniatura, lista y privacidad

Título y compositor salen de `piece.toml`; el pianista, de `config/channel.toml`. Lo demás, de [`config/publish.toml`](../config/publish.toml) y del `publish.toml` de la pieza. Las claves están en el [contrato](../specs/001-drive-a-youtube/contracts/publish-toml.md). Por ejemplo, en el `publish.toml` de una pieza:

```toml
title = "{title} — {composer} | Piano"
playlist = "Nombre de tu lista"   # ya debe existir en el canal
privacy = "public"
```

Con `--dry-run` ves el resultado sin subir nada. La miniatura es `output/<pieza>/<pieza>.jpg` si existe, o la que diga `thumbnail`. Las miniaturas propias piden [verificar el canal con un teléfono](https://www.youtube.com/verify).

## Límites de Google

- Los videos subidos por API desde proyectos sin auditar [ya no deberían quedar bloqueados como privados](https://developers.google.com/youtube/v3/revision_history); la primera subida real lo confirma. Si YouTube aplica otra privacidad que la pedida, el programa avisa.
- Hay una cuota diaria de subidas por proyecto. Si se corta una subida, revisa YouTube Studio o Drive antes de repetir.
