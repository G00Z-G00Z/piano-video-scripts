---
name: actualizar-video
description: Cambia un video ya subido (título, descripción, etiquetas, privacidad, miniatura) o lo reemplaza por uno nuevo. Úsalo cuando Edu quiera corregir un video publicado.
---

# Actualizar un video

## Datos

Edita `publish.toml` o `piece.toml` (`escribir-descripcion`) y luego:

```bash
uv run piano-scripts update <pieza> --dry-run                 # antes y después
uv run piano-scripts update <pieza> --yes                     # solo tras el sí de Edu
uv run piano-scripts update <pieza> --privacy public --yes    # la privacidad solo cambia así
uv run piano-scripts update <pieza> --thumbnail --yes         # vuelve a subir la miniatura
```

- Enseña a Edu la lista de cambios del `--dry-run` con las mismas opciones. Lo que haya editado a mano en Studio se pisa: aparece en el "antes".
- La miniatura no se puede comparar: solo se cambia con `--thumbnail`.
- La lista de reproducción se cambia en Studio.
- Otro video que no es el de `youtube_url`: agrega `--url <enlace>`.

## El video mismo

YouTube no deja cambiar el archivo. Explícaselo a Edu (enlace nuevo, se pierden vistas y comentarios) y si acepta:

1. `generar-video` y que lo apruebe.
2. Anota el enlace viejo y sube el nuevo con `publicar-video`. Sin terminal, `publish.toml` conserva el enlace viejo y avisa.
3. Con el nuevo revisado, borra el viejo con `borrar-video` y `--url <viejo>`.
4. Escribe el enlace nuevo en `youtube_url`.
