"""What is sent to YouTube with a video, and the limits YouTube puts on it."""

from dataclasses import dataclass
from pathlib import Path
from string import Formatter

from pydantic import BaseModel, ConfigDict, ValidationInfo, field_validator

from piano_video_scripts.domain.errors import ConfigError

PRIVACY = ("private", "unlisted", "public")
PLACEHOLDERS = ("title", "composer", "pianist")
MAX_TITLE = 100  # characters
MAX_DESCRIPTION = 5000  # bytes
MAX_TAGS = 500  # characters, counted as YouTube does
MAX_THUMBNAIL = 2 * 1024 * 1024
THUMBNAIL_SUFFIXES = (".jpg", ".jpeg", ".png")


class PublishSettings(BaseModel):
    """The keys of a publish.toml. Validators raise ConfigError, which pydantic lets through."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    privacy: str = "private"
    title: str = "{title} — {composer}"
    description: str = "{title}, de {composer}.\nAl piano: {pianist}."
    tags: tuple[str, ...] = ()
    category: str = "10"  # Music
    made_for_kids: bool = False
    notify_subscribers: bool = True
    thumbnail: Path | None = None
    language: str | None = None  # of the title and description
    playlist: str | None = None  # its title on the channel

    @field_validator("privacy", mode="before")
    @classmethod
    def _privacy(cls, value):
        if value not in PRIVACY:
            raise ConfigError(f"privacy debe ser uno de {PRIVACY}")
        return value

    @field_validator("title", "description", mode="before")
    @classmethod
    def _template(cls, value, info: ValidationInfo):
        if not isinstance(value, str) or not value.strip():
            raise ConfigError(f"{info.field_name} debe ser un texto no vacío")
        _check_template(value, info.field_name)
        return value

    @field_validator("tags", mode="before")
    @classmethod
    def _tags(cls, value):
        if not isinstance(value, (list, tuple)) or not all(isinstance(tag, str) and tag.strip() for tag in value):
            raise ConfigError("tags debe ser una lista de textos no vacíos")
        for tag in value:
            _check_template(tag, "tags")
        return tuple(value)

    @field_validator("category", mode="before")
    @classmethod
    def _category(cls, value):
        if not isinstance(value, str) or not value.isdigit():
            raise ConfigError('category debe ser el número de la categoría entre comillas ("10" es Música)')
        return value

    @field_validator("made_for_kids", "notify_subscribers", mode="before")
    @classmethod
    def _flag(cls, value, info: ValidationInfo):
        if not isinstance(value, bool):
            raise ConfigError(f"{info.field_name} debe ser true o false")
        return value

    @field_validator("thumbnail", mode="before")
    @classmethod
    def _thumbnail(cls, value):
        if value is None:
            return None
        if not isinstance(value, (str, Path)):
            raise ConfigError("thumbnail debe ser la ruta de una imagen")
        if not str(value).strip():
            return None
        if Path(value).suffix.lower() not in THUMBNAIL_SUFFIXES:
            raise ConfigError("thumbnail debe ser un .jpg o .png")
        return Path(value)

    @field_validator("language", mode="before")
    @classmethod
    def _language(cls, value):
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ConfigError('language debe ser un código de idioma, como "es"')
        return value

    @field_validator("playlist", mode="before")
    @classmethod
    def _playlist(cls, value):
        if value is None:
            return None
        if not isinstance(value, str):
            raise ConfigError("playlist debe ser el nombre de una lista de tu canal")
        return value.strip() or None


@dataclass(frozen=True)
class VideoMetadata:
    title: str
    description: str
    tags: tuple[str, ...]
    category: str
    privacy: str
    made_for_kids: bool
    notify_subscribers: bool
    language: str | None


def _check_template(template: str, name: str) -> None:
    try:
        parts = list(Formatter().parse(template))
    except ValueError:
        raise ConfigError(f"{name}: llaves sin cerrar (una llave literal se escribe {{{{ o }}}})") from None
    for _, field, spec, conversion in parts:
        if field is None:
            continue
        if field not in PLACEHOLDERS or spec or conversion:
            known = ", ".join(f"{{{p}}}" for p in PLACEHOLDERS)
            raise ConfigError(f"{name}: {{{field}}} no existe; se puede usar {known}")


def tags_length(tags: tuple[str, ...]) -> int:
    """Separators count, and a tag with spaces counts as if it were quoted."""
    return sum(len(tag) + (2 if " " in tag else 0) for tag in tags) + max(len(tags) - 1, 0)


def build_metadata(settings: PublishSettings, title: str, composer: str, pianist: str) -> VideoMetadata:
    """Fill the templates; raise ConfigError for what YouTube would reject."""
    values = {"title": title, "composer": composer, "pianist": pianist}

    def fill(template: str) -> str:
        # a line or tag about the pianist is dropped when there is no pianist
        if not pianist:
            template = "\n".join(line for line in template.split("\n") if "{pianist}" not in line)
        return template.format(**values).strip()

    video_title = fill(settings.title)
    description = fill(settings.description)
    tags = tuple(dict.fromkeys(tag for tag in map(fill, settings.tags) if tag))
    if not video_title:
        raise ConfigError("title queda vacío")
    if len(video_title) > MAX_TITLE:
        raise ConfigError(f"el título tiene {len(video_title)} caracteres y YouTube acepta {MAX_TITLE}: {video_title}")
    if len(description.encode()) > MAX_DESCRIPTION:
        raise ConfigError(f"la descripción pasa de {MAX_DESCRIPTION} bytes")
    for name, value in (("el título", video_title), ("la descripción", description)):
        if "<" in value or ">" in value:
            raise ConfigError(f"{name} no puede llevar < ni >")
    if tags_length(tags) > MAX_TAGS:
        raise ConfigError(f"las etiquetas (tags) pasan de {MAX_TAGS} caracteres")
    return VideoMetadata(
        title=video_title,
        description=description,
        tags=tags,
        category=settings.category,
        privacy=settings.privacy,
        made_for_kids=settings.made_for_kids,
        notify_subscribers=settings.notify_subscribers,
        language=settings.language,
    )
