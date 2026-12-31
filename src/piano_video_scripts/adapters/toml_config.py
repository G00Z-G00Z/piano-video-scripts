"""Read the settings in config/ and in a piece."""

import re
import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

from piano_video_scripts.domain.errors import ConfigError
from piano_video_scripts.domain.publishing import MAX_THUMBNAIL, PublishSettings, parse_publish

KEYS = tuple(field.name for field in fields(PublishSettings))
DRIVE_FOLDER = "piano-videos"
PLACEHOLDER = "ID-DE-TU-CARPETA-DE-GRABACIONES"


@dataclass(frozen=True)
class Piece:
    title: str
    composer: str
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


def _text(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{name} debe ser un texto no vacío")
    return value.strip()


def pianist(channel: Path) -> str:
    """channel.pianist of the video CLI's config layer; "" if it has none."""
    table = _read(channel).get("channel")
    value = table.get("pianist", "") if isinstance(table, dict) else ""
    if not isinstance(value, str):
        raise ConfigError(f"{channel}: channel.pianist debe ser un texto")
    return value.strip()


def drive_folder(defaults: Path) -> str:
    return _text(_read(defaults).get("drive_folder", DRIVE_FOLDER), f"{defaults}: drive_folder")


def recordings_folder(local: Path) -> str:
    """The Drive id of the recordings root, from the gitignored local settings."""
    missing = f"falta la carpeta de grabaciones: usa --folder o copia config/local.example.toml a {local}"
    if not local.is_file():
        raise ConfigError(missing)
    value = _read(local).get("recordings_folder")
    if not value or value == PLACEHOLDER:
        raise ConfigError(missing)
    return folder_id(_text(value, f"{local}: recordings_folder"))


def folder_id(value: str) -> str:
    """Accept the id or the folder's address."""
    found = re.search(r"/folders/([\w-]+)", value)
    return found[1] if found else value


def load_piece(
    piece_dir: Path, defaults: Path, overrides: dict | None = None, thumbnail: Path | None = None
) -> Piece:
    """`thumbnail` is used when it exists and no settings file says anything about it."""
    settings = _layer(defaults, (*KEYS, "drive_folder"))
    settings.pop("drive_folder", None)
    about = _read(piece_dir / "piece.toml").get("piece")
    about = about if isinstance(about, dict) else {}
    title, composer = (_text(about.get(key), f"{piece_dir / 'piece.toml'}: piece.{key}") for key in ("title", "composer"))
    if (own := piece_dir / "publish.toml").exists():
        settings |= _layer(own, KEYS)
    settings |= overrides or {}
    if "thumbnail" not in settings and thumbnail and thumbnail.is_file():
        settings["thumbnail"] = str(thumbnail.resolve())
    publish = parse_publish(settings, settings.pop("language", None))
    if thumbnail := publish.thumbnail:
        if not thumbnail.is_file():
            raise ConfigError(f"thumbnail: no existe {thumbnail}")
        if thumbnail.stat().st_size > MAX_THUMBNAIL:
            raise ConfigError(f"thumbnail pasa de 2 MB: {thumbnail}")
    return Piece(title, composer, publish)
