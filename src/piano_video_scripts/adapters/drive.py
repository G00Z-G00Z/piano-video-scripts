"""Google Drive API through Google's libraries."""

from collections.abc import Callable
from pathlib import Path

from piano_video_scripts.adapters import google
from piano_video_scripts.application.ports import Uploaded
from piano_video_scripts.domain.errors import DriveError, PublishError
from piano_video_scripts.domain.recordings import DriveFile

FOLDER = "application/vnd.google-apps.folder"
CHUNK = 8 * 1024 * 1024
# marks the videos folder as this app's: with drive.file it can only write into its own
MARK = {"key": "piano-video-scripts", "value": "videos"}


def _quote(text: str) -> str:
    return text.replace("\\", "\\\\").replace("'", "\\'")


class Drive:
    def __init__(self, service, log: Callable[[str], None] = print):
        self.service, self.log = service, log

    @classmethod
    def connect(cls, secrets: Path) -> "Drive":
        return cls(google.service("drive", "v3", secrets))

    def _list(self, query: str) -> list[DriveFile]:
        def send():
            found, page = [], None
            while True:
                answer = (
                    self.service.files()
                    .list(
                        q=f"{query} and trashed = false",
                        fields="nextPageToken, files(id, name, md5Checksum)",
                        pageSize=1000,
                        pageToken=page,
                        supportsAllDrives=True,
                        includeItemsFromAllDrives=True,
                    )
                    .execute(num_retries=google.RETRIES)
                )
                found += [DriveFile(f["id"], f["name"], f.get("md5Checksum")) for f in answer.get("files", [])]
                if not (page := answer.get("nextPageToken")):
                    return found

        return google.call(send, "Drive", DriveError)

    def folders(self, parent: str) -> list[DriveFile]:
        return self._list(f"'{_quote(parent)}' in parents and mimeType = '{FOLDER}'")

    def files(self, parent: str) -> list[DriveFile]:
        return self._list(f"'{_quote(parent)}' in parents and mimeType != '{FOLDER}'")

    def download(self, file: DriveFile, target: Path) -> None:
        """Write `target` only once the whole file arrived."""
        from googleapiclient.http import MediaIoBaseDownload

        partial = target.with_name(target.name + ".part")

        def send():
            with partial.open("wb") as handle:
                request = self.service.files().get_media(fileId=file.id, supportsAllDrives=True)
                download = MediaIoBaseDownload(handle, request, chunksize=CHUNK)
                done = False
                while not done:
                    _, done = download.next_chunk(num_retries=google.RETRIES)
            partial.replace(target)

        try:
            google.call(send, "Drive", DriveError)
        finally:
            partial.unlink(missing_ok=True)

    def own_folder(self, name: str) -> str:
        """The folder this app created with that name, creating it the first time."""
        mark = f"appProperties has {{ key='{MARK['key']}' and value='{MARK['value']}' }}"
        found = self._list(f"name = '{_quote(name)}' and mimeType = '{FOLDER}' and {mark}")
        if found:
            return found[0].id
        body = {"name": name, "mimeType": FOLDER, "appProperties": {MARK["key"]: MARK["value"]}}
        create = self.service.files().create(body=body, fields="id")
        folder = google.call(lambda: create.execute(num_retries=google.RETRIES), "Drive", DriveError)
        self.log(f"carpeta {name!r} creada en Drive")
        return folder["id"]

    def upload(self, video: Path, name: str, folder: str) -> Uploaded:
        from googleapiclient.http import MediaFileUpload

        def send():
            media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=CHUNK, resumable=True)
            request = self.service.files().create(
                body={"name": name, "parents": [folder]}, media_body=media, fields="id, webViewLink"
            )
            response = None
            while response is None:
                progress, response = request.next_chunk(num_retries=google.RETRIES)
                if progress:
                    self.log(f"  {progress.progress():.0%}")
            return response

        response = google.call(
            send, "Drive", PublishError, "revisa Drive antes de repetir: el video pudo haber llegado"
        )
        url = response.get("webViewLink") or f"https://drive.google.com/file/d/{response['id']}/view"
        return Uploaded(response["id"], url)
