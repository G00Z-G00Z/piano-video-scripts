"""Bring the recording of a piece from Drive."""

import hashlib
from collections.abc import Callable
from pathlib import Path

from piano_video_scripts.application.ports import DriveStore
from piano_video_scripts.domain.recordings import AUDIO_SUFFIXES, match_folder, pick_recording, suffix


def _md5(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "md5").hexdigest()


def fetch_recording(
    drive: DriveStore,
    root: str,
    name: str,
    piece: Path,
    log: Callable[[str], None] = print,
    warn: Callable[[str], None] = print,
) -> None:
    """Download recording.mid and recording.<ext> into `piece`, skipping what did not change."""
    folder = match_folder(drive.folders(root), name)
    midi, audio = pick_recording(drive.files(folder.id))
    wanted = {"recording.mid": midi}
    if audio:
        wanted[f"recording{suffix(audio.name)}"] = audio
    else:
        warn("la carpeta de Drive no tiene audio; solo se baja el MIDI")
    for target_name, file in wanted.items():
        target = piece / target_name
        if file.md5 and target.is_file() and _md5(target) == file.md5:
            log(f"{target}: sin cambios")
            continue
        log(f"bajando {file.name} -> {target}")
        drive.download(file, target)
    for kind in AUDIO_SUFFIXES:
        other = piece / f"recording{kind}"
        if other.is_file() and other.name not in wanted:
            warn(f"{other} no viene de esta descarga; bórralo si es viejo, porque render podría usarlo")
