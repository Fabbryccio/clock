"""Create a portable ZIP using read-only source handles and an atomic output."""

import argparse
from pathlib import Path
import time
import zipfile


def package(source: Path, output: Path) -> None:
    """Archive the application folder, retrying transient sharing locks.

    @param source Application directory containing clock.exe.
    @param output Destination ZIP file.
    """
    source = source.resolve(strict=True)
    if not (source / "clock.exe").is_file():
        raise RuntimeError("The application folder must contain clock.exe.")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".zip.tmp")
    for attempt in range(5):
        try:
            with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
                for path in sorted(source.rglob("*")):
                    if path.is_file():
                        archive.write(path, path.relative_to(source.parent).as_posix())
            temporary.replace(output)
            print(f"Portable ZIP prepared: {output}")
            return
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(attempt + 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    package(arguments.source, arguments.output)
