import io
import json
from pathlib import Path

import pytest

from piano_video_scripts.adapters.drive import Drive
from piano_video_scripts.adapters.state import UploadLog
from piano_video_scripts.adapters.toml_config import load_piece, pianist
from piano_video_scripts.adapters.youtube import YouTube
from piano_video_scripts.application.ports import Uploaded
from piano_video_scripts.application.publish import PublishVideo, ToDrive, ToYouTube
from piano_video_scripts.cli import main
from piano_video_scripts.domain.errors import ConfigError, PublishError
from piano_video_scripts.domain.publishing import PublishSettings, build_metadata, tags_length

ROOT = Path(__file__).resolve().parent.parent
DEFAULTS = ROOT / "config" / "publish.toml"


@pytest.fixture(autouse=True)
def repo_root(monkeypatch):
    monkeypatch.chdir(ROOT)


def make_piece(directory: Path, publish: str = "") -> Path:
    (directory / "piece.toml").write_text('[piece]\ntitle = "T"\ncomposer = "C"\n', encoding="utf-8")
    (directory / "publish.toml").write_text(publish, encoding="utf-8")
    return directory


def metadata(who: str = "P", **settings):
    return build_metadata(PublishSettings(**settings), "T", "C", who)


class FakeYouTube:
    def __init__(self, privacy=None, thumbnail_error=False):
        self.uploads, self.thumbnails, self.privacy, self.thumbnail_error = [], [], privacy, thumbnail_error
        self.listed, self.playlist_error = [], False

    def find_playlist(self, title):
        if title not in ("Clásicos", "Mi camino en el piano"):
            raise PublishError("no hay una lista")
        return "PL1"

    def add_to_playlist(self, playlist_id, video_id):
        if self.playlist_error:
            raise PublishError("403")
        self.listed.append((playlist_id, video_id))

    def upload(self, video, metadata):
        self.uploads.append(video)
        identifier = f"id{len(self.uploads)}"
        return Uploaded(identifier, f"https://youtu.be/{identifier}", self.privacy or metadata.privacy)

    def set_thumbnail(self, video_id, image):
        if self.thumbnail_error:
            raise PublishError("403")
        self.thumbnails.append((video_id, image))


class FakeDrive:
    def __init__(self):
        self.uploads = []

    def own_folder(self, name):
        return f"folder:{name}"

    def upload(self, video, name, folder):
        self.uploads.append((name, folder))
        return Uploaded(f"d{len(self.uploads)}", f"https://drive.test/d{len(self.uploads)}")


def test_templates_are_filled_and_privacy_is_private_by_default():
    result = metadata(tags=("piano", "{composer}", "C"))
    assert (result.title, result.privacy) == ("T — C", "private")
    assert "Al piano: P." in result.description
    assert result.tags == ("piano", "C")


def test_without_pianist_their_lines_are_dropped():
    result = metadata("", tags=("{pianist}", "piano"))
    assert result.description == "T, de C." and result.tags == ("piano",)


@pytest.mark.parametrize(
    "settings", [{"title": "x" * 101}, {"description": "a<b"}, {"tags": ("x" * 501,)}]
)
def test_youtube_limits(settings):
    with pytest.raises(ConfigError):
        metadata(**settings)


def test_tags_with_spaces_count_quotes():
    assert tags_length(("a b", "c")) == 7


def test_the_repo_settings_and_piece_are_valid():
    assert pianist(ROOT / "config" / "channel.toml") == "Eduardo Gómez"
    piece = load_piece(ROOT / "pieces" / "arabesque", DEFAULTS)
    assert (piece.title, piece.publish.privacy) == ("Arabesque", "public")
    assert piece.publish.playlist == "Mi camino en el piano"
    build_metadata(piece.publish, piece.title, piece.composer, "Eduardo Gómez")


@pytest.mark.parametrize("content", ['privacidad = "public"', 'privacy = "open"', 'title = "{nope}"'])
def test_bad_settings_are_named(tmp_path, content):
    with pytest.raises(ConfigError):
        load_piece(make_piece(tmp_path, content), DEFAULTS)


def test_a_piece_changes_only_the_keys_it_names(tmp_path):
    defaults = tmp_path / "defaults.toml"
    defaults.write_text('privacy = "unlisted"\nplaylist = "Canal"\ntags = ["a"]\n', encoding="utf-8")
    piece = make_piece(tmp_path, 'tags = ["b"]\n')
    merged = load_piece(piece, defaults).publish
    assert (merged.privacy, merged.playlist, merged.tags) == ("unlisted", "Canal", ("b",))
    (piece / "publish.toml").unlink()
    assert load_piece(piece, defaults).publish.tags == ("a",)


def test_environment_variables_are_not_settings(tmp_path, monkeypatch):
    monkeypatch.setenv("PRIVACY", "unlisted")
    monkeypatch.setenv("title", "from the environment")
    piece = load_piece(make_piece(tmp_path), DEFAULTS)
    assert (piece.publish.privacy, piece.publish.title) == ("public", "{title} — {composer}")


