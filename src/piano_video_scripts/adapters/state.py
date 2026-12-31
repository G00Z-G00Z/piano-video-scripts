"""output/<piece>/uploads.json: what was already uploaded, per destination."""

import hashlib
import json
from pathlib import Path

from piano_video_scripts.domain.errors import PublishError


class UploadLog:
    def __init__(self, path: Path):
        self.path = path

    def entries(self) -> list[dict]:
        if not self.path.exists():
            return []
        try:
            entries = json.loads(self.path.read_text(encoding="utf-8"))["uploads"]
            if not all(isinstance(entry, dict) for entry in entries):
                raise TypeError
        except (ValueError, KeyError, TypeError):
            raise PublishError(f"{self.path} está dañado; revísalo o bórralo") from None
        return entries

    def append(self, entry: dict) -> None:
        self._write([*self.entries(), entry])

    def _write(self, entries: list[dict]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps({"uploads": entries}, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.path)

    def forget(self, video_id: str) -> None:
        """Drop a deleted video, so the same file can be uploaded again."""
        entries = self.entries()
        if (kept := [entry for entry in entries if entry.get("id") != video_id]) != entries:
            self._write(kept)

    @staticmethod
    def digest(video: Path) -> str:
        with video.open("rb") as handle:
            return hashlib.file_digest(handle, "sha256").hexdigest()
