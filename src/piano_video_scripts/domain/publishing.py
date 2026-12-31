"""What is sent to YouTube with a video, and the limits YouTube puts on it."""

from dataclasses import dataclass
from pathlib import Path
from string import Formatter

from piano_video_scripts.domain.errors import ConfigError

PRIVACY = ("private", "unlisted", "public")
PLACEHOLDERS = ("title", "composer", "pianist")
MAX_TITLE = 100  # characters
MAX_DESCRIPTION = 5000  # bytes
MAX_TAGS = 500  # characters, counted as YouTube does
MAX_THUMBNAIL = 2 * 1024 * 1024
THUMBNAIL_SUFFIXES = (".jpg", ".jpeg", ".png")


@dataclass(frozen=True)
class PublishSettings:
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


def parse_publish(table: dict, language: object = None) -> PublishSettings:
    """Validate the merged publish settings (their names were already checked)."""
    values: dict = {}
    for key, value in table.items():
        if key == "privacy":
            if value not in PRIVACY:
                raise ConfigError(f"{key} debe ser uno de {PRIVACY}")
        elif key in ("title", "description"):
            if not isinstance(value, str) or not value.strip():
                raise ConfigError(f"{key} debe ser un texto no vacío")
            _check_template(value, key)
        elif key == "tags":
            if not isinstance(value, list) or not all(isinstance(tag, str) and tag.strip() for tag in value):
                raise ConfigError(f"{key} debe ser una lista de textos no vacíos")
            for tag in value:
                _check_template(tag, key)
            value = tuple(value)
        elif key == "category":
            if not isinstance(value, str) or not value.isdigit():
                raise ConfigError(f'{key} debe ser el número de la categoría entre comillas ("10" es Música)')
        elif key in ("made_for_kids", "notify_subscribers"):
            if not isinstance(value, bool):
                raise ConfigError(f"{key} debe ser true o false")
        elif key == "playlist":
            if not isinstance(value, str):
                raise ConfigError(f"{key} debe ser el nombre de una lista de tu canal")
            value = value.strip() or None
        elif key == "thumbnail":
            if not isinstance(value, str):
                raise ConfigError(f"{key} debe ser la ruta de una imagen")
            if not value.strip():
                continue
            value = Path(value)
            if value.suffix.lower() not in THUMBNAIL_SUFFIXES:
                raise ConfigError(f"{key} debe ser un .jpg o .png")
        values[key] = value
    if language is not None and (not isinstance(language, str) or not language.strip()):
        raise ConfigError("language debe ser un código de idioma, como \"es\"")
    return PublishSettings(**values, language=language)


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
