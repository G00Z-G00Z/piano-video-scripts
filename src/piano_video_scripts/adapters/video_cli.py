"""Call the separately installed `piano-video` command."""

import shutil
import subprocess
from pathlib import Path

from piano_video_scripts.domain.errors import ConfigError
from piano_video_scripts.domain.recordings import AUDIO_SUFFIXES

COMMAND = "piano-video"
INSTALL = (
    "falta la CLI de video. Instálala con:\n"
    '  uv tool install "git+https://github.com/G00Z-G00Z/piano-video-pipeline@v0.4.0#subdirectory=launcher" '
    "&& piano-video setup"
)


def _sets_audio(extra: list[str]) -> bool:
    for position, argument in enumerate(extra):
        if argument == "--audio" or argument.startswith("--audio="):
            return True
        value = extra[position + 1] if argument == "--set" and position + 1 < len(extra) else argument
        if value.removeprefix("--set=").startswith(("audio.source", "audio.file")):
            return True
    return False


def arguments(piece: Path, config: Path, output: Path, preview: float | None, extra: list[str]) -> list[str]:
    """The piano-video call; the user's arguments go last so they win."""
    command = [COMMAND, "render" if preview is None else "preview", str(piece)]
    if preview is not None:
        command += ["--at", f"{preview:g}"]
    command += ["--config", str(config), "--output", str(output)]
    if not _sets_audio(extra):
        recording = next((p for p in (piece / f"recording{s}" for s in AUDIO_SUFFIXES) if p.is_file()), None)
        if recording:
            command += ["--audio", str(recording)]
    return [*command, *extra]


def run(command: list[str]) -> int:
    if not (executable := shutil.which(command[0])):
        raise ConfigError(INSTALL)
    with subprocess.Popen([executable, *command[1:]]) as process:
        try:
            return process.wait()
        except KeyboardInterrupt:
            process.wait()  # it got the signal too; let it stop its container
            raise
