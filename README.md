# Clock

A classic analog wall clock for **Windows 11 x64**, written in Python and PySide6.
White dial, black numerals and hands, red second hand, and scalable vector drawing.
The native window frame appears while interacting and hides automatically when idle.

Right-click the clock, or press **Shift+F10** while it has focus, to access
**Always on top**, **Keep frame visible**, and **Exit**. Preferences reset on launch.

Select **Set timer** to start a single countdown of 1–360 whole minutes (30 by
default). Its remaining minutes appear below the dial center. Confirming another
duration replaces the countdown; **Cancel timer** cancels it. Sleep and hibernation
pause the countdown automatically, and closing Clock discards it.

On completion, Clock becomes visible without taking keyboard focus. The dial
alternates gold and white once per second while the Windows `Alarm01.wav` sound
loops at the system's volume. Left-click the face, select **Cancel timer**, or
minimize Clock to dismiss the alert; it also ends after 60 awake seconds.
**Set timer** remains available during the alert: confirming a new duration stops
the alert and starts that countdown. There is no dedicated keyboard dismissal
shortcut. Volume and mute are controlled through Windows.

## Download for Windows 11 x64

Release: [Clock v0.1.2](https://github.com/Fabbryccio/clock/releases/tag/v0.1.2).

- **[Download the Windows installer](https://github.com/Fabbryccio/clock/releases/download/v0.1.2/clock-0.1.2-windows-x64-setup.exe)** for per-user installation.
- [Download the portable ZIP](https://github.com/Fabbryccio/clock/releases/download/v0.1.2/clock-0.1.2-windows-x64.zip), extract the entire archive, and open `clock/clock.exe`.
- [Download SHA-256 checksums](https://github.com/Fabbryccio/clock/releases/download/v0.1.2/SHA256SUMS.txt) to verify the installer and ZIP.

Python is not required on the target machine. Keep the complete extracted folder,
including `_internal/`. The installer creates a Start menu shortcut and offers an
optional desktop shortcut. Installation and normal use do not require admin rights.
The installer is unsigned.

## Build the executable, ZIP, and installer

From the repository root in PowerShell, run:

```powershell
.\scripts\deploy.ps1 -Version 0.1.2
```

**You do not need to run the development setup below first.** The deploy script
creates or reuses `.venv-build/`, installs pinned dependencies, runs the tests,
builds the executable, verifies packaged startup, and generates the ZIP, installer,
and SHA-256 checksums. It does not publish or install the application.

The prerequisites must already be available on the build computer:

- **Python 3.15.3 x64:** the script uses `.venv/Scripts/python.exe` if present,
  otherwise `python` on PATH. An existing `.venv` is optional; its dependencies
  do not need to be installed manually for deployment.
- **Inno Setup 7.1.1:** the script uses `.tools/inno/ISCC.exe` if present,
  otherwise `ISCC.exe` on PATH. The compiler is required because deployment also
  generates the installer.
- Network access to obtain pinned Python packages during initial environment setup.

Both local tool paths are already present in the prepared working copy. They are
ignored by Git and will not be included in a fresh clone. On another computer,
provide the prerequisites on PATH or pass their real executable paths explicitly:

```powershell
.\scripts\deploy.ps1 -Version 0.1.2 -Python 'C:\actual\path\python.exe' -Iscc 'C:\actual\path\ISCC.exe'
```

Replace the example paths with the installed tool locations. The script does not
download or install Python or Inno Setup itself. The supplied release version must
match `__version__` in `src/clock/__init__.py`.

Outputs:

```text
dist/
├── clock/
│   ├── clock.exe
│   └── _internal/
└── releases/
    └── 0.1.2/
        ├── clock-0.1.2-windows-x64.zip
        ├── clock-0.1.2-windows-x64-setup.exe
        └── SHA256SUMS.txt
```

## Run and test from source (optional for deployment)

Use Python **3.15.3 x64** on Windows to prepare a development environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements/build.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m clock
.\.venv\Scripts\python.exe -m pytest -q
```

`python -m clock` opens the application. Close it before continuing to the next
command. These steps are useful for editing and testing source code; deployment
handles its own dependency installation and test run automatically.

- [Specification](specs/spec.md)
- [Development, tools, architecture, and documentation](docs/development.md)
- [Windows acceptance checklist](docs/validation/windows-checklist.md)
- [Validation report for v0.1.1](docs/validation/0.1.1.md)

## License

Clock's own source code is licensed under the [MIT License](LICENSE).
Copyright (c) 2026 Fabbryccio Cardoso.

Dependencies retain their respective licenses. The build includes Clock's license
and third-party license texts in `_internal/licenses/`; see
[third-party notices](third_party/licenses/NOTICE.md).
