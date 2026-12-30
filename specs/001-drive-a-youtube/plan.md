# Plan: de Drive a YouTube

**Spec**: [spec.md](spec.md) | **Fecha**: 2026-12-30

## Contexto técnico

- **Lenguaje**: Python 3.12 con `uv`, como el pipeline.
- **Dependencias**: cliente oficial de Google (Drive y YouTube). La imagen parte de `piano-video-pipeline` y llama a `piano-video`.
- **Estado**: un JSON por pieza en una carpeta montada. Sin base de datos.
- **Plataforma**: Docker, todo en local.

## Flujo

```mermaid
flowchart LR
    D[Drive: grabación] -->|fetch| L[carpeta de la pieza]
    C[repo: configuración y guion] --> L
    L -->|render: piano-video| V[MP4]
    V --> R{Edu revisa}
    R -->|cambios| C
    R -->|publish y confirmar| P[publish]
    P -->|A| Y[YouTube público]
    P -.->|B| Dv[Drive] -.-> N[n8n] -.-> Y
```

Extraer (`fetch`), transformar (`render`) y cargar (`publish`). `run` encadena las dos primeras; publicar va aparte porque pide confirmación.

## Estructura

```text
src/piano_video_scripts/
  domain/       # estados, datos de publicación
  application/  # fetch, render, publish, run
  adapters/     # drive, local, video_cli, youtube, state
  cli.py
config/          # etl.toml y el pipeline.toml del canal
pieces/<pieza>/  # piece.toml, narration.toml, publish.toml
Dockerfile       # FROM piano-video-pipeline
tests/
```

## Código que ya existe

Traído del [PR #1](https://github.com/G00Z-G00Z/piano-video-pipeline/pull/1) a `src/piano_video_scripts/`, con sus pruebas y [la guía de Google Cloud](../../docs/youtube.md):

- `piano-scripts auth` y `piano-scripts publish <pieza> --video ARCHIVO` (con `--dry-run`, `--privacy`, `--again` y `--yes`).
- Pregunta antes de subir y sube como `public` por defecto (FR-005 y FR-010).
- El registro de subidas está en `output/<pieza>/youtube.json`.

## Google

- Un proyecto de Google Cloud con un cliente OAuth de tipo escritorio, publicado *In production* (en *Testing* el permiso caduca a los 7 días).
- Alcances `drive.readonly` y `youtube.upload` (el camino B además escribe en Drive). Falta comprobar qué advertencia o verificación pide Google para `drive.readonly` en una app personal.
- Falta confirmar con la primera subida real que los videos por API ya no quedan bloqueados como privados. Si siguieran bloqueados, no se podría publicar por API sin pasar la auditoría de Google.

## n8n

Queda para después. Según la [decisión pendiente](spec.md#decisión-pendiente-quién-sube), n8n sube el video desde Drive o no interviene.
