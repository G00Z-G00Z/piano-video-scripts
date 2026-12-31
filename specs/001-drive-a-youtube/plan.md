# Plan: scripts del canal

**Spec**: [spec.md](spec.md) | **Fecha**: 2026-12-30

## Contexto técnico

- Python 3.12 con `uv`; se corre con `uv run piano-scripts ...` desde el repo. Sin Docker propio: el video lo hace `piano-video`, que ya usa Docker.
- CLI de video fijada en la etiqueta `v0.4.0` de piano-video-pipeline (instrucciones y mensaje de error). El código no comprueba la versión instalada.
- Cliente oficial de Google para Drive y YouTube; Pillow para fondos.
- Los TOML se leen con `pydantic-settings` (capas: `--privacy`, pieza, canal) y los valores se validan en un modelo de `pydantic`. No se leen variables de entorno.
- Registro de subidas en `output/<pieza>/uploads.json`, por hash del archivo y destino. Sin base de datos.
- La carpeta de videos se reconoce por una marca (`appProperties`) de la app, no solo por el nombre.
- El permiso se guarda en `secrets/google-token.json`.

## Flujo

```mermaid
flowchart LR
    D[Drive: grabaciones] -->|fetch| P[pieces/pieza]
    P -->|render: piano-video| V[output/pieza.mp4]
    V --> R{Edu revisa}
    R -->|upload, confirma| Dv[Drive: videos]
    R -->|upload --to youtube, confirma| Y[YouTube]
    Dv -.-> N[n8n, después] -.-> Y
```

## Estructura

```text
src/piano_video_scripts/
  domain/  application/  adapters/  cli.py
config/   channel.toml, publish.toml, local.example.toml (local.toml fuera de git)
pieces/<pieza>/   piece.toml, narration.toml, publish.toml, score, fondo
```

## Google

- Un cliente OAuth de escritorio en modo *Testing* con Edu como usuario de prueba: el permiso caduca a los 7 días ([guía](../../docs/google.md)).
- Alcances: `drive.readonly`, `drive.file` y `youtube` ([spec 002](../002-datos-de-youtube/spec.md)). Falta comprobar qué advertencia muestra Google para `drive.readonly`.
- Falta confirmar con una subida real que YouTube no bloquea como privados los videos subidos por API.
