---
name: escribir-descripcion
description: Redacta el título, la descripción y las etiquetas de YouTube de una pieza en publish.toml. Úsalo antes de publicar o para corregir esos textos.
---

# Título, descripción y etiquetas

Parte de `notas.md` (o usa `investigar-pieza`). Escribe en `pieces/<pieza>/publish.toml` **solo lo que cambia** respecto a [config/publish.toml](../../../config/publish.toml); las claves están en el [contrato](../../../specs/001-drive-a-youtube/contracts/publish-toml.md). No toques `youtube_url`. Las etiquetas son las del canal (`piano`, `classicalpiano`): no agregues `tags` en la pieza salvo que Edu lo pida.

- Descripción en español: qué es la pieza, 2 o 3 datos con fuente, cómo la estudió Edu y los créditos de fondo si su licencia los pide. Puedes usar `{title}`, `{composer}` y `{pianist}`; una llave literal se escribe doble.
- Sin `<` ni `>`; título de hasta 100 caracteres.

```bash
uv run piano-scripts upload <pieza> --to youtube --dry-run
```

Enseña a Edu el resultado completo y espera su aprobación. Si el video ya está en YouTube, aplica el cambio con `actualizar-video`.
