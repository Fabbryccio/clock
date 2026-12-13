# Third-party notices

Clock uses the unmodified CPython interpreter and dynamically linked PySide6,
Shiboken, and Qt libraries. Their license texts accompany this package under
this directory. PyInstaller's bootloader is distributed under its license
with the bootloader exception; its license text is included as well.

The Qt libraries remain separate shared libraries in this `onedir` distribution.
Keep this directory and the application dependencies together when redistributing.
Nothing in the project imposes additional restrictions on rights granted by
the included third-party licenses, including modification and debugging of
those libraries as allowed by their respective terms.

Upstream source code and release archives:

- CPython: https://www.python.org/downloads/source/
- PySide6 and Shiboken: https://download.qt.io/official_releases/QtForPython/
- Qt: https://download.qt.io/official_releases/qt/
- PyInstaller: https://github.com/pyinstaller/pyinstaller

Clock's own source code is licensed under the MIT License, copyright (c) 2026
Fabbryccio Cardoso. Its full text is included in generated packages as
`CLOCK-LICENSE.txt` alongside these notices. The MIT license for Clock does not
replace or alter the separate licenses of the dependencies listed above.
