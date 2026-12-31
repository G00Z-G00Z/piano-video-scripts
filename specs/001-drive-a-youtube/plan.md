# Plan: scripts del canal

**Spec**: [spec.md](spec.md) | **Fecha**: 2026-12-30

## Contexto técnico

- Python 3.12 con `uv`; se corre con `uv run piano-scripts ...` desde el repo. Sin Docker propio: el video lo hace `piano-video`, que ya usa Docker.
- Cliente oficial de Google para Drive y YouTube; Pillow para fondos.
- Registro de subidas en `output/<pieza>/uploads.json`. Sin base de datos.

## Flujo

```mermaid
flowchart LR
    D[Drive: grabaciones] -->|fetch| P[pieces/pieza]
    P -->|render: piano-video| V[output/pieza.mp4]
    V --> R{Edu revisa}
    R -->|upload, confirma| Dv[Drive: videos]
    R -->|upload --to youtube| Y[YouTube privado]
    Dv -.-> N[n8n, después] -.-> Y
```

## Estructura

```text
src/piano_video_scripts/
  domain/  application/  adapters/  cli.py
config/   channel.toml, publish.toml, local.example.toml
pieces/<pieza>/   piece.toml, narration.toml, publish.toml, score, fondo
```

## Google

- Un cliente OAuth de escritorio, publicado *In production*.
- Alcances: `drive.readonly`, `drive.file` y `youtube.upload`. Falta comprobar qué advertencia muestra Google para `drive.readonly`.
- Falta confirmar con una subida real que YouTube no bloquea como privados los videos subidos por API.