@pytest.mark.parametrize("content", ['made_for_kids = "no"', "category = 10", 'tags = "piano"', "title = ["])
def test_wrong_types_and_broken_toml_are_config_errors(tmp_path, content):
    with pytest.raises(ConfigError):
        load_piece(make_piece(tmp_path, content), DEFAULTS)


def test_thumbnail_is_relative_to_the_piece(tmp_path):
    (tmp_path / "t.png").write_bytes(b"x")
    piece = load_piece(make_piece(tmp_path, 'thumbnail = "t.png"\n'), DEFAULTS)
    assert piece.publish.thumbnail == tmp_path / "t.png"


def test_a_video_is_uploaded_once_per_destination(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    youtube, drive, warnings = FakeYouTube(), FakeDrive(), []
    publish = PublishVideo(UploadLog(tmp_path / "out" / "uploads.json"), lambda *_: None, lambda _: None, warnings.append)
    to_youtube = ToYouTube(lambda: youtube, metadata(), log=lambda _: None, warn=warnings.append)
    to_drive = ToDrive(lambda: drive, "videos", "v.mp4", log=lambda _: None)
    assert publish(video, to_youtube) == "https://youtu.be/id1"
    with pytest.raises(PublishError, match="youtu.be/id1"):
        publish(video, to_youtube)
    assert publish(video, to_drive) == "https://drive.test/d1"
    with pytest.raises(PublishError, match="drive.test/d1"):
        publish(video, to_drive)
    publish(video, to_youtube, again=True)
    video.write_bytes(b"two")
    publish(video, to_youtube)
    assert len(youtube.uploads) == 3 and drive.uploads == [("v.mp4", "folder:videos")]
    assert "youtu.be/id2" in warnings[0]
    entries = json.loads((tmp_path / "out" / "uploads.json").read_text())["uploads"]
    assert [entry["destination"] for entry in entries] == ["youtube", "drive", "youtube", "youtube"]
    assert entries[0]["privacy"] == "private" and len(entries[0]["sha256"]) == 64


def test_the_thumbnail_next_to_the_video_is_the_default(tmp_path):
    default = tmp_path / "v.jpg"
    default.write_bytes(b"x")
    piece = make_piece(tmp_path)
    assert load_piece(piece, DEFAULTS, thumbnail=default).publish.thumbnail == default
    make_piece(tmp_path, 'thumbnail = ""\n')
    assert load_piece(piece, DEFAULTS, thumbnail=default).publish.thumbnail is None
    (tmp_path / "own.png").write_bytes(b"x")
    make_piece(tmp_path, 'thumbnail = "own.png"\n')
    assert load_piece(piece, DEFAULTS, thumbnail=default).publish.thumbnail == tmp_path / "own.png"


def test_a_piece_overrides_or_removes_the_channel_playlist(tmp_path):
    defaults = tmp_path / "defaults.toml"
    defaults.write_text('playlist = "Canal"\n', encoding="utf-8")
    assert load_piece(make_piece(tmp_path), defaults).publish.playlist == "Canal"
    assert load_piece(make_piece(tmp_path, 'playlist = "Otra"'), defaults).publish.playlist == "Otra"
    assert load_piece(make_piece(tmp_path, 'playlist = ""'), defaults).publish.playlist is None


def test_the_video_goes_to_the_playlist_and_a_wrong_name_uploads_nothing(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    fake, warnings = FakeYouTube(), []
    log = UploadLog(tmp_path / "uploads.json")
    publish = PublishVideo(log, lambda *_: None, lambda _: None, warnings.append)

    def to(playlist):
        return ToYouTube(lambda: fake, metadata(), None, playlist, lambda _: None, warnings.append)

    with pytest.raises(PublishError, match="no hay"):
        publish(video, to("Otra"))
    assert not fake.uploads and not log.entries()
    publish(video, to("Clásicos"))
    assert fake.listed == [("PL1", "id1")] and not warnings
    fake.playlist_error = True
    publish(video, to("Clásicos"), again=True)
    assert "no entró a la lista" in warnings[0] and len(log.entries()) == 2


def test_a_failed_thumbnail_keeps_the_record_and_privacy_changes_are_told(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    warnings = []
    fake = FakeYouTube("private", thumbnail_error=True)
    log = UploadLog(tmp_path / "uploads.json")
    PublishVideo(log, lambda *_: None, lambda _: None, warnings.append)(
        video, ToYouTube(lambda: fake, metadata(privacy="public"), tmp_path / "t.png", None, lambda _: None, warnings.append)
    )
    assert "se pidió public" in warnings[0] and "miniatura" in warnings[1]
    assert log.entries()[0]["id"] == "id1"


class Terminal(io.StringIO):
    def isatty(self):
        return True


def run_upload(tmp_path, monkeypatch, stdin, *flags):
    """Run `upload` with fakes; return the exit code and the fakes it built."""
    built = []
    monkeypatch.setattr(YouTube, "connect", lambda _: built.append(FakeYouTube()) or built[-1])
    monkeypatch.setattr(Drive, "connect", lambda _: built.append(FakeDrive()) or built[-1])
    monkeypatch.setattr("sys.stdin", stdin)
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    args = ["upload", str(make_piece(tmp_path)), "--video", str(video), "--output", str(tmp_path / "out")]
    return main([*args, *flags]), built


@pytest.mark.parametrize("answer", ["s", "S", "si", "SI", "sí", "SÍ"])
def test_yes_uploads_to_drive_by_default(tmp_path, monkeypatch, capsys, answer):
    code, built = run_upload(tmp_path, monkeypatch, Terminal(f"{answer}\n"))
    assert code == 0 and built[0].uploads[0][1] == "folder:piano-videos"
    out = capsys.readouterr().out
    for shown in ("v.mp4", "Google Drive", "[s/N]"):
        assert shown in out


def test_youtube_shows_what_it_sends(tmp_path, monkeypatch, capsys):
    code, built = run_upload(tmp_path, monkeypatch, Terminal("s\n"), "--to", "youtube")
    assert code == 0 and isinstance(built[0], FakeYouTube)
    out = capsys.readouterr().out
    for shown in ("título: T — C", "Eduardo Gómez", "etiquetas: piano", "privacidad: public", "lista de reproducción: Mi camino"):
        assert shown in out


@pytest.mark.parametrize("to", ["drive", "youtube"])
@pytest.mark.parametrize("answer", ["\n", "n\n", "no\n", "yes\n"])
def test_declining_never_connects(tmp_path, monkeypatch, capsys, to, answer):
    code, built = run_upload(tmp_path, monkeypatch, Terminal(answer), "--to", to)
    assert code == 1 and not built and not (tmp_path / "out").exists()
    assert "no se subió nada" in capsys.readouterr().err


@pytest.mark.parametrize("stdin", [io.StringIO("s\n"), Terminal(""), None])
def test_without_a_terminal_or_an_answer_yes_is_needed(tmp_path, monkeypatch, capsys, stdin):
    code, built = run_upload(tmp_path, monkeypatch, stdin)
    assert code == 1 and not built
    assert "--yes" in capsys.readouterr().err


def test_the_yes_flag_does_not_ask(tmp_path, monkeypatch, capsys):
    code, built = run_upload(tmp_path, monkeypatch, io.StringIO(), "--yes")
    assert code == 0 and len(built[0].uploads) == 1
    assert "[s/N]" not in capsys.readouterr().out


@pytest.mark.parametrize("answers, kept", [("s\ns\n", "https://youtu.be/id1"), ("s\nn\n", "https://youtu.be/old")])
def test_the_link_is_replaced_only_on_a_yes(tmp_path, monkeypatch, capsys, answers, kept):
    make_piece(tmp_path, '# mine\nyoutube_url = "https://youtu.be/old"\n')
    monkeypatch.setattr(YouTube, "connect", lambda _: FakeYouTube())
    monkeypatch.setattr("sys.stdin", Terminal(answers))
    (tmp_path / "v.mp4").write_bytes(b"one")
    args = ["upload", str(tmp_path), "--to", "youtube", "--video", str(tmp_path / "v.mp4")]
    assert main([*args, "--output", str(tmp_path / "out")]) == 0
    assert "ya tiene video: https://youtu.be/old" in capsys.readouterr().out
    text = (tmp_path / "publish.toml").read_text(encoding="utf-8")
    assert f'youtube_url = "{kept}"' in text and "# mine" in text


def test_the_first_upload_writes_the_link_and_the_piece_still_loads(tmp_path, monkeypatch):
    code, _ = run_upload(tmp_path, monkeypatch, io.StringIO(), "--to", "youtube", "--yes")
    assert code == 0
    assert 'youtube_url = "https://youtu.be/id1"' in (tmp_path / "publish.toml").read_text(encoding="utf-8")
    load_piece(tmp_path, DEFAULTS)


def test_dry_run_needs_nothing(capsys):
    assert main(["upload", "arabesque", "--to", "youtube", "--dry-run", "--privacy", "unlisted"]) == 0
    assert "privacidad: unlisted" in capsys.readouterr().out


def test_privacy_is_only_for_youtube(capsys):
    assert main(["upload", "arabesque", "--privacy", "public", "--dry-run"]) == 2


@pytest.mark.parametrize("command, message", [("upload", "google-token.json"), ("auth", "client_secret.json")])
def test_missing_credentials_are_explained(tmp_path, capsys, command, message):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"one")
    extra = [str(make_piece(tmp_path)), "--video", str(video), "--output", str(tmp_path / "out"), "--yes"]
    assert main([command, *(extra if command == "upload" else []), "--secrets", str(tmp_path)]) == 1
    assert message in capsys.readouterr().err
