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
- El render tarda varios minutos (unos 6 por minuto de video sin GPU): córrelo en segundo plano. Con GPU NVIDIA o Intel, `piano-video setup --gpu nvidia` una vez y luego `--gpu nvidia`.
- `--preview` son segundos del video; `narration.toml` usa segundos de la pieza. El render imprime dónde cae la primera nota.
- Revisa los `AVISO` y la línea de alineación del audio. Si el audio no es de la misma toma, se detiene.

Sale `output/<pieza>/<pieza>.mp4` y `<pieza>.jpg`. **Dáselos a Edu para que los revise** y no sigas sin su visto bueno.
