"""What the use cases need from the outside world."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from piano_video_scripts.domain.publishing import VideoMetadata
from piano_video_scripts.domain.recordings import DriveFile


@dataclass(frozen=True)
class Uploaded:
    id: str
    url: str
    privacy: str | None = None  # what YouTube says it applied


class YouTubeUploader(Protocol):
    def upload(self, video: Path, metadata: VideoMetadata) -> Uploaded: ...
    def set_thumbnail(self, video_id: str, image: Path) -> None: ...
    def find_playlist(self, title: str) -> str: ...
    def add_to_playlist(self, playlist_id: str, video_id: str) -> None: ...


class DriveStore(Protocol):
    def folders(self, parent: str) -> list[DriveFile]: ...
    def files(self, parent: str) -> list[DriveFile]: ...
    def download(self, file: DriveFile, target: Path) -> None: ...
    def own_folder(self, name: str) -> str: ...
    def upload(self, video: Path, name: str, folder: str) -> Uploaded: ...


class Destination(Protocol):
    name: str

    def summary(self) -> list[str]:
        """What is about to be sent, without connecting anywhere."""

    def upload(self, video: Path) -> Uploaded: ...

    def finish(self, uploaded: Uploaded) -> None:
        """Extra steps once the upload is on record."""


class UploadLog(Protocol):
    def entries(self) -> list[dict]: ...
    def append(self, entry: dict) -> None: ...
    def digest(self, video: Path) -> str: ...
