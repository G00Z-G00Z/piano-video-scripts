"""fetch, render and background."""

import hashlib
import tomllib
from pathlib import Path

import pytest
from PIL import Image

from piano_video_scripts.adapters import video_cli
from piano_video_scripts.adapters.drive import Drive
from piano_video_scripts.cli import main
from piano_video_scripts.domain.recordings import DriveFile


def md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


class FakeDrive:
    def __init__(self, folders: dict[str, dict[str, bytes]]):
        self.tree, self.downloads = folders, []

    def folders(self, parent):
        assert parent == "root-id"
        return [DriveFile(name, name) for name in self.tree]

    def files(self, parent):
        return [DriveFile(f"{parent}/{name}", name, md5(data)) for name, data in self.tree[parent].items()]

    def download(self, file, target):
        folder, name = file.id.split("/")
        self.downloads.append(target.name)
        target.write_bytes(self.tree[folder][name])


@pytest.fixture
def repo(tmp_path, monkeypatch):
    (tmp_path / "pieces" / "mi-vals").mkdir(parents=True)
    (tmp_path / "config").mkdir()
    monkeypatch.chdir(tmp_path)
    return tmp_path / "pieces" / "mi-vals"


def use(monkeypatch, drive):
    monkeypatch.setattr(Drive, "connect", lambda _: drive)
    return drive


def test_fetch_takes_the_midi_and_the_best_audio_once(repo, monkeypatch):
    Path("config/local.toml").write_text('recordings_folder = "https://drive.google.com/drive/folders/root-id"')
    files = {"take.MIDI": b"m", "a.mp3": b"3", "a.wav": b"w", "notes.txt": b"n"}
    drive = use(monkeypatch, FakeDrive({"Mi Vals": files, "other": {}}))
    assert main(["fetch", "mi-vals"]) == 0
    assert (repo / "recording.mid").read_bytes() == b"m" and (repo / "recording.wav").read_bytes() == b"w"
    assert main(["fetch", "mi-vals"]) == 0
    assert drive.downloads == ["recording.mid", "recording.wav"]
    files["take.MIDI"] = b"new"
    assert main(["fetch", "mi-vals"]) == 0
    assert drive.downloads[2:] == ["recording.mid"]


@pytest.mark.parametrize(
    "folders, message",
    [
        ({"x": {}}, "hay: x"),
        ({"mi_vals": {"a.mid": b"", "b.mid": b""}}, "a.mid, b.mid"),
        ({"mi vals": {"a.mp3": b""}}, "ninguna"),
        ({"mi vals": {}, "MiVals": {}}, "varias subcarpetas"),
    ],
)
def test_fetch_names_what_is_wrong(repo, monkeypatch, capsys, folders, message):
    use(monkeypatch, FakeDrive(folders))
    assert main(["fetch", "mi-vals", "--folder", "root-id"]) == 1
    assert message in capsys.readouterr().err


def test_fetch_name_override(repo, monkeypatch):
    use(monkeypatch, FakeDrive({"L'Arabesque": {"a.mid": b"m"}}))
    assert main(["fetch", "mi-vals", "--folder", "root-id", "--name", "l'arabesque"]) == 0
    # remembered for the next time
    assert tomllib.loads((repo / "drive.toml").read_text()) == {"folder": "l'arabesque"}
    assert main(["fetch", "mi-vals", "--folder", "root-id"]) == 0


def test_the_example_placeholder_is_not_a_folder(repo, capsys):
    Path("config/local.toml").write_text('recordings_folder = "ID-DE-TU-CARPETA-DE-GRABACIONES"')
    assert main(["fetch", "mi-vals"]) == 2
    assert "--folder" in capsys.readouterr().err


@pytest.fixture
def calls(repo, monkeypatch):
    """A fake piano-video on PATH that records its arguments."""
    bin_dir = repo.parent.parent / "bin"
    bin_dir.mkdir()
    record = bin_dir / "args"
    script = bin_dir / "piano-video"
    script.write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > "{record}"\nexit 1\n')
    script.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir))
    return lambda: record.read_text().splitlines()


def test_render_passes_config_recording_and_extra_arguments(repo, calls):
    (repo / "recording.mp3").touch()
    (repo / "recording.wav").touch()
    assert main(["render", "mi-vals", "--speed", "0.4", "--title=X", "--json"]) == 1  # piano-video's code
    assert calls() == [
        "render", "pieces/mi-vals", "--config", "config/channel.toml", "--output", "output/mi-vals",
        "--audio", "pieces/mi-vals/recording.wav", "--speed", "0.4", "--title=X", "--json",
    ]


@pytest.mark.parametrize("extra", [["--audio", "synth"], ["--audio=synth"], ["--set", "audio.source=synth"]])
def test_render_leaves_the_users_audio(repo, calls, extra):
    (repo / "recording.wav").touch()
    main(["render", "mi-vals", "--preview", "20", *extra])
    assert calls()[:4] == ["preview", "pieces/mi-vals", "--at", "20"]
    assert "pieces/mi-vals/recording.wav" not in calls()


def test_without_piano_video_it_says_how_to_install(repo, monkeypatch, capsys):
    monkeypatch.setattr(video_cli.shutil, "which", lambda _: None)
    assert main(["render", "mi-vals"]) == 2
    assert "uv tool install" in capsys.readouterr().err


def test_only_render_takes_unknown_arguments(repo):
    with pytest.raises(SystemExit):
        main(["background", "mi-vals", "--colors", "red,blue", "--speed", "1"])


def test_background(repo, capsys):
    assert main(["background", "mi-vals", "--colors", "#000000,#ffffff"]) == 0
    image = Image.open(repo / "background.png")
    assert image.size == (1920, 1080)
    assert image.getpixel((0, 0))[0] < 5 and image.getpixel((0, 1079))[0] > 250
    line = capsys.readouterr().out.split("\n\n", 1)[1]
    assert tomllib.loads(line) == {"style": {"background": "background.png"}}
    assert main(["background", "mi-vals", "--colors", "nope"]) == 2
