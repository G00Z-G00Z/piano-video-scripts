"""Read the settings in config/ and in a piece, with pydantic-settings.

Only the TOML files and the command line count: environment variables are not read.
"""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

import tomlkit
from pydantic import BaseModel, ValidationError, field_validator
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, TomlConfigSettingsSource

from piano_video_scripts.domain.errors import ConfigError
from piano_video_scripts.domain.publishing import MAX_THUMBNAIL, PublishSettings

DRIVE_FOLDER = "piano-videos"
PLACEHOLDER = "ID-DE-TU-CARPETA-DE-GRABACIONES"


@dataclass(frozen=True)
class Piece:
    title: str
    composer: str
    publish: PublishSettings


def _text(value: object, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"{name} debe ser un texto no vacío")
    return value.strip()


class _Toml(TomlConfigSettingsSource):
    """One TOML file; a missing or broken one is an error, not an empty layer."""

    def __init__(self, settings_cls: type[BaseSettings], path: Path):
        if not path.is_file():
            raise ConfigError(f"no existe {path}")
        super().__init__(settings_cls, toml_file=path)

    def _read_file(self, path: Path) -> dict:
        try:
            return super()._read_file(path)
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
            raise ConfigError(f"{path} no es TOML válido: {error}") from None


class _PublishLayer(_Toml):
    """A publish.toml: its keys are checked and its thumbnail is relative to it."""

    extra_keys: tuple[str, ...] = ()  # allowed in the file but not a publish setting

    def _read_file(self, path: Path) -> dict:
        layer = super()._read_file(path)
        known = (*PublishSettings.model_fields, *self.extra_keys)
        if unknown := [key for key in layer if key not in known]:
            raise ConfigError(f"{path}: clave desconocida {unknown[0]}; se puede usar {', '.join(known)}")
        if isinstance(layer.get("thumbnail"), str) and layer["thumbnail"].strip():
            layer["thumbnail"] = str(path.parent.resolve() / layer["thumbnail"])
        return {key: value for key, value in layer.items() if key not in self.extra_keys}


LINK = "youtube_url"  # written by upload; only a piece has it


class _PieceLayer(_PublishLayer):
    extra_keys = (LINK,)


class _ChannelDefaults(_PublishLayer):
    extra_keys = ("drive_folder",)


def _publish_settings(defaults: Path, own: Path, overrides: dict) -> PublishSettings:
    """Merge the layers; the first source wins: command line, piece, channel."""

    class Layers(PublishSettings, BaseSettings):
        @classmethod
        def settings_customise_sources(cls, settings_cls, init_settings, **_) -> tuple[PydanticBaseSettingsSource, ...]:
            piece = (_PieceLayer(settings_cls, own),) if own.exists() else ()
            return (init_settings, *piece, _ChannelDefaults(settings_cls, defaults))

    return Layers(**overrides)


def _load(model: type[BaseSettings], path: Path):
    """A file of which only some keys matter here."""

    class Loaded(model):
        @classmethod
        def settings_customise_sources(cls, settings_cls, **_) -> tuple[PydanticBaseSettingsSource, ...]:
            return (_Toml(settings_cls, path),)

    try:
        return Loaded()
    except ValidationError as error:
        raise ConfigError(f"{path}: {error.errors()[0]['msg']}") from None


class _About(BaseModel):
    title: str | None = None
    composer: str | None = None


class _PieceFile(BaseSettings, extra="ignore"):
    piece: _About = _About()


class _Channel(BaseModel):
    pianist: object = ""


class _ChannelFile(BaseSettings, extra="ignore"):
    channel: _Channel = _Channel()


class _DriveFile(BaseSettings, extra="ignore"):
    drive_folder: object = DRIVE_FOLDER


class _LocalFile(BaseSettings, extra="ignore"):
    recordings_folder: object = None


class _DriveName(BaseSettings, extra="ignore"):
    folder: object = None


class _LinkFile(BaseSettings, extra="ignore"):
    youtube_url: object = None


def youtube_url(piece_dir: Path) -> str | None:
    """The video this piece already has on YouTube, if its publish.toml says so."""
    path = piece_dir / "publish.toml"
    value = _load(_LinkFile, path).youtube_url if path.exists() else None
    return _text(value, f"{path}: {LINK}") if value not in (None, "") else None


def save_youtube_url(piece_dir: Path, url: str) -> None:
    """Write the link in the piece's publish.toml, keeping its comments and other keys."""
    path = piece_dir / "publish.toml"
    document = tomlkit.parse(path.read_text(encoding="utf-8")) if path.exists() else tomlkit.document()
    document[LINK] = url
    path.write_text(tomlkit.dumps(document), encoding="utf-8")


def remove_youtube_url(piece_dir: Path) -> None:
    """Forget the link in the piece's publish.toml, keeping everything else."""
    path = piece_dir / "publish.toml"
    document = tomlkit.parse(path.read_text(encoding="utf-8"))
    del document[LINK]
    path.write_text(tomlkit.dumps(document), encoding="utf-8")


def drive_name(piece_dir: Path) -> str | None:
    """The Drive subfolder of a piece, when it is not named like the piece."""
    path = piece_dir / "drive.toml"
    value = _load(_DriveName, path).folder if path.exists() else None
    return _text(value, f"{path}: folder") if value is not None else None


def save_drive_name(piece_dir: Path, name: str) -> None:
    path = piece_dir / "drive.toml"
    document = tomlkit.parse(path.read_text(encoding="utf-8")) if path.exists() else tomlkit.document()
    document["folder"] = name
    path.write_text(tomlkit.dumps(document), encoding="utf-8")


def pianist(channel: Path) -> str:
    """channel.pianist of the video CLI's config layer; "" if it has none."""
    value = _load(_ChannelFile, channel).channel.pianist
    if not isinstance(value, str):
        raise ConfigError(f"{channel}: channel.pianist debe ser un texto")
    return value.strip()


def drive_folder(defaults: Path) -> str:
    return _text(_load(_DriveFile, defaults).drive_folder, f"{defaults}: drive_folder")


def recordings_folder(local: Path) -> str:
    """The Drive id of the recordings root, from the gitignored local settings."""
    missing = f"falta la carpeta de grabaciones: usa --folder o copia config/local.example.toml a {local}"
    if not local.is_file():
        raise ConfigError(missing)
    value = _load(_LocalFile, local).recordings_folder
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
    about_file = piece_dir / "piece.toml"
    about = _load(_PieceFile, about_file).piece
    title, composer = (_text(getattr(about, key), f"{about_file}: piece.{key}") for key in ("title", "composer"))
    publish = _publish_settings(defaults, piece_dir / "publish.toml", overrides or {})
    if "thumbnail" not in publish.model_fields_set and thumbnail and thumbnail.is_file():
        publish = publish.model_copy(update={"thumbnail": thumbnail.resolve()})
    if image := publish.thumbnail:
        if not image.is_file():
            raise ConfigError(f"thumbnail: no existe {image}")
        if image.stat().st_size > MAX_THUMBNAIL:
            raise ConfigError(f"thumbnail pasa de 2 MB: {image}")
    return Piece(title, composer, publish)
