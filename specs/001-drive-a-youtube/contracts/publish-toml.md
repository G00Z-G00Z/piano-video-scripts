# Contrato: publicación

Valores del canal en `config/publish.toml`; cada pieza puede sobrescribirlos con un `publish.toml` en su carpeta. La CLI de video ignora ese archivo.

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

`{title}`, `{composer}` y `{pianist}` salen del resultado del render; para validar antes de generarlo (FR-009), de `piece.toml`. Límites de YouTube: título de 100 caracteres, descripción de 5000 bytes, 500 caracteres de etiquetas, sin `<` ni `>`.
