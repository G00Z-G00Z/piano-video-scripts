---
name: generar-fondo
description: Genera un fondo para una pieza, con un degradado o con una imagen de IA. Úsalo cuando Edu quiera un fondo creado, no buscado.
---

# Generar un fondo

## Degradado (ya incluido)

```bash
uv run piano-scripts background <pieza> --colors "#101a3c,#0f4c5c"   # arriba, abajo
```

Crea `pieces/<pieza>/background.png`.

## Imagen de IA

Si tienes una herramienta que genere imágenes, úsala; si no, escribe el prompt para que Edu lo pegue en la que prefiera y te dé el archivo. El prompt pide: 16:9 de al menos 1920x1080, ambiente de la pieza, oscuro y calmado, sin texto, personas ni marcas, sin imitar a un artista vivo.

Antes de guardarla, confirma que los términos de esa herramienta permiten publicarla en un repo público.

## Siempre

Anota en `pieces/<pieza>/SOURCE.md` cómo se hizo (colores, o herramienta, prompt y fecha) y su licencia. Ponla en `piece.toml` y revisa con `elegir-estilo`.
