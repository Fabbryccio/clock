"""Check exact pinned Python distributions before building."""

from importlib.metadata import version
from pathlib import Path
import struct
import sys


def verify(path: Path) -> None:
    """Recursively check every pinned requirement in a requirements file."""
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-r "):
            verify(path.parent / line[3:])
        else:
            name, expected = line.split("==")
            actual = version(name)
            if actual != expected:
                raise RuntimeError(f"{name}: expected {expected}, found {actual}")


if __name__ == "__main__":
    if not (sys.platform == "win32" and sys.version_info[:3] == (3, 15, 3)
            and struct.calcsize("P") == 8):
        raise RuntimeError("Python 3.15.3 x64 on Windows is required.")
    if "--python-only" not in sys.argv:
        verify(Path(__file__).resolve().parents[1] / "requirements/build.txt")
    print("Pinned environment verified.")
