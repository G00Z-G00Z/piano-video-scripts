"""Which Drive folder and files belong to a piece."""

import re
import unicodedata
from dataclasses import dataclass

from piano_video_scripts.domain.errors import DriveError

MIDI_SUFFIXES = (".mid", ".midi")
AUDIO_SUFFIXES = (".wav", ".flac", ".mp3", ".m4a")  # best first


@dataclass(frozen=True)
class DriveFile:
    id: str
    name: str
    md5: str | None = None


def normalize(name: str) -> str:
    """Case, spaces, hyphens and underscores do not tell two names apart."""
    return re.sub(r"[\s_-]+", "", unicodedata.normalize("NFC", name)).casefold()


def suffix(name: str) -> str:
    return "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""


def _names(files: list[DriveFile]) -> str:
    return ", ".join(sorted(file.name for file in files)) or "ninguna"


def match_folder(folders: list[DriveFile], name: str) -> DriveFile:
    matches = [folder for folder in folders if normalize(folder.name) == normalize(name)]
    if not matches:
        raise DriveError(f"no hay una subcarpeta para {name!r} en Drive; hay: {_names(folders)} (usa --name)")
    if len(matches) > 1:
        raise DriveError(f"hay varias subcarpetas que coinciden con {name!r}: {_names(matches)}")
    return matches[0]


def pick_recording(files: list[DriveFile]) -> tuple[DriveFile, DriveFile | None]:
    """The MIDI and the best audio (None if there is no audio)."""
    midis = [file for file in files if suffix(file.name) in MIDI_SUFFIXES]
    if len(midis) != 1:
        found = f"hay varias: {_names(midis)}" if midis else f"no hay ninguna; archivos: {_names(files)}"
        raise DriveError(f"la carpeta de Drive debe tener una grabación MIDI y {found}")
    for kind in AUDIO_SUFFIXES:
        audios = [file for file in files if suffix(file.name) == kind]
        if len(audios) > 1:
            raise DriveError(f"hay varios audios {kind} en la carpeta de Drive: {_names(audios)}")
        if audios:
            return midis[0], audios[0]
    return midis[0], None
