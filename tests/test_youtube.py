"""The adapter against the real Google client, with canned HTTP responses."""

import json
from pathlib import Path

import pytest
from googleapiclient.discovery import build
from googleapiclient.http import HttpMockSequence

from piano_video_scripts.adapters.youtube import YouTube, explain
from piano_video_scripts.domain.errors import PublishError
from piano_video_scripts.domain.publishing import PublishSettings, build_metadata


def service(*responses):
    http = HttpMockSequence(list(responses))
    return YouTube(build("youtube", "v3", http=http, cache_discovery=False), lambda _: None), http


def test_upload_sends_the_privacy_explicitly(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"abc")
    answer = json.dumps({"id": "xyz", "status": {"privacyStatus": "public"}})
    adapter, http = service(({"status": "200", "location": "https://upload.test/1"}, ""), ({"status": "200"}, answer))
    uploaded = adapter.upload(video, build_metadata(PublishSettings(), "T", "C", "P"))
    assert (uploaded.video_id, uploaded.privacy) == ("xyz", "public")
    uri, method, body, _ = http.request_sequence[0]
    assert method == "POST" and "uploadType=resumable" in uri and "notifySubscribers=true" in uri
    assert json.loads(body)["status"] == {"privacyStatus": "public", "selfDeclaredMadeForKids": False}


def error(reason: str) -> str:
    return json.dumps({"error": {"message": "m", "errors": [{"reason": reason, "message": "nope"}]}})


def test_googles_reason_reaches_the_user(tmp_path):
    video = tmp_path / "v.mp4"
    video.write_bytes(b"abc")
    adapter, _ = service(({"status": "403"}, error("quotaExceeded")))
    with pytest.raises(PublishError, match="quotaExceeded: nope\n.*cuota"):
        adapter.upload(video, build_metadata(PublishSettings(), "T", "C", "P"))
    assert "respondió 500" in explain(b"<html>", 500)


def test_thumbnail_errors_are_reported(tmp_path: Path):
    image = tmp_path / "t.png"
    image.write_bytes(b"x")
    adapter, _ = service(({"status": "403"}, error("forbidden")))
    with pytest.raises(PublishError, match="forbidden"):
        adapter.set_thumbnail("xyz", image)
