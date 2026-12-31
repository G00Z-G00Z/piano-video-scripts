---
name: nuevo-video
description: Guía de principio a fin para el video de una pieza nueva. Úsalo cuando Edu quiera crear un video nuevo o agregar una canción al canal.
---

# Nuevo video

Coordina las demás skills; no repitas aquí lo que ellas hacen. Edu elige, comenta y aprueba; tú investigas, redactas y corres los comandos.

## 1. Pregunta, todo junto

1. Pieza y compositor.
2. ¿Dónde está la grabación? **Drive**, **en esta computadora** (pide la ruta) o **aún no la grabo** (usa `grabar-pieza` y espera).
3. ¿Qué ambiente quieres? (lo detalla `elegir-estilo`)

El nombre de la carpeta es `pieces/<pieza>/`, en minúsculas y con guiones.

## 2. Carpeta y grabación

Crea la carpeta, baja o copia la grabación y **después** escribe `pieces/<pieza>/piece.toml`, con la extensión real del audio. Si el `fetch` no encuentra la subcarpeta, repítelo con `--name` usando el nombre que liste el error.

```toml
[piece]
title = "Título"
composer = "Compositor"
midi = "recording.mid"

[audio]
source = "file"
file = "recording.wav"   # la extensión real; sin audio, quita [audio] y se sintetiza
```

- Drive: `descargar-grabacion`.
- Local: copia (no muevas) a `pieces/<pieza>/recording.mid` y `recording.<wav|flac|mp3|m4a>`. Recuérdale a Edu guardar una copia en Drive.

MIDI y audio tienen que ser de la misma toma.

## 3. En orden

1. `buscar-partitura` (opcional, para colorear cada mano)
2. `investigar-pieza`, que también pide los comentarios de Edu
3. `escribir-guion`, y espera su aprobación
4. `elegir-estilo` (con `buscar-fondo` o `generar-fondo` si hace falta)
5. `generar-video`, y espera su aprobación
6. `escribir-descripcion`, y espera su aprobación
7. `publicar-video`

Al publicar, haz commit de `pieces/<pieza>/` (con fondo y scripts, sin grabaciones) y push directo a `main`, sin PR y sin preguntar. Si Edu retoma a medias, mira qué archivos ya existen y sigue desde ahí.
