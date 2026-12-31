"""Upload a rendered video once per destination, after the user approves it."""

from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from piano_video_scripts.application.ports import Destination, DriveStore, Uploaded, UploadLog, YouTubeUploader
from piano_video_scripts.domain.errors import PublishError
from piano_video_scripts.domain.publishing import VideoMetadata


class ToDrive:
    name = "drive"

    def __init__(self, drive: Callable[[], DriveStore], folder: str, filename: str, log: Callable[[str], None] = print):
        self.drive, self.folder, self.filename, self.log = drive, folder, filename, log

    def summary(self) -> list[str]:
        return [f"destino: Google Drive, carpeta {self.folder!r}", f"nombre: {self.filename}"]

    def upload(self, video: Path) -> Uploaded:
        drive = self.drive()
        folder = drive.own_folder(self.folder)
        self.log(f"subiendo {video} a Drive")
        return drive.upload(video, self.filename, folder)

    def finish(self, uploaded: Uploaded) -> None:
        pass


class ToYouTube:
    name = "youtube"

    def __init__(
        self,
        youtube: Callable[[], YouTubeUploader],
        metadata: VideoMetadata,
        thumbnail: Path | None = None,
        playlist: str | None = None,
        log: Callable[[str], None] = print,
        warn: Callable[[str], None] = print,
        current_url: str | None = None,
        save_url: Callable[[str], None] = lambda _: None,
    ):
        self.current_url, self.save_url = current_url, save_url
        self.youtube, self.metadata, self.thumbnail = youtube, metadata, thumbnail
        self.playlist, self.log, self.warn = playlist, log, warn

    def summary(self) -> list[str]:
        metadata = self.metadata
        return [
            "destino: YouTube",
            *(
                [f"esta pieza ya tiene video: {self.current_url} (se sube otro, ese no se borra)"]
                if self.current_url
                else []
            ),
            f"título: {metadata.title}",
            f"descripción:\n{metadata.description}",
            f"etiquetas: {', '.join(metadata.tags)}",
            f"privacidad: {metadata.privacy}",
            f"lista de reproducción: {self.playlist or 'ninguna'}",
            f"miniatura: {self.thumbnail or 'ninguna (la elige YouTube)'}",
            f"categoría: {metadata.category}",
            f"idioma: {metadata.language or 'sin indicar'}",
            f"hecho para niños: {'sí' if metadata.made_for_kids else 'no'}",
            f"avisar a suscriptores: {'sí' if metadata.notify_subscribers else 'no'}",
        ]

    def upload(self, video: Path) -> Uploaded:
        self.uploader = self.youtube()
        # looked up first, so a wrong name stops before the video is sent
        self.playlist_id = self.uploader.find_playlist(self.playlist) if self.playlist else None
        self.log(f"subiendo {video} a YouTube como {self.metadata.privacy}")
        return self.uploader.upload(video, self.metadata)

    def finish(self, uploaded: Uploaded) -> None:
        if uploaded.privacy != self.metadata.privacy:
            self.warn(f"se pidió {self.metadata.privacy} y YouTube lo dejó como {uploaded.privacy}")
        self._set_thumbnail(uploaded)
        self._add_to_playlist(uploaded)
        self.save_url(uploaded.url)

    def _add_to_playlist(self, uploaded: Uploaded) -> None:
        if not self.playlist_id:
            return
        try:
            self.uploader.add_to_playlist(self.playlist_id, uploaded.id)
            self.log(f"agregado a la lista {self.playlist!r}")
        except PublishError as error:
            self.warn(
                f"el video se subió, pero no entró a la lista {self.playlist!r}: {error}. "
                "Agrégalo en YouTube Studio"
            )

    def _set_thumbnail(self, uploaded: Uploaded) -> None:
        if not self.thumbnail:
            return
        try:
            self.uploader.set_thumbnail(uploaded.id, self.thumbnail)
            self.log("miniatura puesta")
        except PublishError as error:
            self.warn(
                f"el video se subió, pero la miniatura no: {error}. Ponla en YouTube Studio "
                "(las miniaturas propias piden verificar el canal con un teléfono)"
            )


class PublishVideo:
    def __init__(
        self,
        history: UploadLog,
        confirm: Callable[[Path, list[str]], None],
        log: Callable[[str], None] = print,
        warn: Callable[[str], None] = print,
    ):
        self.history, self.log, self.warn = history, log, warn
        # raises PublishError unless the user approves the upload
        self.confirm = confirm

    def __call__(self, video: Path, destination: Destination, again: bool = False) -> str:
        """Return the URL of the uploaded video."""
        if not video.is_file():
            raise PublishError(f"no existe el video {video}; genéralo con render o indícalo con --video")
        entries = [entry for entry in self.history.entries() if entry.get("destination") == destination.name]
        digest = self.history.digest(video)
        same = [entry for entry in entries if entry.get("sha256") == digest]
        if same and not again:
            raise PublishError(f"este archivo ya se subió: {same[-1].get('url')} (--again para subirlo otra vez)")
        if entries and not same:
            self.warn(
                f"esta pieza ya se subió antes ({entries[-1].get('url')}); "
                "el archivo cambió y se sube como otro video"
            )

        # the destination connects only inside upload(): nothing touches credentials before this
        self.confirm(video, destination.summary())
        uploaded = destination.upload(video)
        self.log(f"subido: {uploaded.url}")
        self.history.append(
            {
                "destination": destination.name,
                "id": uploaded.id,
                "url": uploaded.url,
                "sha256": digest,
                "privacy": uploaded.privacy,
                "date": datetime.now(UTC).isoformat(timespec="seconds"),
            }
        )
        destination.finish(uploaded)
        return uploaded.url
