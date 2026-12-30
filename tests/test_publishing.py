import io
import json
from pathlib import Path

import pytest

from piano_video_scripts.adapters import youtube
from piano_video_scripts.adapters.state import UploadLog
from piano_video_scripts.adapters.toml_config import load_piece
from piano_video_scripts.application.ports import Uploaded
from piano_video_scripts.application.publish import PublishVideo
from piano_video_scripts.cli import main
from piano_video_scripts.domain.errors import ConfigError, PublishError
from piano_video_scripts.domain.publishing import PublishSettings, build_metadata, tags_length

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = ROOT / "config" / "etl.toml"


def make_piece(directory: Path, publish: str = "") -> Path:
    (directory / "piece.toml").write_text('[piece]\ntitle = "T"\ncomposer = "C"\n', encoding="utf-8")
    (directory / "publish.toml").write_text(publish, encoding="utf-8")
    return directory


def metadata(pianist: str = "P", **settings):
    return build_metadata(PublishSettings(**settings), "T", "C", pianist)


def test_templates_are_filled_and_privacy_is_public_by_default():
    result = metadata(tags=("piano", "{composer}", "C"))
    assert (result.title, result.privacy) == ("T — C", "public")
    assert "Al piano: P." in result.description
    assert result.tags == ("piano", "C")


def test_without_pianist_their_lines_are_dropped():
    result = metadata("", tags=("{pianist}", "piano"))
    assert result.description == "T, de C." and result.tags == ("piano",)


@pytest.mark.parametrize(
    "settings, message",
    [
        ({"title": "x" * 101}, "título"),
        ({"title": "a < b"}, "< ni >"),
        ({"description": "é" * 2501}, "5000 bytes"),
        ({"tags": ("x" * 501,)}, "etiquetas"),
    ],
)
def test_youtube_limits(settings, message):
    with pytest.raises(ConfigError, match=message):
        metadata(**settings)


def test_tags_count_separators_and_quotes():
    assert tags_length(("ab", "c d")) == 2 + 1 + 5


def test_the_example_piece_has_valid_metadata():
    piece = load_piece(ROOT / "pieces" / "example", DEFAULTS)
    result = build_metadata(piece.publish, piece.title, piece.composer, piece.pianist)
    assert result.title == "Gymnopédie No. 1 — Erik Satie"
    assert result.language == "es" and result.made_for_kids is False
    assert result.privacy == "public" and "Interpretación" not in result.description


@pytest.mark.parametrize(
    "extra, message",
    [
        ('title = "{opus}"', "opus"),
        ('title = "{title.upper}"', "no existe"),
        ('description = "{title"', "llaves"),
        ('privacy = "secret"', "privacy debe"),
        ('tags = "piano"', "tags debe"),
        ("made_for_kids = 1", "made_for_kids"),
        ('thumbnail = "nope.png"', "nope.png"),
        ('thumbnail = "a.gif"', ".jpg o .png"),
        ('privcy = "public"', "clave desconocida privcy"),
        ('pianist = "P"', "clave desconocida pianist"),
    ],
)
def test_wrong_publish_settings(tmp_path, extra, message):
    with pytest.raises(ConfigError, match=message.replace(".", r"\.")):
        load_piece(make_piece(tmp_path, f"{extra}\n"), DEFAULTS)


@pytest.mark.parametrize("piece", ["", '[piece]\ntitle = "T"\n', 'piece = "T"\n'])
def test_title_and_composer_are_required(tmp_path, piece):
    (tmp_path / "piece.toml").write_text(piece, encoding="utf-8")
    with pytest.raises(ConfigError, match="piece\\."):
        load_piece(tmp_path, DEFAULTS)


def test_the_piece_overrides_the_channel_and_the_command_line_both(tmp_path):
    config = tmp_path / "etl.toml"
    config.write_text('pianist = "P"\nprivacy = "unlisted"\ncategory = "1"\n', encoding="utf-8")
    piece = load_piece(make_piece(tmp_path, 'privacy = "public"\n'), config)
    assert (piece.pianist, piece.publish.privacy, piece.publish.category) == ("P", "public", "1")
    assert load_piece(tmp_path, config, {"privacy": "private"}).publish.privacy == "private"


def test_thumbnail_is_relative_to_the_piece(tmp_path):
    (tmp_path / "t.png").write_bytes(b"x")
    piece = load_piece(make_piece(tmp_path, 'thumbnail = "t.png"\n'), DEFAULTS)
    assert piece.publish.thumbnail == tmp_path / "t.png"


class Fake:
    def __init__(self, privacy=None, thumbnail_error=False):
        self.uploads, self.thumbnails, self.privacy, self.thumbnail_error = [], [], privacy, thumbnail_error

    def upload(self, video, metadata):
        self.uploads.append(video)
        return Uploaded(f"id{len(self.uploads)}", self.privacy or metadata.privacy)

    def set_thumbnail(self, video_id, image):
        if self.thumbnail_error:
            raise PublishError("403")
        self.thumbnails.append((video_id, image))


def publisher(tmp_path, fake, warnings):
    log = UploadLog(tmp_path / "out" / "youtube.json")
    return PublishVideo(lambda: fake, log, lambda *_: None, lambda _: None, warnings.append)


