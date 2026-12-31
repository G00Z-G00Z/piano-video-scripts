"""A gradient background for a piece."""

from pathlib import Path

from PIL import Image, ImageColor

from piano_video_scripts.domain.errors import ConfigError

SIZE = (1920, 1080)


def gradient(colors: str, target: Path) -> None:
    """Write a top-to-bottom gradient between two colors, as "#101a3c,#0f4c5c"."""
    try:
        top, bottom = (ImageColor.getcolor(color.strip(), "RGB") for color in colors.split(","))
    except ValueError:
        raise ConfigError(f'--colors pide dos colores como "#101a3c,#0f4c5c", no {colors!r}') from None
    mask = Image.linear_gradient("L").resize(SIZE)
    Image.composite(Image.new("RGB", SIZE, bottom), Image.new("RGB", SIZE, top), mask).save(target)
