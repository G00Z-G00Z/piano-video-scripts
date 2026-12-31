"""YouTube Data API through Google's libraries."""

from collections.abc import Callable
from pathlib import Path

from piano_video_scripts.adapters import google
from piano_video_scripts.application.ports import Uploaded
from piano_video_scripts.domain.errors import PublishError
from piano_video_scripts.domain.publishing import VideoMetadata

URL = "https://youtu.be/"
CHUNK = 8 * 1024 * 1024


class YouTube:
    def __init__(self, service, log: Callable[[str], None] = print):
        self.service, self.log = service, log

    @classmethod
    def connect(cls, secrets: Path) -> "YouTube":
        return cls(google.service("youtube", "v3", secrets))

    def upload(self, video: Path, metadata: VideoMetadata) -> Uploaded:
        from googleapiclient.http import MediaFileUpload

        snippet = {
            "title": metadata.title,
            "description": metadata.description,
            "tags": list(metadata.tags),
            "categoryId": metadata.category,
        }
        if metadata.language:
            snippet["defaultLanguage"] = metadata.language
        body = {
            "snippet": snippet,
            # always explicit: without it the API publishes the video
            "status": {"privacyStatus": metadata.privacy, "selfDeclaredMadeForKids": metadata.made_for_kids},
        }

        def send():
            media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=CHUNK, resumable=True)
            request = self.service.videos().insert(
                part="snippet,status", body=body, media_body=media,
                notifySubscribers=metadata.notify_subscribers,
            )
            response = None
            while response is None:
                progress, response = request.next_chunk(num_retries=google.RETRIES)
                if progress:
                    self.log(f"  {progress.progress():.0%}")
            return response

        response = google.call(
            send, "YouTube", PublishError, "revisa YouTube Studio antes de repetir: el video pudo haber llegado"
        )
        try:
            # youtube.upload cannot read the channel later, so show it now
            if channel := response.get("snippet", {}).get("channelTitle"):
                self.log(f"canal: {channel}")
            privacy = response.get("status", {}).get("privacyStatus", metadata.privacy)
            return Uploaded(response["id"], URL + response["id"], privacy)
        except (KeyError, TypeError, AttributeError):
            raise PublishError(f"respuesta inesperada de YouTube: {response}") from None

    def set_thumbnail(self, video_id: str, image: Path) -> None:
        from googleapiclient.http import MediaFileUpload

        def send():
            kind = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
            media = MediaFileUpload(str(image), mimetype=kind)
            self.service.thumbnails().set(videoId=video_id, media_body=media).execute(num_retries=google.RETRIES)

        google.call(send, "YouTube", PublishError)
