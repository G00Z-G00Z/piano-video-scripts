---
name: publicar-video
description: Sube un video aprobado a Drive o YouTube. Úsalo cuando Edu pida subir o publicar.
---

# Publicar

Requisito: Edu ya vio **ese archivo** (`generar-video`) y aprobó sus textos (`escribir-descripcion`).

1. Pregunta destino (Drive o YouTube) y, en YouTube, privacidad. Recomienda `private` primero; después se hace público con `actualizar-video`.
2. Muestra lo que se enviará:

   ```bash
   uv run piano-scripts upload <pieza> --to youtube --privacy private --dry-run
   ```

3. Espera un **sí claro** de Edu para ese archivo. Solo entonces corre lo mismo con `--yes` en lugar de `--dry-run` (tu terminal no puede contestar la pregunta).

Sin `--privacy` manda `config/publish.toml`, que dice `public`. A Drive: `upload <pieza>`, sin `--to`.

Después revisa los `AVISO` (miniatura, lista), da el enlace a Edu y haz commit de `publish.toml`, que guarda `youtube_url`. Si la subida se cortó, mira Studio o Drive antes de repetir.
