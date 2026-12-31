---
name: escribir-guion
description: Redacta con Edu las tarjetas de texto del video (narration.toml) en español e inglés. Úsalo para crear o corregir el guion de una pieza.
---

# Escribir el guion

Parte de `notas.md`; si no existe, usa primero `investigar-pieza`.

## Reglas

- Edu aprueba el texto **antes** de darlo por bueno. Muéstralo como tabla: tiempo, español, inglés.
- Solo datos con fuente y comentarios que Edu sí dijo.
- Para pianistas y para quien no sabe de piano; familia primero. Una idea por tarjeta.
- El primer borrador ya sale largo: tarjetas durante casi toda la pieza (una cada 8 a 10 segundos; unas 11 en una pieza de 1:40).
- Incluye al menos dos de contexto histórico (época, compositor, qué significa el título), con fuente.
- El tono sigue el ambiente que pidió Edu (tormenta: misterioso y con imágenes; calma: sereno). Si las imágenes no son palabras suyas, dilo al mostrar el guion.
- `start` y `end` son segundos **de la pieza** (0 = primera nota); puede ser negativo al inicio. Una tarjeta a la vez, máximo 15 caracteres por segundo, sin contar 0.6 s de aparición y salida.

```toml
[[card]]
start = -3.0
end = 7.5
side = "left"      # o "right"
es = "Texto."
en = "Text."
```

Para ligar tarjetas con lo que suena, usa la partitura y el MIDI, y pide a Edu confirmar los momentos.

## Revisar

```bash
piano-video validate pieces/<pieza> --config config/channel.toml --files
```

Mientras no esté aprobado, pon `# DRAFT` arriba del archivo; al aprobarlo, cambia la línea por `# Text approved by Edu on <fecha>.` Ejemplo: [pieces/arabesque/narration.toml](../../../pieces/arabesque/narration.toml).
