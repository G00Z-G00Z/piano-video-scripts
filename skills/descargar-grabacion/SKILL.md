---
name: descargar-grabacion
description: Baja de Drive el MIDI y el audio de una pieza. Úsalo cuando haya que descargar grabaciones, o Edu pregunte cómo bajar archivos de Drive o su video.
---

# Descargar la grabación

```bash
uv run piano-scripts fetch <pieza>                      # subcarpeta con el mismo nombre
uv run piano-scripts fetch <pieza> --name "L Arabesque"  # otro nombre en Drive; queda en drive.toml
```

Deja `recording.mid` y `recording.<ext>` en `pieces/<pieza>/` y no repite lo que no cambió. Si la extensión del audio no es la de `piece.toml`, corrígela. Atiende los `AVISO` (por ejemplo, un audio viejo que sobra).

- Falta permiso o carpeta: `preparar-entorno`.
- Varios MIDI o ninguno: pide a Edu que deje solo uno en la subcarpeta.

## Otras descargas

- Partitura: `buscar-partitura`. Fondo: `buscar-fondo`.
- Un video ya subido: la CLI no lo baja. Está en `output/<pieza>/`, en la carpeta `piano-videos` de Drive si se subió ahí, o en YouTube Studio (menú del video, Descargar).
