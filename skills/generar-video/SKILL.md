---
name: generar-video
description: Valida, previsualiza y genera el video y la miniatura de una pieza. Úsalo para hacer o rehacer el MP4.
---

# Generar el video

```bash
piano-video validate pieces/<pieza> --config config/channel.toml --files
uv run piano-scripts render <pieza> --preview 20   # un cuadro
uv run piano-scripts render <pieza>                # video y miniatura
```

- Si no hay estilo acordado, antes usa `elegir-estilo`.
- El render tarda varios minutos: córrelo en segundo plano. Con GPU NVIDIA o Intel, `piano-video setup --gpu nvidia` (o `intel`) una vez y luego el mismo `--gpu` en `render`.
- Si las manos van por color, revísalas en las vistas previas, sobre todo con `split = "smart"`, que es una estimación. Un pasaje mal se corrige en `piece.toml`:

  ```toml
  [[style.hands.section]]
  start = 12.0   # segundos de la pieza: 0 es la primera nota
  end = 15.5
  split = 55     # nota MIDI (60 = do central): debajo, izquierda
  ```

- `--preview` son segundos del video; `narration.toml` usa segundos de la pieza. El render imprime dónde cae la primera nota.
- Revisa los `AVISO` y la línea de alineación del audio. Si el audio no es de la misma toma, se detiene.

Sale `output/<pieza>/<pieza>.mp4` y `<pieza>.jpg`. **Dáselos a Edu para que los revise** y no sigas sin su visto bueno.
