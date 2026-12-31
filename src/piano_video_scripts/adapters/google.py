"""The Google permission shared by Drive and YouTube, and its errors.

Google's libraries are imported inside the functions, so a dry run never loads them.
"""

import json
import os
from collections.abc import Callable
from pathlib import Path

from piano_video_scripts.domain.errors import ScriptsError

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly",  # read the recordings
    "https://www.googleapis.com/auth/drive.file",  # write only what this app creates
    "https://www.googleapis.com/auth/youtube",  # upload and add to playlists (it could also edit and delete)
]
CLIENT_SECRET = "client_secret.json"
TOKEN = "google-token.json"
RETRIES = 5

AUTH_AGAIN = "vuelve a autorizar: uv run piano-scripts auth"
_HINTS = {
    "quotaExceeded": "se acabó la cuota diaria del proyecto; se renueva a medianoche, hora del Pacífico",
    "uploadLimitExceeded": "el canal llegó a su límite de subidas; intenta mañana",
    "youtubeSignupRequired": "la cuenta autorizada no tiene canal de YouTube; " + AUTH_AGAIN,
    "accessNotConfigured": "activa YouTube Data API v3 y Google Drive API en tu proyecto (docs/google.md)",
    "insufficientPermissions": "faltan permisos; " + AUTH_AGAIN,
    "authError": AUTH_AGAIN,
}


def authorize(secrets: Path) -> Path:
    """Ask the user for permission in their browser and save the token."""
    from google_auth_oauthlib.flow import InstalledAppFlow

    client = secrets / CLIENT_SECRET
    if not client.is_file():
        raise ScriptsError(f"falta {client}: descárgalo de Google Cloud (docs/google.md)")
    try:
        if "installed" not in json.loads(client.read_text(encoding="utf-8")):
            raise ScriptsError(f'{client} no es de un cliente OAuth tipo "Desktop app"')
        flow = InstalledAppFlow.from_client_secrets_file(str(client), SCOPES)
        credentials = flow.run_local_server(
            port=0,
            authorization_prompt_message="Si no se abre el navegador, visita:\n\n{url}\n",
            success_message="Ya puedes cerrar esta pestaña. El resultado está en la terminal.",
            prompt="consent select_account",
        )
    except ScriptsError:
        raise
    except Exception as error:  # oauthlib raises many unrelated types; all mean "not authorized"
        raise ScriptsError(f"no se pudo autorizar (acepta todos los permisos): {error or type(error).__name__}") from None
    token = secrets / TOKEN
    descriptor = os.open(token, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        os.fchmod(descriptor, 0o600)
        handle.write(credentials.to_json())
    return token


def credentials(secrets: Path):
    from google.auth.exceptions import GoogleAuthError
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    token = secrets / TOKEN
    if not token.is_file():
        raise ScriptsError(f"falta {token}; autoriza con: uv run piano-scripts auth")
    try:
        granted = json.loads(token.read_text(encoding="utf-8")).get("scopes") or []
        if set(SCOPES) - set(granted):
            raise ScriptsError(f"al permiso guardado le faltan alcances; {AUTH_AGAIN}")
        result = Credentials.from_authorized_user_file(str(token), SCOPES)
        if not result.valid:
            result.refresh(Request())
    except (ValueError, AttributeError, OSError) as error:
        raise ScriptsError(f"no se pudo leer {token} ({error}); {AUTH_AGAIN}") from None
    except GoogleAuthError as error:
        if "invalid_grant" in str(error):
            raise ScriptsError(f"el permiso caducó o fue revocado; {AUTH_AGAIN}") from None
        raise ScriptsError(f"no se pudo renovar el acceso: {error}") from None
    return result


def service(api: str, version: str, secrets: Path):
    from googleapiclient.discovery import build

    return build(api, version, credentials=credentials(secrets), cache_discovery=False)


def explain(content: bytes, status: int, source: str) -> str:
    """Google's reason for an error response, with what to do when it is known."""
    try:
        error = json.loads(content)["error"]
        details = (error.get("errors") or [{}])[0]
        reason = details.get("reason", "")
        message = details.get("message") or error.get("message", "")
    except (ValueError, KeyError, TypeError, AttributeError):
        reason, message = "", content.decode(errors="replace")[:300]
    text = f"{source} respondió {status} {reason}: {message}".replace("  ", " ")
    return f"{text}\n{_HINTS[reason]}" if reason in _HINTS else text


def call(send: Callable, source: str, failure: type[ScriptsError], network_advice: str = ""):
    """Run a request, turning everything Google's libraries raise into `failure`."""
    from google.auth.exceptions import GoogleAuthError
    from googleapiclient.errors import Error, HttpError
    from httplib2 import HttpLib2Error

    try:
        return send()
    except HttpError as error:
        raise failure(explain(error.content, error.resp.status, source)) from None
    except (Error, GoogleAuthError, HttpLib2Error, OSError) as error:
        advice = f"; {network_advice}" if network_advice else ""
        raise failure(f"falló la conexión con {source}: {error}{advice}") from None
