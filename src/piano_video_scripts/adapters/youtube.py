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
            # show which channel received it
            if channel := response.get("snippet", {}).get("channelTitle"):
                self.log(f"canal: {channel}")
            privacy = response.get("status", {}).get("privacyStatus", metadata.privacy)
            return Uploaded(response["id"], URL + response["id"], privacy)
        except (KeyError, TypeError, AttributeError):
            raise PublishError(f"respuesta inesperada de YouTube: {response}") from None

    def get(self, video_id: str) -> dict:
        """The video as YouTube has it now."""
        request = self.service.videos().list(part="snippet,status,statistics", id=video_id)
        answer = google.call(lambda: request.execute(num_retries=google.RETRIES), "YouTube", PublishError)
        if not answer.get("items"):
            raise PublishError(f"YouTube no tiene el video {video_id}, o es privado de otra cuenta")
        return answer["items"][0]

    def update(self, video_id: str, parts: dict) -> None:
        """Replace whole parts: what a part leaves out, YouTube may clear."""
        request = self.service.videos().update(part=",".join(parts), body={"id": video_id, **parts})
        google.call(lambda: request.execute(num_retries=google.RETRIES), "YouTube", PublishError)

    def delete(self, video_id: str) -> None:
        # no retries: the answer to a second try would hide whether the first one deleted it
        request = self.service.videos().delete(id=video_id)
        google.call(request.execute, "YouTube", PublishError, "revisa YouTube Studio antes de repetir")

    def set_thumbnail(self, video_id: str, image: Path) -> None:
        from googleapiclient.http import MediaFileUpload

        def send():
            kind = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
            media = MediaFileUpload(str(image), mimetype=kind)
            self.service.thumbnails().set(videoId=video_id, media_body=media).execute(num_retries=google.RETRIES)

        google.call(send, "YouTube", PublishError)

    def find_playlist(self, title: str) -> str:
        """The id of the channel's playlist with that title (case does not matter)."""

        def send():
            found, page = [], None
            while True:
                answer = (
                    self.service.playlists()
                    .list(part="snippet", mine=True, maxResults=50, pageToken=page)
                    .execute(num_retries=google.RETRIES)
                )
                found += [(item["id"], item["snippet"]["title"]) for item in answer.get("items", [])]
                page = answer.get("nextPageToken")
                if not page:
                    return found

        playlists = google.call(send, "YouTube", PublishError)
        wanted = title.strip().casefold()
        matches = [identifier for identifier, name in playlists if name.strip().casefold() == wanted]
        if len(matches) == 1:
            return matches[0]
        if matches:
            raise PublishError(f"hay {len(matches)} listas llamadas {title!r}; cambia el nombre de una en YouTube")
        names = ", ".join(sorted(name for _, name in playlists)) or "ninguna"
        raise PublishError(f"no hay una lista {title!r} en el canal; hay: {names}. No se subió nada")

    def add_to_playlist(self, playlist_id: str, video_id: str) -> None:
        body = {"snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}
        # no retries: repeating an insert that arrived would list the video twice
        google.call(
            lambda: self.service.playlistItems().insert(part="snippet", body=body).execute(),
            "YouTube",
            PublishError,
        )
