# Development

The supported target is Windows 11 x64. All project code, identifiers, comments,
documentation, and diagnostic messages are written in English.

## Pinned tools

| Tool | Version |
| --- | --- |
| CPython, standard GIL build, x64 | 3.15.3 |
| PySide6 / Qt | 6.12.1 |
| PyInstaller | 6.22.3 |
| Inno Setup, x64 compiler | 7.1.1 |
| Doxygen | 1.18.0 |

Python package versions, including transitive dependencies, are pinned in
`requirements/`. The build checks the interpreter and installed package versions.
Deployment checks the Inno compiler version; documentation generation checks Doxygen.
PowerShell 5.1 (included with Windows 11) is sufficient for the scripts.

Obtain Python from python.org, Inno Setup from jrsoftware.org, and Doxygen from
doxygen.nl. Install the developer tools or extract portable editions locally.
The generated application does not need any of these tools on the target machine.
For Inno Setup, the official tool installer supports `/PORTABLE=1` for a local
compiler without an uninstaller. Respect the tools' terms for your use case.

## Prepare and run

From the repository root, using the Python 3.15.3 x64 executable:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements/build.txt
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m clock
```

Activation is unnecessary. If `python` is not on PATH, use its absolute path.
For the local development environment prepared by the agent, the interpreter
also exists at `.tools/python-full/tools/python.exe`; `.tools/` is ignored by Git.
To run directly from the source without installing the project:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
.\.venv\Scripts\python.exe -m clock
```

The version is defined once in `src/clock/__init__.py`; project metadata reads it
dynamically. Increment that value before building a different release version.

