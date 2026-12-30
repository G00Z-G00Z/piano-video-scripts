# Tareas: de Drive a YouTube

**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md). Depende de la [CLI instalable](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/claude/project-thread-v0tq13/specs/002-cli-instalable/tasks.md), salvo T001 a T004.

## Preparación

- [x] T001 Crear el repo público `piano-video-scripts` y traer aquí la base
- [ ] T002 Crear el proyecto de Google Cloud y el cliente OAuth (Edu)
- [x] T003 Traer el código de subida del PR #1 con sus pruebas (`auth` y `publish`)
- [x] T015 `publish` pide confirmación y sube como público (FR-005, FR-010)
- [ ] T016 Repuntar a `main` los enlaces al pipeline cuando sus specs estén ahí
- [ ] T004 Primera subida real con un video que Edu ya aprobó, para confirmar que queda público

## Historia 1 (P1)

- [ ] T005 [US1] Fuente local de piezas y estado por pieza
- [ ] T006 [US1] Fuente Drive con huellas de contenido
- [ ] T007 [US1] Formar la carpeta de la pieza y llamar a `piano-video`
- [ ] T008 [US1] Validar los datos de YouTube antes del render (FR-009)
- [ ] T009 [US1] `run` con candado contra corridas simultáneas
- [ ] T010 [US1] Dockerfile (`FROM piano-video-pipeline`) y compose

## Historias 2 y 3

- [ ] T011 [US2] Comandos por etapa, `--dry-run` y `status`
- [ ] T012 [US3] Salida `--json`

## Después

- [ ] T013 Decidir quién sube (A o B) y, si es n8n, guardar sus workflows sin credenciales
- [ ] T014 Pasar aquí la configuración del canal y las piezas de Edu
