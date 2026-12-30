"""Read the publish settings of a piece: config/etl.toml, publish.toml, command line."""

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

from piano_video_scripts.domain.errors import ConfigError
from piano_video_scripts.domain.publishing import MAX_THUMBNAIL, PublishSettings, parse_publish

KEYS = tuple(field.name for field in fields(PublishSettings))


@dataclass(frozen=True)
class Piece:
    title: str
    composer: str
    pianist: str
    publish: PublishSettings


def _read(path: Path) -> dict:
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except FileNotFoundError:
        raise ConfigError(f"no existe {path}") from None
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ConfigError(f"{path} no es TOML válido: {error}") from None


def _layer(path: Path, known: tuple[str, ...]) -> dict:
    """A settings file, with its thumbnail path made relative to that file."""
    layer = _read(path)
    if unknown := [key for key in layer if key not in known]:
        raise ConfigError(f"{path}: clave desconocida {unknown[0]}; se puede usar {', '.join(known)}")
    if isinstance(layer.get("thumbnail"), str) and layer["thumbnail"].strip():
        layer["thumbnail"] = str(path.parent.resolve() / layer["thumbnail"])
    return layer


def load_piece(piece_dir: Path, defaults: Path, overrides: dict | None = None) -> Piece:
    settings = _layer(defaults, (*KEYS, "pianist"))
    about = _read(piece_dir / "piece.toml").get("piece")
    for key in ("title", "composer"):
        value = about.get(key) if isinstance(about, dict) else None
        if not isinstance(value, str) or not value.strip():
            raise ConfigError(f"{piece_dir / 'piece.toml'}: piece.{key} debe ser un texto no vacío")
    if (own := piece_dir / "publish.toml").exists():
        settings |= _layer(own, KEYS)
    settings |= overrides or {}
    pianist = settings.pop("pianist", "")
    if not isinstance(pianist, str):
        raise ConfigError("pianist debe ser un texto")
    publish = parse_publish(settings, settings.pop("language", None))
    if thumbnail := publish.thumbnail:
        if not thumbnail.is_file():
            raise ConfigError(f"thumbnail: no existe {thumbnail}")
        if thumbnail.stat().st_size > MAX_THUMBNAIL:
            raise ConfigError(f"thumbnail pasa de 2 MB: {thumbnail}")
    return Piece(about["title"].strip(), about["composer"].strip(), pianist.strip(), publish)
