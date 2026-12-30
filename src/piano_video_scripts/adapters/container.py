"""What the Docker container shares with the host."""

import re
from pathlib import Path

_SYSTEM = (Path("/proc"), Path("/sys"), Path("/dev"))


def mounted_paths(mountinfo: Path = Path("/proc/self/mountinfo")) -> list[Path]:
    """Mount points other than the root and the kernel's own."""
    paths = []
    for line in mountinfo.read_text().splitlines():
        # field 5 is the mount point, with spaces written as octal escapes
        point = Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split()[4]))
        if point != Path("/") and not any(point.is_relative_to(system) for system in _SYSTEM):
            paths.append(point)
    return paths
