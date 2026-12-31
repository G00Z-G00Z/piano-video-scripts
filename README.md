# piano-video-scripts

Aquí corro mi canal de piano: bajo mis grabaciones de Drive, genero el video con [piano-video-pipeline](https://github.com/G00Z-G00Z/piano-video-pipeline) y lo subo cuando lo apruebo. Guarda configuraciones y guiones; nunca videos ni credenciales.

## Preparar (una vez)

```bash
uv tool install "git+https://github.com/G00Z-G00Z/piano-video-pipeline@v0.4.0#subdirectory=launcher" && piano-video setup
```

Estos scripts usan la versión [v0.4.0](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/docs/uso.md#instalar) de la CLI de video. Si ya tienes otra, agrega `--force` al `uv tool install` y repite `piano-video setup`.

Luego [configura Google](docs/google.md) ([privacidad](docs/privacidad.md)). La CLI de video necesita Docker; este repo, solo `uv`.

## Uso

Para una pieza que aún no está en el repo: **[subir una canción nueva](docs/nueva-cancion.md)**.

Desde la raíz del repo, tres comandos:

```bash
uv run piano-scripts fetch arabesque     # baja recording.mid y el audio de Drive (opcional)
uv run piano-scripts render arabesque    # genera output/arabesque/arabesque.mp4
uv run piano-scripts upload arabesque    # lo muestra, pregunta y sube a Drive
```

- `render arabesque --preview 20` saca el cuadro del segundo 20. Cualquier otro argumento llega tal cual a `piano-video` (`--speed 0.4`, `--audio synth`).
- `upload arabesque --to youtube` sube a YouTube como público y a la lista «Mi camino en el piano», según `config/publish.toml`; pregunta antes. [Más opciones](docs/youtube.md).
- `background arabesque --colors "#101a3c,#0f4c5c"` genera un fondo y dice qué poner en `piece.toml`.

## Qué hay

| Carpeta | Contenido |
| --- | --- |
| `pieces/<pieza>/` | `piece.toml`, `narration.toml`, `publish.toml`, partitura y fondo |
| `config/` | `channel.toml` (video), `publish.toml` (subida), `local.toml` (fuera de git) |

Pruebas: `uv run pytest`.

## Documentación

- [Subir una canción nueva](docs/nueva-cancion.md)
- [Configurar Google](docs/google.md)
- [Subir videos](docs/youtube.md)
- [Constitución](.specify/memory/constitution.md)
- [Spec](specs/001-drive-a-youtube/spec.md), [plan](specs/001-drive-a-youtube/plan.md) y [tareas](specs/001-drive-a-youtube/tasks.md)
- [Datos del video en YouTube](specs/002-datos-de-youtube/spec.md)

## Licencia

[MIT](LICENSE). Cada partitura indica su fuente y licencia en su `SOURCE.md`.
