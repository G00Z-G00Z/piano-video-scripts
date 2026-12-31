"""Which video is meant, and what an update would change on it."""

import re

from piano_video_scripts.domain.errors import ConfigError
from piano_video_scripts.domain.publishing import VideoMetadata

_ID = r"[A-Za-z0-9_-]{11}"
_ADDRESS = rf"(?:youtu\.be/|[?&]v=|/shorts/|studio\.youtube\.com/video/)({_ID})(?![A-Za-z0-9_-])"
# writable fields: an update clears or resets the ones it leaves out
_SNIPPET = ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
_STATUS = ("privacyStatus", "selfDeclaredMadeForKids", "embeddable", "publicStatsViewable", "license", "publishAt")


def video_id(value: str) -> str:
    """Accept the id or any of the video's addresses."""
    value = value.strip()
    if re.fullmatch(_ID, value):
        return value
    if found := re.search(_ADDRESS, value):
        return found[1]
    raise ConfigError(f"no reconozco un video de YouTube en {value!r}")


def plan_update(video: dict, metadata: VideoMetadata, privacy: str | None) -> tuple[list[str], dict]:
    """The lines to show and the parts to send. Privacy changes only when asked for."""
    lines: list[str] = []
    parts: dict = {}
    old = video.get("snippet", {})
    new = {key: old[key] for key in _SNIPPET if key in old}
    wanted = {
        "title": ("título", metadata.title),
        "description": ("descripción", metadata.description),
        "tags": ("etiquetas", list(metadata.tags)),
        "categoryId": ("categoría", metadata.category),
    }
    if metadata.language:
        wanted["defaultLanguage"] = ("idioma", metadata.language)
    for key, (label, value) in wanted.items():
        before = old.get(key, [] if key == "tags" else "")
        # YouTube does not keep the order of the tags
        if (sorted(before) != sorted(value)) if key == "tags" else (before != value):
            lines.append(_change(label, before, value))
            new[key] = value
    if lines:
        parts["snippet"] = new
    status = video.get("status", {})
    if privacy and privacy != status.get("privacyStatus"):
        lines.append(_change("privacidad", status.get("privacyStatus", ""), privacy))
        parts["status"] = {key: status[key] for key in _STATUS if key in status} | {"privacyStatus": privacy}
        if privacy != "private":
            parts["status"].pop("publishAt", None)
    return lines, parts


def _change(label: str, before: object, after: object) -> str:
    def text(value: object) -> str:
        if isinstance(value, list):
            value = ", ".join(value)
        value = str(value) or "(vacío)"
        return f"\n    {value}".replace("\n", "\n    ") if "\n" in value else value

    return f"{label}:\n  antes: {text(before)}\n  después: {text(after)}"


def describe(video: dict, identifier: str) -> list[str]:
    """Enough to recognize a video before deleting it."""
    snippet, status = video.get("snippet", {}), video.get("status", {})
    return [
        f"título: {snippet.get('title', '?')}",
        f"canal: {snippet.get('channelTitle', '?')}",
        f"subido: {snippet.get('publishedAt', '?')}",
        f"privacidad: {status.get('privacyStatus', '?')}",
        f"vistas: {video.get('statistics', {}).get('viewCount', '?')}",
        f"dirección: https://youtu.be/{identifier}",
    ]
