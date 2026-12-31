"""update and delete."""

import io
import json
from pathlib import Path

import pytest

from piano_video_scripts.adapters.youtube import YouTube
from piano_video_scripts.cli import main
from piano_video_scripts.domain.errors import ConfigError
from piano_video_scripts.domain.managing import plan_update, video_id
from piano_video_scripts.domain.publishing import PublishSettings, build_metadata

ID = "abcdefghijk"
VIDEO = {
    "snippet": {
        "title": "Viejo",
        "description": "d",
        "categoryId": "10",
        "defaultAudioLanguage": "es",
        "channelTitle": "Canal",
        "thumbnails": {},
    },
    "status": {"privacyStatus": "private", "embeddable": True, "uploadStatus": "processed"},
    "statistics": {"viewCount": "7"},
}


class FakeYouTube:
    def __init__(self):
        self.updates, self.deleted = [], []

    def get(self, identifier):
        return VIDEO

    def update(self, identifier, parts):
        self.updates.append((identifier, parts))

    def delete(self, identifier):
        self.deleted.append(identifier)


class Terminal(io.StringIO):
    def isatty(self):
        return True


@pytest.fixture
def repo(tmp_path, monkeypatch):
    piece = tmp_path / "pieces" / "vals"
    piece.mkdir(parents=True)
    (piece / "piece.toml").write_text('[piece]\ntitle = "Vals"\ncomposer = "X"\n')
    (piece / "publish.toml").write_text(f'# mine\nyoutube_url = "https://youtu.be/{ID}"\n')
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "publish.toml").write_text('privacy = "public"\n')
    (tmp_path / "config" / "channel.toml").write_text('[channel]\npianist = "P"\n')
    monkeypatch.chdir(tmp_path)
    return piece


@pytest.fixture
def youtube(monkeypatch):
    fake = FakeYouTube()
    monkeypatch.setattr(YouTube, "connect", lambda _: fake)
    return fake


@pytest.mark.parametrize(
    "value",
    [ID, f"https://youtu.be/{ID}", f"https://www.youtube.com/watch?v={ID}&t=3", f"https://studio.youtube.com/video/{ID}/edit"],
)
def test_the_id_comes_from_any_address(value):
    assert video_id(value) == ID


def test_a_wrong_address_is_rejected():
    with pytest.raises(ConfigError):
        video_id("https://youtu.be/abcdefghijklmnop")


def test_an_update_keeps_what_it_does_not_change():
    metadata = build_metadata(PublishSettings(title="Nuevo", privacy="public"), "T", "C", "P")
    _, parts = plan_update(VIDEO, metadata, None)
    assert "status" not in parts  # the TOML privacy does not publish a video
    assert parts["snippet"]["title"] == "Nuevo" and parts["snippet"]["defaultAudioLanguage"] == "es"
    assert "thumbnails" not in parts["snippet"]
    _, parts = plan_update(VIDEO, metadata, "unlisted")
    assert parts["status"] == {"privacyStatus": "unlisted", "embeddable": True}


@pytest.mark.parametrize("flags, answer", [([], "n\n"), (["--dry-run"], "s\n")])
def test_update_changes_nothing_without_a_yes(repo, youtube, monkeypatch, flags, answer):
    monkeypatch.setattr("sys.stdin", Terminal(answer))
    main(["update", "vals", *flags])
    assert youtube.updates == []


def test_update_after_a_yes(repo, youtube, monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", Terminal("s\n"))
    assert main(["update", "vals"]) == 0
    assert youtube.updates[0][1]["snippet"]["title"] == "Vals — X"
    assert "antes: Viejo" in capsys.readouterr().out


def test_update_without_a_terminal_needs_yes(repo, youtube, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("s\n"))
    assert main(["update", "vals"]) == 1 and youtube.updates == []
    assert main(["update", "vals", "--yes"]) == 0 and len(youtube.updates) == 1


@pytest.mark.parametrize("flags", [[], ["--confirm", "zzzzzzzzzzz"], ["--dry-run"]])
def test_delete_needs_the_right_confirmation(repo, youtube, monkeypatch, capsys, flags):
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    main(["delete", "vals", *flags])
    assert youtube.deleted == []
    assert "título: Viejo" in capsys.readouterr().out


def test_delete_forgets_the_video(repo, youtube):
    log = Path("output/vals/uploads.json")
    log.parent.mkdir(parents=True)
    log.write_text(json.dumps({"uploads": [{"id": ID}, {"id": "other"}]}))
    assert main(["delete", "vals", "--confirm", ID]) == 0
    assert youtube.deleted == [ID]
    assert (repo / "publish.toml").read_text() == "# mine\n"
    assert json.loads(log.read_text())["uploads"] == [{"id": "other"}]


def test_deleting_another_video_keeps_the_link(repo, youtube):
    assert main(["delete", "vals", "--url", "zzzzzzzzzzz", "--confirm", "zzzzzzzzzzz"]) == 0
    assert ID in (repo / "publish.toml").read_text()
