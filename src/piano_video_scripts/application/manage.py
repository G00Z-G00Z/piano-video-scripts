"""Change or delete a video that is already on YouTube, after the user approves it."""

from collections.abc import Callable
from pathlib import Path

from piano_video_scripts.application.ports import YouTubeUploader
from piano_video_scripts.domain.errors import PublishError
from piano_video_scripts.domain.managing import describe, plan_update
from piano_video_scripts.domain.publishing import VideoMetadata


def update_video(
    youtube: YouTubeUploader,
    identifier: str,
    metadata: VideoMetadata,
    confirm: Callable[[list[str]], None],
    privacy: str | None = None,
    thumbnail: Path | None = None,
    log: Callable[[str], None] = print,
) -> bool:
    """False if there was nothing to change. `confirm` raises unless the user approves."""
    video = youtube.get(identifier)
    lines, parts = plan_update(video, metadata, privacy)
    if thumbnail:
        lines.append(f"miniatura: se reemplaza por {thumbnail}")
    if not lines:
        return False
    confirm([*describe(video, identifier), "cambios:", *lines])
    if parts:
        youtube.update(identifier, parts)
        log("datos actualizados")
    if thumbnail:
        try:
            youtube.set_thumbnail(identifier, thumbnail)
        except PublishError as error:
            done = "los datos sí cambiaron, pero " if parts else ""
            raise PublishError(f"{done}la miniatura no se pudo poner: {error}") from None
        log("miniatura puesta")
    return True


def delete_video(youtube: YouTubeUploader, identifier: str, confirm: Callable[[list[str]], None]) -> None:
    video = youtube.get(identifier)
    confirm(describe(video, identifier))
    youtube.delete(identifier)