## Tests and documentation

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\scripts\docs.ps1 -Doxygen 'C:\path\to\doxygen.exe'
```

Tests use controlled local time and a monotonic frame policy; they never change
the computer's clock. Native region integration tests require Windows. The GUI
checks do not replace manual testing on a real interactive desktop.
Documentation is generated at `docs/_build/html/index.html`.

## Build and prepare a release

```powershell
.\scripts\build.ps1 -Version 0.1.1 -Python .\.venv\Scripts\python.exe
.\scripts\deploy.ps1 -Version 0.1.1 -Python .\.venv\Scripts\python.exe -Iscc 'C:\path\to\ISCC.exe'
```

`build.ps1` creates or reuses `.venv-build/`, installs the pinned requirements,
checks versions, runs tests, prepares the icon/version/license inputs, builds
with PyInstaller, and runs `clock.exe --smoke-test`. The latter opens briefly and
must exit successfully within 15 seconds. It does not install anything.

Release tests disable pytest's cache provider to avoid unnecessary cache writes
inside synchronized working copies. Audio adapter tests mock file availability
and playback rather than creating temporary WAV files; they require no pytest
temporary directory and produce no sound.

`deploy.ps1` runs the build and then produces:

- `dist/clock/clock.exe` and its `_internal/` dependencies.
- `dist/releases/0.1.1/clock-0.1.1-windows-x64.zip`.
- `dist/releases/0.1.1/clock-0.1.1-windows-x64-setup.exe`.
- `dist/releases/0.1.1/SHA256SUMS.txt`.

Supply the tools on PATH or use the explicit parameters. Deployment also looks
for `.tools/inno/ISCC.exe`. `-Offline` disables package-index access; the build
environment must already contain the pinned packages, or a local wheel source
must be supplied through pip's `PIP_FIND_LINKS` setting. Normal environment
preparation requires network access. The final ZIP and installer work offline.
Scripts may be run with `powershell -ExecutionPolicy Bypass -File <script>` for
that process if local execution policy prevents running development scripts.
No machine-wide execution-policy change is needed.

Before replacing previous build outputs, the build script clears read-only
attributes inside its generated PyInstaller cache, work, and application folders.
This handles attributes set by OneDrive synchronization without changing source
files, installed copies, access-control lists, or previous release archives.
Portable ZIP generation reads source files without requesting write access and
retries transient sharing locks, which can occur during cloud synchronization.

Do not copy only `clock.exe`; keep its entire directory. `deploy` prepares files
locally and does not publish, upload, or install the application. Build failure
returns a nonzero status; an existing older artifact does not establish success
for a failed invocation. Do not run concurrent builds into the same output folder.

The installer uses a stable application ID and per-user destination. Running the
same version again repairs/replaces its files; a newer version installs over it.
The script rejects a downgrade when a newer registered version is present.
Close Clock before installing or uninstalling. Test these paths on a test account.

## Native frame implementation

The application keeps one ordinary Qt top-level window and its real Windows
frame throughout its lifetime. Idle mode uses Win32 `SetWindowRgn` with a circle
positioned in physical client coordinates. Windows clips both drawing and input
outside the region, including the native frame. Interaction clears the region,
exposing the original title bar, borders, and white client margins.

No frame flags are toggled and no HWND is recreated for hovering. Client size,
position, focus, and native window controls therefore remain under Windows/Qt
management. `SetWindowPos` changes topmost status with `SWP_NOACTIVATE` and without
movement or resizing. Cursor hit testing checks the actual top-level window under
the pointer, so an occluding window does not trigger the frame behind it.

One 100 ms Qt timer reads the current local time once, updates angles only when
needed, and evaluates frame visibility. Hiding waits at least 500 ms after exit;
the polling cadence can add up to roughly 100 ms. Menus, native move/resize, and
the duration popup, and the explicit preference hold the frame visible. An inaccessible input desktop
is treated as no hover instead of crashing the clock.

The circular region uses integer physical pixels. The dial itself is antialiased
vector drawing, but the outer clipping boundary is a native region. Inspect its
edge at all required scales. There is no custom title-bar imitation or alpha
layered-window switch. Multi-monitor DPI behavior, native shadows, focus, and
visual smoothness remain part of the user's final acceptance checklist.

## Timer implementation

The Timer requirements are defined in [feature-timer-spec.md](../specs/feature-timer-spec.md).
`Countdown` contains the single-timer state machine and receives a replaceable
elapsed-time source. `AwakeTimeSource` reads Windows `QueryUnbiasedInterruptTime`,
so wall-clock edits have no effect and sleep/hibernation do not consume the
countdown or notification timeout. The existing 100 ms UI timer samples this
state without maintaining time by counting callbacks.

`TimerDialog.open()` is window-modal and asynchronous, keeping updates running
without a nested blocking dialog execution. Validation occurs only on OK/Enter;
canceling never commits a new duration. Opening a dialog holds the native frame.
Completion closes an existing menu or input dialog before starting the alert.

`AlarmSound` resolves `Alarm01.wav` from the Windows installation directory and
uses asynchronous `winsound.PlaySound` looping, with no default-sound fallback
and no bundled sound asset. Missing/unavailable audio does not block the visual
alert. Playback is stopped on dismissal, exit, and suspend; resume restarts it
only if notification time remains. No audio or worker process is launched.

Notification restoration uses `ShowWindow(SW_SHOWNOACTIVATE)` followed by
`SetWindowPos` with `SWP_NOACTIVATE`. The temporary topmost state is independent
of the user's preference and is removed when the alert ends. Manual minimization
dismisses the alert. There are no wake timers or taskbar attention requests.

Timer tests inject elapsed awake time and silent audio doubles; they do not
change system time or suspend the machine. Real sleep, hibernation, sound-device
behavior, and full-screen limitations still require the Windows manual checks
in [the Timer validation report](validation/feature-timer.md).

## Repository and release hygiene

`.venv/`, `.venv-build/`, `.tools/`, `build/`, `dist/`, caches, and generated
Doxygen output are ignored. `packaging/clock.spec` is explicitly versioned despite
the generic `*.spec` ignore rule. Commit source files and final validation reports;
keep generated binaries and archives outside Git source history.

License texts for distributed components are collected during the build into
`_internal/licenses/`. The LGPL/GPL texts in `third_party/licenses/` come from the
upstream PySide6 v6.12.1 `LICENSES` directory. Review redistribution requirements
before publishing. Clock's own source is licensed under MIT in the root `LICENSE`
file, copied into packages as `_internal/licenses/CLOCK-LICENSE.txt`. Dependencies
retain their own licenses. The build workflow does not publish a release.
