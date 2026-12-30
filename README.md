# piano-video-scripts

Aquí corro todo mi canal: bajar mis grabaciones de Google Drive, generar el video con [piano-video-pipeline](https://github.com/G00Z-G00Z/piano-video-pipeline) y subirlo a YouTube cuando lo apruebo. Guarda configuraciones y guiones; nunca videos ni credenciales.

## Estado

| Parte | Estado |
| --- | --- |
| Autorizar el canal y subir un video ya generado, con confirmación | Código y pruebas; sin probar contra una cuenta real |
| Descarga de Drive, generar el video, `run` y `status` | Solo especificado |

## Uso

Solo necesitas Docker.

```bash
cp .env.example .env
docker compose build
docker compose run --rm --service-ports scripts auth      # una vez, ver docs/youtube.md
docker compose run --rm scripts publish pieces/example --video output/example/example.mp4 --dry-run
docker compose run --rm scripts publish pieces/example --video output/example/example.mp4
docker compose run --rm --build test
```

`publish` muestra lo que va a subir y pregunta antes de hacerlo (`--yes` salta la pregunta). El video queda público salvo que se pida otra cosa.

## Documentación

- [Subir a YouTube](docs/youtube.md)
- [Constitución](.specify/memory/constitution.md)
- [Spec](specs/001-drive-a-youtube/spec.md), [plan](specs/001-drive-a-youtube/plan.md) y [tareas](specs/001-drive-a-youtube/tasks.md)
- [Configuración de publicación](specs/001-drive-a-youtube/contracts/publish-toml.md)

## Licencia

[MIT](LICENSE).
