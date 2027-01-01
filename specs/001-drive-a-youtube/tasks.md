# Tareas: scripts del canal

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md). Depende de la [CLI de video](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/specs/002-cli-instalable/tasks.md).

## Hecho

- [x] T001 Repo, base y subida a YouTube con confirmación

## Construcción

- [x] T002 [US1] `render` sobre `piano-video`, con la configuración del canal y la pieza del Arabesque
- [x] T003 [US2] `upload --to drive|youtube`, privado por defecto, con registro por destino
- [x] T004 [US3] `fetch` desde Drive
- [x] T005 [US4] `background`
- [x] T006 Guía de Google (`docs/google.md`)
- [x] T011 Fijar la CLI de video en `v0.3.0` (`README.md`, `adapters/video_cli.py`)
- [x] T012 Subir la versión fijada a `v0.4.0`, que genera la miniatura
- [x] T013 Subir la versión fijada a `v0.5.0`, que separa las manos sin partitura (`smart`)

## Con tu ayuda

- [x] T007 Crear el proyecto de Google Cloud y autorizar (Edu)
- [x] T008 Primera subida real a Drive y a YouTube

## Después

- [x] T009 Skills para redactar guiones ([spec 003](../003-cambiar-borrar-y-skills/spec.md))
- [ ] T010 n8n o rutina de Claude
