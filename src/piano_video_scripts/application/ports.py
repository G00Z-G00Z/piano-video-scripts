"""What the use cases need from the outside world."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from piano_video_scripts.domain.publishing import VideoMetadata


@dataclass(frozen=True)
class Uploaded:
    video_id: str
    privacy: str  # what YouTube says it applied


class Uploader(Protocol):
    def upload(self, video: Path, metadata: VideoMetadata) -> Uploaded: ...
    def set_thumbnail(self, video_id: str, image: Path) -> None: ...


class UploadLog(Protocol):
    def entries(self) -> list[dict]: ...
    def append(self, entry: dict) -> None: ...
    def digest(self, video: Path) -> str: ...
