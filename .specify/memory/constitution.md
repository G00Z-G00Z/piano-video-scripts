# Constitución de piano-video-scripts

## Principios

### I. No genera video

Usa la [CLI de video](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/specs/002-cli-instalable/spec.md). No instala ffmpeg ni MIDIVisualizer por su cuenta ni copia su lógica.

### II. Repetir es seguro

Correr dos veces no genera ni sube dos veces lo mismo. Cada etapa deja anotado lo que hizo.

### III. Nada se sube, cambia ni borra sin que Edu lo apruebe

Subir muestra el archivo y sus datos y pide confirmación. `--yes` solo se usa si Edu ya aprobó ese archivo o esos cambios. Borrar muestra qué video es, y sin terminal exige repetir su id.

### IV. Se puede llamar desde otro programa

Cada etapa es un comando con códigos de salida, y salida en JSON cuando haga falta. Las únicas preguntas interactivas son autorizar Google y confirmar una subida, un cambio (`--yes` las salta) o un borrado (`--confirm ID` en su lugar).

### V. Repo público

Guarda configuraciones y guiones. Nunca videos, grabaciones, credenciales, identificadores de carpetas ni correos. Permisos de Google mínimos.

### VI. Todo en local primero

Se corre con `uv` en tu compu; el video lo hace la CLI, con Docker. La nube y n8n vienen después.

**Versión**: 1.1.0 | **Ratificada**: pendiente de Edu | **Última enmienda**: 2026-12-31
