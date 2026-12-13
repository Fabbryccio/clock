# -*- mode: python ; coding: utf-8 -*-
"""Build the same standalone folder for the portable ZIP and installer."""
import os
from pathlib import Path

root = Path(SPECPATH).parent
version = os.environ["CLOCK_VERSION"]
analysis = Analysis(
    [str(root / "src/clock/__main__.py")],
    pathex=[str(root / "src")],
    binaries=[],
    datas=[(str(root / "build/licenses"), "licenses")],
    hiddenimports=[],
    excludes=["PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets",
              "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtPdf",
              "pytest", "psutil"],
    noarchive=False,
)
archive = PYZ(analysis.pure)
executable = EXE(
    archive, analysis.scripts, [], exclude_binaries=True,
    name="clock", debug=False, strip=False, upx=False, console=False,
    icon=str(root / "build/clock.ico"),
    version=str(root / "build/version-info.txt"),
)
collection = COLLECT(executable, analysis.binaries, analysis.datas,
                     strip=False, upx=False, name="clock")
