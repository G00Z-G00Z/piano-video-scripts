---
name: buscar-partitura
description: Busca una partitura libre en MusicXML para separar las manos por color. Úsalo al preparar una pieza que no tiene score.musicxml.
---

# Buscar partitura

Solo decide qué mano toca cada nota; es opcional.

1. Busca en la web una edición de **dominio público o licencia libre** (CC0, CC-BY, CC-BY-SA), por ejemplo en Mutopia o OpenScore. Que la obra sea antigua no basta: la edición digital tiene su propia licencia.
2. Muestra a Edu la fuente y la licencia antes de guardarla.
3. Guarda `pieces/<pieza>/score.musicxml` (una sola parte, la de piano) y anota en `SOURCE.md` obra, enlace, licencia y cualquier conversión. Ejemplo: [pieces/arabesque/SOURCE.md](../../../pieces/arabesque/SOURCE.md).
4. Agrega `score = "score.musicxml"` en `[piece]`.

Si no hay una libre en MusicXML, no fuerces una: usa `split = "smart"` en `[style.hands]` del `piece.toml`, que estima la mano de cada nota, o deja un solo color.
