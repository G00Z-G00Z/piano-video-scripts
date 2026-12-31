"""The adapters against the real Google client, with canned HTTP responses."""

import json
from pathlib import Path

import pytest
from googleapiclient.discovery import build
from googleapiclient.http import HttpMockSequence

from piano_video_scripts.adapters import google
from piano_video_scripts.adapters.drive import Drive
from piano_video_scripts.adapters.youtube import YouTube
from piano_video_scripts.domain.errors import PublishError, ScriptsError
from piano_video_scripts.domain.publishing import PublishSettings, build_metadata
from piano_video_scripts.domain.recordings import DriveFile

OK = {"status": "200"}


def client(adapter, api, *responses):
    http = HttpMockSequence(list(responses))
    return adapter(build(api, "v3", http=http, cache_discovery=False), lambda _: None), http


def resumable(answer: dict):
    return ({"status": "200", "location": "https://upload.test/1"}, ""), (OK, json.dumps(answer))


def error(reason: str) -> str:
    return json.dumps({"error": {"message": "m", "errors": [{"reason": reason, "message": "nope"}]}})


def video_in(tmp_path: Path) -> Path:
    video = tmp_path / "v.mp4"
    video.write_bytes(b"abc")
    return video


def test_youtube_sends_the_privacy_explicitly(tmp_path):
    adapter, http = client(YouTube, "youtube", *resumable({"id": "xyz", "status": {"privacyStatus": "private"}}))
    uploaded = adapter.upload(video_in(tmp_path), build_metadata(PublishSettings(), "T", "C", "P"))
    assert (uploaded.url, uploaded.privacy) == ("https://youtu.be/xyz", "private")
    uri, method, body, _ = http.request_sequence[0]
    assert method == "POST" and "uploadType=resumable" in uri and "notifySubscribers=true" in uri
    assert json.loads(body)["status"] == {"privacyStatus": "private", "selfDeclaredMadeForKids": False}


def test_youtube_finds_a_playlist_by_name_in_every_page():
    first = {"nextPageToken": "n", "items": [{"id": "PL1", "snippet": {"title": "Otra"}}]}
    second = {"items": [{"id": "PL2", "snippet": {"title": "Clásicos"}}]}
    adapter, _ = client(YouTube, "youtube", (OK, json.dumps(first)), (OK, json.dumps(second)))
    assert adapter.find_playlist("clásicos") == "PL2"
    adapter, _ = client(YouTube, "youtube", (OK, json.dumps(second)))
    with pytest.raises(PublishError, match="hay: Clásicos"):
        adapter.find_playlist("Jazz")


def test_youtube_adds_the_video_to_the_playlist():
    adapter, http = client(YouTube, "youtube", (OK, "{}"))
    adapter.add_to_playlist("PL2", "xyz")
    snippet = json.loads(http.request_sequence[0][2])["snippet"]
    assert snippet == {"playlistId": "PL2", "resourceId": {"kind": "youtube#video", "videoId": "xyz"}}


def test_googles_reason_reaches_the_user(tmp_path):
    adapter, _ = client(YouTube, "youtube", ({"status": "403"}, error("quotaExceeded")))
    with pytest.raises(PublishError, match="quotaExceeded: nope\n.*cuota"):
        adapter.upload(video_in(tmp_path), build_metadata(PublishSettings(), "T", "C", "P"))
    assert "respondió 500" in google.explain(b"<html>", 500, "Drive")


def test_drive_reuses_its_own_folder_or_creates_it():
    adapter, http = client(Drive, "drive", (OK, json.dumps({"files": [{"id": "f1", "name": "v"}]})))
    assert adapter.own_folder("v") == "f1"
    assert "appProperties" in http.request_sequence[0][0]
    adapter, http = client(Drive, "drive", (OK, '{"files": []}'), (OK, '{"id": "new"}'))
    assert adapter.own_folder("v") == "new"
    assert json.loads(http.request_sequence[1][2])["appProperties"]


def test_drive_uploads_into_the_folder(tmp_path):
    adapter, http = client(Drive, "drive", *resumable({"id": "x", "webViewLink": "https://drive.test/x"}))
    assert adapter.upload(video_in(tmp_path), "a.mp4", "f1").url == "https://drive.test/x"
    assert json.loads(http.request_sequence[0][2]) == {"name": "a.mp4", "parents": ["f1"]}


def test_drive_lists_every_page():
    first = {"nextPageToken": "n", "files": [{"id": "1", "name": "a", "md5Checksum": "m"}]}
    adapter, _ = client(Drive, "drive", (OK, json.dumps(first)), (OK, '{"files": [{"id": "2", "name": "b"}]}'))
    assert adapter.files("root") == [DriveFile("1", "a", "m"), DriveFile("2", "b")]


def test_a_failed_download_leaves_nothing(tmp_path):
    adapter, _ = client(Drive, "drive", ({"status": "404"}, error("notFound")))
    with pytest.raises(ScriptsError, match="notFound"):
        adapter.download(DriveFile("1", "a.mid"), tmp_path / "recording.mid")
    assert not list(tmp_path.iterdir())


def test_a_download_is_written(tmp_path):
    adapter, _ = client(Drive, "drive", ({"status": "200", "content-length": "3"}, b"abc"))
    adapter.download(DriveFile("1", "a.mid"), tmp_path / "recording.mid")
    assert [p.name for p in tmp_path.iterdir()] == ["recording.mid"]


def test_a_token_without_all_the_scopes_is_refused(tmp_path):
    (tmp_path / google.TOKEN).write_text(json.dumps({"scopes": google.SCOPES[:1]}))
    with pytest.raises(ScriptsError, match="alcances"):
        google.credentials(tmp_path)


def test_youtube_reads_updates_and_deletes():
    adapter, http = client(YouTube, "youtube", (OK, '{"items": [{"id": "xyz"}]}'), (OK, "{}"), ({"status": "204"}, ""))
    assert adapter.get("xyz") == {"id": "xyz"}
    adapter.update("xyz", {"snippet": {"title": "T"}})
    adapter.delete("xyz")
    assert [method for _, method, _, _ in http.request_sequence] == ["GET", "PUT", "DELETE"]
    assert "part=snippet&" in http.request_sequence[1][0]
    assert json.loads(http.request_sequence[1][2]) == {"id": "xyz", "snippet": {"title": "T"}}
    adapter, _ = client(YouTube, "youtube", (OK, '{"items": []}'))
    with pytest.raises(PublishError, match="no tiene el video"):
        adapter.get("xyz")
