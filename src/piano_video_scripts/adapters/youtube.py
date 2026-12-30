"""YouTube Data API through Google's libraries.

They are imported inside the functions, so a dry run never loads them.
"""

import json
import os
from collections.abc import Callable
from pathlib import Path

from piano_video_scripts.application.ports import Uploaded
from piano_video_scripts.domain.errors import PublishError
from piano_video_scripts.domain.publishing import VideoMetadata

# upload only: the token cannot read, edit or delete what is on the channel
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CLIENT_SECRET = "client_secret.json"
TOKEN = "youtube-token.json"
PORT = 8085
CHUNK = 8 * 1024 * 1024
RETRIES = 5

_AUTH_AGAIN = "vuelve a autorizar: docker compose run --rm --service-ports scripts auth"
_HINTS = {
    "quotaExceeded": "se acabó la cuota diaria del proyecto; se renueva a medianoche, hora del Pacífico",
    "uploadLimitExceeded": "el canal llegó a su límite de subidas; intenta mañana",
    "youtubeSignupRequired": "la cuenta autorizada no tiene canal de YouTube; " + _AUTH_AGAIN,
    "accessNotConfigured": "activa YouTube Data API v3 en tu proyecto de Google Cloud",
    "insufficientPermissions": _AUTH_AGAIN,
    "authError": _AUTH_AGAIN,
}


def authorize(secrets: Path, bind_all: bool) -> Path:
    """Ask the user for permission in their browser and save the token."""
    from google_auth_oauthlib.flow import InstalledAppFlow

    client = secrets / CLIENT_SECRET
    if not client.is_file():
        raise PublishError(f"falta {client}: descárgalo de Google Cloud (docs/youtube.md)")
    try:
        if "installed" not in json.loads(client.read_text(encoding="utf-8")):
            raise PublishError(f'{client} no es de un cliente OAuth tipo "Desktop app"')
        flow = InstalledAppFlow.from_client_secrets_file(str(client), SCOPES)
        credentials = flow.run_local_server(
            host="localhost",
            bind_addr="0.0.0.0" if bind_all else None,  # reachable through Docker's published port
            port=PORT,
            open_browser=False,
            authorization_prompt_message="Abre esta dirección en tu navegador y elige tu canal:\n\n{url}\n",
            success_message="Ya puedes cerrar esta pestaña. El resultado está en la terminal.",
            prompt="consent select_account",
        )
    except PublishError:
        raise
    except OSError as error:
        raise PublishError(f"no se pudo autorizar (puerto {PORT}; si está ocupado, espera un minuto): {error}") from None
    except Exception as error:  # oauthlib raises many unrelated types; all mean "not authorized"
        raise PublishError(f"no se pudo autorizar: {error or type(error).__name__}") from None
    token = secrets / TOKEN
    descriptor = os.open(token, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        os.fchmod(descriptor, 0o600)
        handle.write(credentials.to_json())
    return token


def _credentials(secrets: Path):
    from google.auth.exceptions import GoogleAuthError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    token = secrets / TOKEN
    if not token.is_file():
        raise PublishError(f"falta {token}; {_AUTH_AGAIN}")
    try:
        credentials = Credentials.from_authorized_user_file(str(token), SCOPES)
        if not credentials.valid:
            credentials.refresh(Request())
    except (ValueError, OSError) as error:
        raise PublishError(f"no se pudo leer {token} ({error}); {_AUTH_AGAIN}") from None
    except GoogleAuthError as error:
        if "invalid_grant" in str(error):
            raise PublishError(f"el permiso caducó o fue revocado; {_AUTH_AGAIN}") from None
        raise PublishError(f"no se pudo renovar el acceso: {error}") from None
    return credentials


def explain(content: bytes, status: int) -> str:
    """Google's reason for an error response, with what to do when it is known."""
    try:
        error = json.loads(content)["error"]
        details = (error.get("errors") or [{}])[0]
        reason = details.get("reason", "")
        message = details.get("message") or error.get("message", "")
    except (ValueError, KeyError, TypeError, AttributeError):
        reason, message = "", content.decode(errors="replace")[:300]
    text = f"YouTube respondió {status} {reason}: {message}".replace("  ", " ")
    return f"{text}\n{_HINTS[reason]}" if reason in _HINTS else text


class YouTube:
    def __init__(self, service, log: Callable[[str], None] = print):
        self.service, self.log = service, log

    @classmethod
    def connect(cls, secrets: Path, log: Callable[[str], None] = print) -> "YouTube":
        from googleapiclient.discovery import build

        return cls(build("youtube", "v3", credentials=_credentials(secrets), cache_discovery=False), log)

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
                progress, response = request.next_chunk(num_retries=RETRIES)
                if progress:
                    self.log(f"  {progress.progress():.0%}")
            return response

        response = self._call(send, "revisa YouTube Studio antes de repetir: el video pudo haber llegado")
        try:
            return Uploaded(response["id"], response.get("status", {}).get("privacyStatus", metadata.privacy))
        except (KeyError, TypeError, AttributeError):
            raise PublishError(f"respuesta inesperada de YouTube: {response}") from None

    def set_thumbnail(self, video_id: str, image: Path) -> None:
        from googleapiclient.http import MediaFileUpload

        def send():
            kind = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
            media = MediaFileUpload(str(image), mimetype=kind)
            self.service.thumbnails().set(videoId=video_id, media_body=media).execute(num_retries=RETRIES)

        self._call(send)

    def _call(self, send: Callable, network_advice: str = ""):
        from google.auth.exceptions import GoogleAuthError
        from googleapiclient.errors import Error, HttpError
        from httplib2 import HttpLib2Error

        try:
            return send()
        except HttpError as error:
            raise PublishError(explain(error.content, error.resp.status)) from None
        except (Error, GoogleAuthError, HttpLib2Error, OSError) as error:
            advice = f"; {network_advice}" if network_advice else ""
            raise PublishError(f"falló la conexión con YouTube: {error}{advice}") from None
