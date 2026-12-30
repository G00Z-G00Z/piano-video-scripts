"""Upload a rendered video once, and remember that it was uploaded."""

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from piano_video_scripts.application.ports import Uploader, UploadLog
from piano_video_scripts.domain.errors import PublishError
from piano_video_scripts.domain.publishing import VideoMetadata

URL = "https://youtu.be/"


class PublishVideo:
    def __init__(
        self,
        uploader: Callable[[], Uploader],
        history: UploadLog,
        confirm: Callable[[Path, VideoMetadata], None],
        log: Callable[[str], None] = print,
        warn: Callable[[str], None] = print,
    ):
        # a factory: nothing touches the credentials before the local checks pass
        self.uploader, self.history, self.log, self.warn = uploader, history, log, warn
        # raises PublishError unless the user approves the upload
        self.confirm = confirm

    def __call__(
        self, video: Path, metadata: VideoMetadata, thumbnail: Path | None = None, again: bool = False
    ) -> str:
        """Return the URL of the uploaded video."""
        if not video.is_file():
            raise PublishError(f"no existe el video {video}; genéralo e indícalo con --video")
        entries = self.history.entries()
        digest = self.history.digest(video)
        same = [entry for entry in entries if entry.get("sha256") == digest]
        if same and not again:
            raise PublishError(f"este archivo ya se subió: {same[-1].get('url')} (--again para subirlo otra vez)")
        if entries and not same:
            self.warn(f"esta pieza ya se subió antes ({entries[-1].get('url')}); el archivo cambió y se sube como otro video")

        self.confirm(video, metadata)
        uploader = self.uploader()
        self.log(f"subiendo {video} como {metadata.privacy}")
        uploaded = uploader.upload(video, metadata)
        url = URL + uploaded.video_id
        self.log(f"subido: {url}")
        self.history.append(
            {
                "video_id": uploaded.video_id,
                "url": url,
                "sha256": digest,
                "privacy": uploaded.privacy,
                "date": datetime.now(UTC).isoformat(timespec="seconds"),
            }
        )
        if uploaded.privacy != metadata.privacy:
            self.warn(f"se pidió {metadata.privacy} y YouTube lo dejó como {uploaded.privacy}")
        if thumbnail:
            try:
                uploader.set_thumbnail(uploaded.video_id, thumbnail)
                self.log("miniatura puesta")
            except PublishError as error:
                self.warn(
                    f"el video se subió, pero la miniatura no: {error}. Ponla en YouTube Studio "
                    "(las miniaturas propias piden verificar el canal con un teléfono)"
                )
        return url
