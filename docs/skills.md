# Skills

[← README](../README.md)

Instrucciones cortas, una por tarea, para hacer los videos con Claude Code. Ábrelo en la raíz de este repo y pide la tarea; también puedes llamar una por nombre (`/nuevo-video`).

| Skill | Cuándo |
| --- | --- |
| [nuevo-video](../skills/nuevo-video/SKILL.md) | Guía de principio a fin para el video de una pieza nueva |
| [preparar-entorno](../skills/preparar-entorno/SKILL.md) | Instala y revisa lo necesario en una computadora (uv, Docker, la CLI de video y el permiso de Google) |
| [grabar-pieza](../skills/grabar-pieza/SKILL.md) | Cómo grabar MIDI y audio de una pieza en el Clavinova CLP-835 y dónde guardarlos |
| [descargar-grabacion](../skills/descargar-grabacion/SKILL.md) | Baja de Drive el MIDI y el audio de una pieza |
| [buscar-partitura](../skills/buscar-partitura/SKILL.md) | Busca una partitura libre en MusicXML para separar las manos por color |
| [investigar-pieza](../skills/investigar-pieza/SKILL.md) | Investiga la historia y la música de una pieza y recoge los comentarios de Edu en notas.md |
| [escribir-guion](../skills/escribir-guion/SKILL.md) | Redacta con Edu las tarjetas de texto del video (narration.toml) en español e inglés |
| [elegir-estilo](../skills/elegir-estilo/SKILL.md) | Pregunta a Edu qué ambiente quiere y ajusta colores, fondo y efectos del video con vistas previas |
| [buscar-fondo](../skills/buscar-fondo/SKILL.md) | Busca en internet una imagen de fondo con licencia libre para una pieza |
| [generar-fondo](../skills/generar-fondo/SKILL.md) | Genera un fondo para una pieza, con un degradado o con una imagen de IA |
| [generar-video](../skills/generar-video/SKILL.md) | Valida, previsualiza y genera el video y la miniatura de una pieza |
| [escribir-descripcion](../skills/escribir-descripcion/SKILL.md) | Redacta el título, la descripción y las etiquetas de YouTube de una pieza en publish.toml |
| [publicar-video](../skills/publicar-video/SKILL.md) | Sube un video aprobado a Drive o YouTube |
| [actualizar-video](../skills/actualizar-video/SKILL.md) | Cambia un video ya subido (título, descripción, etiquetas, privacidad, miniatura) o lo reemplaza por uno nuevo |
| [borrar-video](../skills/borrar-video/SKILL.md) | Borra un video de YouTube para siempre, mostrando antes cuál es |
| [usar-cli](../skills/usar-cli/SKILL.md) | Referencia de los comandos piano-scripts y piano-video |
| [estructura-repo](../skills/estructura-repo/SKILL.md) | Dónde vive cada cosa en los repos del canal de piano |

`nuevo-video` llama a las demás en orden.

## Instalar y editar

Ya vienen instaladas en `.claude/skills/`, así que basta con clonar o actualizar el repo. La fuente está en `skills/`; después de editarla:

```bash
npx skills add ./skills -a claude-code -y
```

(`npx skills install .` también funciona, pero además reinstala las skills de Spec Kit.) Haz commit de `skills/`, `.claude/skills/` y `skills-lock.json`; las pruebas revisan que coincidan.
