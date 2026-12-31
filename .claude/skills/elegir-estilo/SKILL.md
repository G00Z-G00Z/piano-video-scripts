---
name: elegir-estilo
description: Pregunta a Edu qué ambiente quiere y ajusta colores, fondo y efectos del video con vistas previas. Úsalo al crear un video o cuando quiera cambiar el color o el look.
---

# Elegir el estilo

## 1. Pregunta

- ¿Qué ambiente? (noche, bosque, salón antiguo, mar, fiesta... o lo que evoque)
- ¿Calmado o vivo?
- ¿Algún color que quieras o que no?
- ¿Fondo buscado, generado o el de siempre?

## 2. Propón 2 o 3 opciones

Cada una con nombre, por qué le va a la pieza (mira `notas.md`), color de cada mano, texto y fondo. Manos bien distintas entre sí y con contraste sobre el fondo. Edu prefiere fondos **calmados** que no distraigan.

## 3. Aplica en `pieces/<pieza>/piece.toml`

```toml
[style]
background = "background.jpg"   # junto al piece.toml; ver buscar-fondo y generar-fondo

[style.hands]
left = "#2cf2dc"
right = "#ffbf2e"

[style.text]
color = "#f8f1dc"
accent = "#e0b458"
font = "EB Garamond"            # o DejaVu Serif, DejaVu Sans

[style.visualizer]
time-scale = 0.5                # menor = notas más lentas
particles-count = 120           # o show-particles = false
```

Más claves en la [configuración](https://github.com/G00Z-G00Z/piano-video-pipeline/blob/main/docs/configuracion.md). Cambia solo la pieza; `config/channel.toml` únicamente si Edu quiere cambiar todo el canal.

## 4. Vista previa

```bash
uv run piano-scripts render <pieza> --preview 20
```

Abre `output/<pieza>/preview.png`, revísalo tú y enséñaselo a Edu. Ajusta hasta que diga que sí. Necesita la grabación en la carpeta.
