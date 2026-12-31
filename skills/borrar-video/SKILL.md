---
name: borrar-video
description: Borra un video de YouTube para siempre, mostrando antes cuál es. Úsalo solo cuando Edu pida borrar o eliminar un video.
---

# Borrar un video

**No se puede deshacer.** Si solo quiere que no se vea, ofrece ponerlo privado (`actualizar-video`, `--privacy private`).

1. Mira cuál es:

   ```bash
   uv run piano-scripts delete <pieza> --dry-run            # el de youtube_url
   uv run piano-scripts delete <pieza> --url <enlace> --dry-run
   ```

2. Enseña a Edu título, canal, fecha, privacidad, vistas y enlace, y pregunta si borrar **ese**.
3. Solo con un sí claro para ese video, repite sin `--dry-run` y con `--confirm <id>` (el id es lo que va después de `youtu.be/`).

Un sí anterior no sirve para otro video. Después se quita `youtube_url` si era el de la pieza: haz commit.

Las copias en Drive (`piano-videos`) y en `output/` no se tocan; si Edu quiere borrarlas, que confirme cada una.
