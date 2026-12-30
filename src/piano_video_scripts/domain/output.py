"""Where a container can write files that are still there when it exits."""

from collections.abc import Iterable
from pathlib import Path


def is_persisted(target: Path, mounts: Iterable[Path]) -> bool:
    """Whether the absolute `target` is inside a mounted folder; "/" is the container itself."""
    return any(mount != Path("/") and target.is_relative_to(mount) for mount in mounts)
