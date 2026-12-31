---
name: buscar-fondo
description: Busca en internet una imagen de fondo con licencia libre para una pieza. Úsalo cuando Edu quiera un fondo de foto o pintura.
---

# Buscar un fondo

1. Busca imágenes **CC0, dominio público, CC-BY o CC-BY-SA**: [Openverse](https://openverse.org) (su API: `https://api.openverse.org/v1/images/?q=<tema>&license=cc0,pdm,by,by-sa`) o [Wikimedia Commons](https://commons.wikimedia.org). Otras licencias, aunque digan gratis, no.
2. Horizontal, de al menos 1920x1080, oscura o suave y sin texto ni personas reconocibles.
3. Muestra 3 opciones con su página, autor y licencia. **Abre la página** de la elegida y confirma la licencia.
4. Guárdala como `pieces/<pieza>/background.jpg` (el video la recorta a 16:9).
5. Anota en `pieces/<pieza>/SOURCE.md`: título, autor, enlace, licencia y cambios.
6. Si es CC-BY o CC-BY-SA, agrega el crédito en la descripción (`escribir-descripcion`).
7. Ponla en `piece.toml` y revisa con `elegir-estilo`.
