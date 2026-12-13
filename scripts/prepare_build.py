"""Prepare release icon, version information, and third-party license texts."""

import argparse
from importlib import metadata
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from PySide6.QtWidgets import QApplication
from clock.clock_face import clock_icon


def prepare(version: str) -> None:
    """Generate build inputs without modifying source files.

    @param version Validated major.minor.patch release version.
    """
    output = ROOT / "build"
    licenses = output / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "LICENSE", licenses / "CLOCK-LICENSE.txt")
    app = QApplication.instance() or QApplication([])
    if not clock_icon().pixmap(256, 256).save(str(output / "clock.ico"), "ICO"):
        raise RuntimeError("Could not generate the Windows icon.")
    numbers = tuple(int(part) for part in version.split(".")) + (0,)
    (output / "version-info.txt").write_text(f'''VSVersionInfo(
 ffi=FixedFileInfo(filevers={numbers!r}, prodvers={numbers!r}, mask=0x3f,
 flags=0, OS=0x40004, fileType=1, subtype=0, date=(0, 0)),
 kids=[StringFileInfo([StringTable('040904B0', [
 StringStruct('FileDescription', 'Classic Windows wall clock'),
 StringStruct('FileVersion', '{version}'),
 StringStruct('ProductName', 'Clock'),
 StringStruct('ProductVersion', '{version}'),
 StringStruct('OriginalFilename', 'clock.exe')])]),
 VarFileInfo([VarStruct('Translation', [1033, 1200])])])
''', encoding="utf-8")
    for source in (ROOT / "third_party/licenses").iterdir():
        if source.is_file():
            shutil.copyfile(source, licenses / source.name)
    for name in ("PySide6", "PySide6_Essentials", "PySide6_Addons", "shiboken6", "pyinstaller"):
        dist = metadata.distribution(name)
        copied = 0
        for file in dist.files or []:
            if any(word in str(file).lower() for word in ("license", "copying", "copyright")):
                source = Path(dist.locate_file(file))
                if source.is_file():
                    destination = licenses / name / str(file)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
                    copied += 1
        if not copied:
            raise RuntimeError(f"No license files found for {name}")
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if not python_license.exists():
        python_license = Path(sys.base_prefix) / "LICENSE"
    shutil.copyfile(python_license, licenses / "PYTHON-LICENSE.txt")
    print(f"Build inputs prepared for {version}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    prepare(parser.parse_args().version)