def test_a_video_is_uploaded_once_unless_asked(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    fake, warnings = Fake(), []
    publish = publisher(tmp_path, fake, warnings)
    assert publish(video, metadata()) == "https://youtu.be/id1"
    with pytest.raises(PublishError, match="youtu.be/id1"):
        publish(video, metadata())
    publish(video, metadata(), again=True)
    video.write_bytes(b"two")
    publish(video, metadata())
    assert len(fake.uploads) == 3 and "youtu.be/id2" in warnings[0]
    entries = json.loads((tmp_path / "out" / "youtube.json").read_text())["uploads"]
    assert [entry["video_id"] for entry in entries] == ["id1", "id2", "id3"]
    assert entries[0]["privacy"] == "public" and len(entries[0]["sha256"]) == 64


def test_a_failed_thumbnail_keeps_the_record_and_privacy_changes_are_told(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    warnings = []
    publisher(tmp_path, Fake("private", thumbnail_error=True), warnings)(
        video, metadata(privacy="public"), tmp_path / "t.png"
    )
    assert "se pidió public" in warnings[0] and "miniatura" in warnings[1]
    assert UploadLog(tmp_path / "out" / "youtube.json").entries()[0]["video_id"] == "id1"


def test_no_credentials_are_touched_without_a_video(tmp_path):
    def connect():
        raise AssertionError("connected")

    with pytest.raises(PublishError, match="--video"):
        PublishVideo(connect, UploadLog(tmp_path / "y.json"), lambda *_: None)(tmp_path / "no.mp4", metadata())


def test_dry_run_needs_nothing(tmp_path, capsys):
    args = ["--config", str(DEFAULTS), "publish", str(make_piece(tmp_path)), "--video", str(tmp_path / "no.mp4")]
    assert main([*args, "--dry-run", "--privacy", "unlisted", "--secrets", str(tmp_path / "none")]) == 0
    out = capsys.readouterr().out
    assert '"privacy": "unlisted"' in out and "todavía no existe" in out


@pytest.mark.parametrize("command, message", [("publish", "youtube-token.json"), ("auth", "client_secret.json")])
def test_missing_credentials_are_explained(tmp_path, capsys, monkeypatch, command, message):
    monkeypatch.delenv("PIANO_SCRIPTS_CONTAINER", raising=False)
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    extra = [str(make_piece(tmp_path)), "--video", str(video), "--output", str(tmp_path / "out")]
    args = ["--config", str(DEFAULTS), command, *(extra if command == "publish" else [])]
    extra_flags = ["--yes"] if command == "publish" else []
    assert main([*args, *extra_flags, "--secrets", str(tmp_path)]) == 1
    assert message in capsys.readouterr().err


class Terminal(io.StringIO):
    def isatty(self):
        return True


def run_publish(tmp_path, monkeypatch, stdin, *flags):
    """Run `publish` with a fake YouTube; return the exit code and the fakes it built."""
    monkeypatch.delenv("PIANO_SCRIPTS_CONTAINER", raising=False)
    built = []
    monkeypatch.setattr(youtube.YouTube, "connect", lambda _: built.append(Fake()) or built[-1])
    monkeypatch.setattr("sys.stdin", stdin)
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    args = ["--config", str(DEFAULTS), "publish", str(make_piece(tmp_path)), "--video", str(video)]
    return main([*args, "--output", str(tmp_path / "out"), *flags]), built


@pytest.mark.parametrize("answer", ["s", "S", "si", "SI", "sí", "SÍ"])
def test_yes_uploads(tmp_path, monkeypatch, capsys, answer):
    code, built = run_publish(tmp_path, monkeypatch, Terminal(f"{answer}\n"))
    assert code == 0 and len(built[0].uploads) == 1
    out = capsys.readouterr().out
    for shown in ("v.mp4", "título: T — C", "T, de C.", "etiquetas: piano", "privacidad: public", "[s/N]"):
        assert shown in out


@pytest.mark.parametrize("answer", ["\n", "n\n", "no\n", "yes\n", "sip\n"])
def test_declining_never_builds_the_uploader(tmp_path, monkeypatch, capsys, answer):
    code, built = run_publish(tmp_path, monkeypatch, Terminal(answer))
    assert code == 1 and not built and not (tmp_path / "out").exists()
    assert "no se subió nada" in capsys.readouterr().err


@pytest.mark.parametrize("stdin", [io.StringIO("s\n"), Terminal(""), None])
def test_without_a_terminal_or_an_answer_yes_is_needed(tmp_path, monkeypatch, capsys, stdin):
    code, built = run_publish(tmp_path, monkeypatch, stdin)
    assert code == 1 and not built
    assert "--yes" in capsys.readouterr().err


def test_ctrl_c_does_not_upload(tmp_path, monkeypatch, capsys):
    def interrupt(_):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", interrupt)
    code, built = run_publish(tmp_path, monkeypatch, Terminal())
    assert code == 1 and not built
    assert "--yes" in capsys.readouterr().err


def test_the_yes_flag_does_not_ask(tmp_path, monkeypatch, capsys):
    code, built = run_publish(tmp_path, monkeypatch, io.StringIO(), "--yes")
    assert code == 0 and len(built[0].uploads) == 1
    assert "[s/N]" not in capsys.readouterr().out
