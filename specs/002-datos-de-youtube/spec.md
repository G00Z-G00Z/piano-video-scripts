# Especificación: datos del video en YouTube

**Creada**: 2026-12-31 | **Estado**: implementada; probada el 2026-12-31 con una subida privada (lista y miniatura incluidas)

**Origen**: Edu (2026-12-31): configurar título, descripción, miniatura, lista de reproducción y si el video es público. Amplía la [spec 001](../001-drive-a-youtube/spec.md); las claves están en el [contrato](../001-drive-a-youtube/contracts/publish-toml.md).

## Cómo se configura

Dos capas de TOML: `config/publish.toml` tiene los valores de todo el canal y `pieces/<pieza>/publish.toml` sobrescribe solo lo que cambie. `--privacy` gana sobre ambas.

## Escenarios de usuario

### Historia 1: valores del canal y por pieza (P1)

1. **Dado** un valor en `config/publish.toml`, **cuando** subo una pieza que no lo cambia, **entonces** se usa ese.
2. **Dado** el mismo valor en el `publish.toml` de la pieza, **entonces** gana el de la pieza; `playlist = ""` o `thumbnail = ""` lo quitan para esa pieza.
3. **Dado** `upload <pieza> --to youtube`, **entonces** antes de preguntar veo todos los valores finales, incluida la privacidad.

### Historia 2: lista de reproducción (P1)

1. **Dado** `playlist = "Nombre"`, **cuando** acepto la subida, **entonces** el video queda en esa lista de mi canal.
2. **Dado** que no hay una lista con ese nombre, o hay dos, **entonces** el error lo dice, nombra las que hay y no sube el video.
3. **Dado** que el video sube pero no se puede agregar a la lista, **entonces** avisa, para agregarlo en Studio, y la subida queda registrada.

### Historia 3: miniatura (P1)

1. **Dado** `output/<pieza>/<pieza>.jpg` (junto al video), **entonces** esa es la miniatura, sin configurar nada. La genera la [CLI de video](https://github.com/G00Z-G00Z/piano-video-pipeline) desde la versión 0.4.0 (`render` la escribe junto al video).
2. **Dado** `thumbnail = "archivo.jpg"`, **entonces** se usa ese archivo, relativo al TOML que lo nombra.

### Historia 4: el enlace del video (P2)

1. **Dado** una subida a YouTube, **entonces** el enlace queda en `youtube_url` del `publish.toml` de la pieza, sin tocar lo demás del archivo.
2. **Dado** que la pieza ya tiene enlace, **entonces** se muestra antes de confirmar la subida y, al terminar, pregunta si se reemplaza. Sin terminal o sin un sí, se conserva el anterior y se avisa del nuevo.

Volver a subir crea otro video: el anterior no se borra ni se modifica.

## Requisitos funcionales

- **FR-001**: DEBE permitir configurar título, descripción, miniatura, lista de reproducción y privacidad en las dos capas.
- **FR-002**: La lista se nombra por su título (sin distinguir mayúsculas). El programa NO crea listas.
- **FR-003**: La lista DEBE buscarse después de la confirmación y antes de subir.
- **FR-004**: La privacidad DEBE seguir siendo `private` salvo que un TOML o `--privacy` diga otra cosa.
- **FR-005**: Cada subida DEBE seguir preguntando sí o no (001, FR-005).
- **FR-006**: El permiso de YouTube DEBE ser `youtube` en lugar de `youtube.upload` (cambia 001, FR-007): según la definición de la API de Google (`youtube/v3`, revisión 20261222), `playlists.list` no acepta `youtube.upload` y `playlistItems.insert` tampoco. Hay que volver a autorizar.

`youtube` permite también editar y borrar videos. Cambiar y borrar es la [spec 003](../003-cambiar-borrar-y-skills/spec.md).

## Fuera de alcance

Cambiar un video ya subido ([spec 003](../003-cambiar-borrar-y-skills/spec.md)), crear listas, programar la publicación y generar la miniatura (es de la CLI de video).
