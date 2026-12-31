# Contrato: publicación

Valores del canal en `config/publish.toml`; cada pieza puede sobrescribirlos con un `publish.toml` en su carpeta. La CLI de video ignora ese archivo. Solo `config/publish.toml` admite además `drive_folder = "piano-videos"`, la carpeta de Drive para los videos.

```toml
privacy = "private"        # "private", "unlisted" o "public"
language = "es"
title = "{title} — {composer}"
description = """
{title}, de {composer}.
Interpretación al piano de {pianist}."""
tags = ["piano", "música clásica", "{composer}", "{title}"]
category = "10"            # Música
made_for_kids = false
notify_subscribers = true
# thumbnail = "miniatura.jpg"   # jpg o png de hasta 2 MB
```

`{title}` y `{composer}` salen de `piece.toml`; `{pianist}`, de `channel.pianist` en `config/channel.toml`. Los argumentos que solo se den a `render` (`--title`, `--pianist`) no cambian lo que se publica. Límites de YouTube: título de 100 caracteres, descripción de 5000 bytes, 500 caracteres de etiquetas, sin `<` ni `>`.
