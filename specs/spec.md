# Clock application for Windows

## 1. Purpose and specification status

Develop an analog clock application for Windows 11 on the x64 architecture, with an interface resembling a classic wall clock: a circular dial, numbers from 1 to 12, and distinct hour, minute, and second hands. The clock must be readable, resizable, and follow the computer's local time.

Established decisions are summarized in section 2 and detailed in the requirements below. Other proposed values and behaviors provide a basis for discussing the initial release; outstanding items are summarized in section 9.

<img src="clock.svg" alt="Example analog clock face with numbers from 1 to 12 and three hands" width="200">

Figure 1. Visual reference for the dial. The illustration guides the appearance; the requirements below define behavior.

## 2. Established decisions and scope

Established decisions for the initial release:

- Windows 11 on the x64 architecture (64-bit Intel/AMD), Python, and a PySide6 graphical interface. ARM64 support is outside the scope of the initial release.
- Initial development baseline: Python 3.15.3 x64 and PySide6 6.12.1, subject to packaging validation as described in section 5.
- Initial client area of 320 × 320 logical units and a minimum of 200 × 200 logical units, excluding the title bar and window borders.
- Classic appearance based on `clock.svg`: a white dial, dark rim, black numbers and markers, dark hour and minute hands, and a red second hand. Details are defined in RF-01.
- Object-oriented development.
- English as the language of development and project documentation, including code identifiers, comments, and Doxygen documentation, as specified in RNF-11.
- Code documentation compatible with Doxygen.
- Unit tests for class rules and responsibilities.
- Vector drawing, system time readings, and a second hand that advances in one-second steps.
- An option to keep the window always on top.
- A standard Windows frame visible during interaction and automatically hidden when idle, leaving only the circular clock face and its rim visible.
- Settings in a context menu, accessible by right-clicking the face or pressing Shift+F10 while the clock has focus. Preferences apply only to the current session and are not persisted.
- Distribution with the required dependencies, without a separate Python installation.
- Packaging with PyInstaller in `onedir` mode, producing a portable ZIP package and a per-user Inno Setup installer, coordinated by PowerShell scripts as described in section 7.

The initial release includes a window with a standard frame during interaction and a wall-clock appearance when idle, a single clock displaying local time, resizing, the menu described in RF-08, and the two distribution formats in section 7. It does not include alarms, a stopwatch, a countdown, multiple time zones, its own internet time synchronization, startup with Windows, a system tray icon, configurable themes, or continuous second-hand motion. These features may be considered for future releases.

A textual time description for screen readers is outside the scope of this release. The established requirements for readability, contrast, and keyboard operation of the menu remain applicable.

## 3. Functional requirements and acceptance criteria

Requirement identifiers link implementation, tests, and possible scope changes.

### RF-01 — Display the analog clock

The application must display a circular dial with all numbers from 1 to 12 in their conventional positions, together with hour, minute, and second hands. The hour hand must be shorter than the minute hand; the second hand must also be distinguishable by thickness or shape, without relying solely on color.

The appearance must follow the visual reference in [clock.svg](clock.svg), with these characteristics:

| Element | Defined appearance |
| --- | --- |
| Dial | White background, including when Windows uses dark mode. |
| Outer rim | Black or very dark gray, with thickness proportional to the dial. When the frame is hidden, the entire visible rim must remain dark, without a white outline against dark backgrounds. |
| Numbers | Black Arabic numerals from 1 to 12 in bold Arial, as in the reference. |
| Markers | 60 minute positions with black ticks; the 12 ticks corresponding to hours must be thicker. |
| Hour hand | Black or nearly black, shorter than the minute hand. |
| Minute hand | Black or nearly black, longer than the hour hand. |
| Second hand | Red `#C81022`, thin, and extending behind the center, as in the reference. |
| Center | Dark circular cap with a small gray detail. |
| Margins outside the circle | White when the frame is visible; transparent when idle, as specified in RF-06, including in rectangular windows. |

Shapes and proportions must follow the SVG while preserving readability at the sizes defined in RF-05. The rim gradients and hand shadows in the reference are optional finishing details and may be simplified or omitted if they impair readability at the minimum size.

**Acceptance:** when the application opens, its appearance is consistent with the SVG and the characteristics above. At the initial and minimum sizes, the numbers and all three hands are visible, readable, and not clipped. Natural overlaps between hands and between hands and numbers are allowed. The current time must appear as soon as the window is displayed, without waiting for the first timer event.

### RF-02 — Use Windows local time

The source of truth must be the local time provided by the operating system, including its time zone and daylight saving settings. Each update must obtain a single date-and-time sample and calculate all hands from that sample. The timer must only request updates; the application must not maintain time by adding seconds to previous values.

**Acceptance:** manual time changes, time zone changes, and resuming from sleep are reflected in the next update, without accumulating drift or replaying elapsed seconds. The application must not query the network to determine the time.

### RF-03 — Calculate hand angles correctly

Angles must increase clockwise, with 0° at the number 12. For the initial release, use hours from 0 to 23, minutes from 0 to 59, and whole seconds from 0 to 59, discarding fractions of a second:

```text
second hand angle = 6 × seconds
minute hand angle = 6 × (minutes + seconds / 60)
hour hand angle   = 30 × ((hours mod 12) + minutes / 60 + seconds / 3600)
```

Angles must remain in the range from 0° inclusive to 360° exclusive. Gradual movement of the hour and minute hands means accounting for these fractions on each update; it does not require animation between updates.

**Acceptance:** at 03:15:30, the hour, minute, and second hand angles are 97.75°, 93°, and 180°, respectively. At 00:00:00 and 12:00:00, all angles are 0°. Minute, hour, and day transitions do not produce invalid positions.

### RF-04 — Update seconds in discrete steps

The second hand must represent the current whole second, without continuous animation. During normal operation, the dial must follow each change of second. The implementation may check the time more than once per second to reduce visual delay, without continuously repainting when there is no visual change.

**Acceptance:** during one minute of observation while the application is responsive, the hand follows the system's sequence of seconds. After a temporary UI blockage, it must jump directly to the current time on the next update.

### RF-05 — Resize without distorting the dial

The dial, hands, and markers must be drawn as vector elements. The circle must remain centered and preserve its proportions, using the smaller dimension of the available area; a rectangular window may leave margins. Text, thicknesses, and lengths must scale with the dial.

The window must open with a client area of 320 × 320 logical units and allow resizing down to a minimum of 200 × 200 logical units. These measurements exclude the title bar and window borders. The sizes are established; the visual prototype must verify readability and element sizing within these limits.

The client area is the sizing reference in both window states. Showing or hiding the frame must not resize or shift the clock face; the frameless state must preserve the client area geometry while making regions outside the circle transparent.

**Acceptance:** at the minimum and initial sizes and in a rectangular window of 600 × 400 logical units, the circle remains circular and the numbers remain readable and unclipped. Drawing must remain sharp at the display scales specified in RNF-02 and preserve its position and size during RF-06 transitions.

### RF-06 — Control the window

The window must support moving, minimizing, restoring, resizing, and closing through conventional Windows controls when the frame is visible. The frame, title bar, and buttons must use the standard Windows appearance, without replacing those controls with imitations drawn by the application.

Behavior must have two states:

| State | Appearance and interaction |
| --- | --- |
| Idle | Only the circular dial, its elements, and the rim remain visible. The frame and title bar are hidden; all regions outside the circle are transparent and do not block clicks on windows behind them. |
| Interacting | The standard frame, title bar, and controls are visible. Margins outside the circle within the client area are white. |

Transition rules:

- In automatic mode, show the frame when the cursor enters the face or rim, without requiring a click, activating the window, or stealing focus from another application merely because the mouse passes over it.
- Keep the frame visible while the cursor is over the face, rim, white margins, title bar, or window borders.
- Hide the frame 500 ms after the cursor leaves the entire window, provided no menu is open and no move or resize operation is in progress. If the cursor returns before that interval expires, cancel hiding.
- While a menu is open or the window is being moved or resized, keep the frame visible even if the cursor leaves the window. When the interaction ends outside the window, restart the 500 ms interval.
- With “Keep frame visible” enabled, retain the interacting state regardless of cursor position. Disabling the option restores automatic mode rules.
- When opening or restoring the window, evaluate cursor position and the frame preference to determine the state, without requiring an additional mouse movement.
- Switching states must preserve the clock's visible center and diameter, the always-on-top setting, and existing focus. It must not cause perceptible flickering or repeated show/hide cycles with a stationary cursor.

**Acceptance:** verify the transitions above, including moving from the face to the title bar and buttons, returning within 500 ms, and leaving during a move or resize operation. When idle, verify transparency and clicks outside the circle, including the margins of a rectangular window. Minimizing and restoring do not affect clock accuracy; restoring displays the current time on the next update. Closing the window terminates the application process, including its timers, without leaving it in the system tray or running in the background. The technical solution for switching the native frame must be validated by the prototype described in section 5.

### RF-07 — Toggle “Always on top”

The application must offer a checkable “Always on top” item in the menu described in RF-08. It is disabled by default on each launch. Changing it must take effect without restarting the application and preserve window position, size, and visibility. The enabled setting must remain effective when the frame is hidden; hiding affects only the presentation of controls.

**Acceptance:** when enabled, the clock remains above ordinary windows from other applications in both RF-06 states; when disabled, normal behavior resumes. The command must be operable by mouse and through the keyboard-accessible menu in RF-08. This guarantee does not cover Windows secure desktops or applications in exclusive full-screen mode.

### RF-08 — Access settings through the context menu

Right-clicking the face or rim must open a context menu. With the clock focused, Shift+F10 must open the same menu, even when the frame is hidden. The application must remain accessible through conventional Windows window switching to enable keyboard access.

| Item | Type and behavior | Default on application launch |
| --- | --- | --- |
| Always on top | Checkable item controlling RF-07. | Unchecked. |
| Keep frame visible | Checkable item disabling automatic hiding while checked, as specified in RF-06. | Unchecked, using automatic mode. |
| Exit | Command terminating the application, with the same effect as closing the window. | Not applicable. |

There must be no permanent checkbox on the face or settings controls visible when idle. Before displaying the menu, show the frame and keep it visible until the menu closes, even if the cursor leaves the window. After closing the menu, respect “Keep frame visible”; in automatic mode, retain the frame if the cursor is over the window, or start the 500 ms interval if it is outside.

The menu must support keyboard navigation and activation, and closing with Esc without changing preferences. Check marks must reflect the current values. Preferences apply only during the current session and return to their defaults when the application is reopened.

**Acceptance:** open and operate the same menu by right-click and Shift+F10, starting from both RF-06 states. Confirm that the frame remains visible while the menu is open, items take effect immediately, Esc closes the menu, automatic hiding resumes correctly, and defaults are restored in a new session. “Exit” must terminate the process.

## 4. Non-functional requirements

| ID | Proposed requirement | Verification method |
| --- | --- | --- |
| RNF-01 | The UI must remain responsive and avoid busy waiting. During normal operation, the difference between system time readings and displayed time must remain below one second. | Compare system samples and updates for at least 60 seconds in the reference environment; record the environment and greatest observed delay. Sleep and blockages are addressed in RF-02 and RF-04. |
| RNF-02 | Drawing must respect Windows display scaling and remain usable when moving the window between monitors with different scales. | Verify 100%, 150%, and 200% scaling, including moving between monitors when available; record scenarios not tested. |
| RNF-03 | The dial must have sufficient contrast for reading; options must have clear labels and keyboard navigation. | Inspect at the minimum and initial sizes; access through window switching and Shift+F10; operate checkable items and “Exit” by keyboard; close the menu with Esc; verify that hands do not rely solely on color for identification. |
| RNF-04 | The application must work without an internet connection and without administrator privileges during normal use. | Run the package under a standard user account with the network unavailable. |
| RNF-05 | The initial release must not collect or transmit usage data. | Review dependencies and application code to confirm the absence of added telemetry and network calls. |
| RNF-06 | Code must separate angle calculation, time acquisition, and presentation, allowing logic to be tested without opening a window. | Review the structure and run tests with a controlled time source. |
| RNF-07 | Classes, public methods, and calculation rules must have English documentation compatible with Doxygen, including parameters, return values, and angle conventions. | Generate the documentation and verify the language and content of those interface pages. |
| RNF-08 | When idle, average CPU usage must not exceed 1% of the computer's total capacity. | Measure the distributed package using the procedure below, normalizing measurements by the total capacity of all logical processors. |
| RNF-09 | Process private memory usage must not exceed 200 MB during normal use after initial stabilization. | Record the largest private memory sample in the idle and interaction trials described below; do not substitute working set memory for this metric. |
| RNF-10 | Memory must not grow continuously after stabilization, including repeated menu use and frame switching. | Examine the time series in the additional 15-minute trial and verify that memory stabilizes at a plateau, without persistent increases on each repetition of the same operations. |
| RNF-11 | English must be the language of development and project documentation. Names of variables, constants, parameters, functions, methods, classes, modules, and packages must be in English, as must test identifiers, comments, docstrings, and Doxygen documentation. Scripts and their diagnostic messages, the README, development instructions, technical documentation, and validation reports must also be written in English. | Review code, tests, scripts, and documentation sources; generate Doxygen documentation and verify that project-authored text is in English. |

### Resource usage and measurement procedure

The limits in RNF-08 and RNF-09 are the agreed initial budget, not yet measured by the project; they do not represent a proven consumption estimate. The implementation must use timers, avoid busy-wait loops, and avoid repainting when there is no visual change, while preserving correct second and frame updates.

Measurements must use the distributed Windows 11 x64 package, without a debugger, in the reference environment, following this procedure:

1. Record the processor, number of logical processors, RAM, Windows edition/version/build, package version, and measurement tool.
2. Open the clock at the initial size of 320 × 320 and wait one minute for stabilization.
3. With the clock visible, no interaction, the cursor outside the window, the frame hidden, and other applications idle, collect CPU and private memory samples for five minutes, once per second. The clock must continue updating normally; “idle” does not mean a suspended process or a minimized window.
4. Calculate average CPU usage over the interval and record the largest private memory sample. CPU percentage must refer to the computer's total capacity rather than a single core. For memory, interpret 200 MB as 200,000,000 bytes and document conversion if the tool uses another unit.
5. Run an additional 15-minute trial after stabilization, including repeated cycles of opening/closing the menu, showing/hiding the frame, and toggling both preferences, with idle periods between cycles. Record the sequence and intervals to allow repeating the trial. Collect private memory once per second, check the RNF-09 limit, and assess the stability required by RNF-10. The idle CPU limit does not apply during interaction intervals.
6. Record results before the initial distribution. If a limit is exceeded or memory grows persistently, investigate the cause before optimizing or revising the target; any revision must be justified in this specification and validated again.

Transient memory fluctuations alone do not constitute continuous growth; the report must present the time series and justify its conclusion about stabilization. Startup time may be recorded for diagnostic information, without a numerical acceptance limit in this release.

## 5. Technical guidelines and feasibility assessment

### Python and PySide6 versions

Use the latest stable Python and PySide6 versions compatible with each other and with packaging for Windows 11 x64. The initial baseline agreed on December 12, 2026 is **Python 3.15.3 x64 and PySide6 6.12.1**, subject to package validation. Selection references: [Python releases for Windows](https://www.python.org/downloads/windows/) and [PySide6 on PyPI](https://pypi.org/project/PySide6/).

Exact interpreter and dependency versions must be recorded and pinned to enable reproducible builds. The policy of adopting recent versions applies to selection and deliberate updates; each build must use pinned versions without automatically fetching newer versions.

Compatibility with PyInstaller must be validated early in development by generating a minimal PySide6 package in `onedir` mode and running it on Windows 11 x64 without Python installed. The agreed baseline is not yet a combination validated by the project. If validation identifies an incompatibility, the replacement combination and its rationale must be recorded in this specification.

Subsequent Python or PySide6 updates must pass tests and package validation before adoption. Prerelease versions are not part of the distribution baseline.

### Drawing and code organization

Python and PySide6 are technology decisions. Using QPainter is a proposal to validate through a prototype, rather than a user-facing behavior requirement. The prototype must demonstrate the vector dial, hands, resizing, and readability at the specified scales. The decision and its limitations must be recorded before finalizing the implementation.

The prototype must also validate switching between the native frame and the isolated circular face on Windows 11 x64, transparency outside the circle, click-through in transparent regions, and preservation of focus, position, and size. It must test native controls, the hiding interval, a menu open outside the window, interaction with always-on-top, and movement between monitors with different scales. RF-06 and RF-08 behavior is established; the implementation technique still requires this validation. If the prototype does not meet the criteria, record the limitation and revise the solution before finalizing it, without silently replacing the native frame with custom controls.

Suggested responsibilities, without prescribing class names:

- **Time source:** provide a consistent local time sample; allow substitution with a controlled source in tests.
- **Calculation:** convert the sample into angles without depending on the graphical interface.
- **Dial:** draw the face and hands from angles and available size.
- **Window and updates:** manage time updates, lifecycle, frame states, the hiding interval, the menu, and session preferences. Frame control must not alter the time source or interrupt clock updates.

In the initial release, size, position, and the “Always on top” and “Keep frame visible” preferences are not persisted across sessions. A new session uses a client area of 320 × 320 and both items unchecked. If persistence is added later, behavior for invalid files and removed monitors must be specified to prevent opening the window outside the visible area.

### Suggested repository structure

The structure below is a development organization guideline, not an application behavior requirement. It preserves the existing `specs/`, `.gitignore`, and `README.md`. Other files and directories should be created as needed, without creating empty modules or complex structures in advance.

```text
clock/
├── specs/
│   ├── spec.md
│   └── clock.svg
├── src/
│   └── clock/
│       ├── __init__.py
│       ├── __main__.py
│       ├── application.py
│       ├── time_source.py
│       ├── angles.py
│       ├── clock_face.py
│       ├── window.py
│       └── resources/
├── tests/
│   ├── unit/
│   └── integration/
├── scripts/
│   ├── build.ps1
│   └── deploy.ps1
├── packaging/
│   ├── clock.spec
│   └── clock.iss
├── requirements/
│   ├── runtime.txt
│   ├── dev.txt
│   └── build.txt
├── docs/
│   ├── development.md
│   └── validation/
├── third_party/
│   └── licenses/
├── pyproject.toml
├── Doxyfile
├── LICENSE
├── .gitignore
└── README.md
```

Suggested responsibilities:

- **`src/clock/`:** application package. `__main__.py` provides the entry point; `application.py` coordinates initialization; `time_source.py` provides time; `angles.py` holds calculations; `clock_face.py` draws the dial; `window.py` manages the window, menu, and frame. File organization may be adjusted without changing the separation of responsibilities required by RNF-06.
- **`src/clock/resources/`:** runtime resources, such as the application icon. The SVG in `specs/` remains a visual reference; it should only be included in the runtime package if the implementation actually uses it. Required resources must be included in packaging and located regardless of the directory from which the user starts the executable.
- **`tests/`:** unit tests for logic and integration tests for the UI and time sources, organized as described in section 6. Tests must import the application package without duplicating production code.
- **`scripts/` and `packaging/`:** PowerShell automation and version-controlled PyInstaller (`clock.spec`) and Inno Setup (`clock.iss`) configurations, as specified in RD-02 and RD-07. Do not store these configurations in `build/`, which is reserved for temporary outputs.
- **`requirements/`:** files with pinned versions for runtime, development/testing, and packaging, including transitive dependencies needed to reproduce the environment. Files may reference each other to avoid conflicting declarations. The exact Python version and external tools, such as Inno Setup and Doxygen, must be documented in `docs/development.md` and checked by the commands that use them.
- **`pyproject.toml`:** package metadata and Python tool configuration. Compatibility ranges declared here do not replace exact versions pinned for build environments.
- **`docs/` and `Doxyfile`:** detailed development instructions and code documentation generation configuration. `docs/validation/` must hold validation and measurement reports associated with the tested version and environment. The README introduces the project, presents the main commands, and links to these documents.
- **`LICENSE` and `third_party/licenses/`:** Clock's own source code is licensed under MIT, as recorded in the root `LICENSE` file. Third-party notices and license texts remain separate. The build must include the root license as `_internal/licenses/CLOCK-LICENSE.txt` alongside the dependency licenses.

Local and generated files must remain outside version control: the virtual environment in `.venv/`, intermediate files in `build/`, the application folder and final artifacts in `dist/`, generated documentation in `docs/_build/`, caches, and temporary test reports. Code, configurations, pinned versions, documentation sources, and final validation reports must be version-controlled. ZIP files, installers, and checksums are release outputs and must not be added to the source history.

The current `.gitignore` already excludes several of these directories but also globally ignores `*.spec`. When implementing packaging, add the exception `!/packaging/clock.spec` after that rule to allow versioning the configuration required by RD-02. Confirm that `packaging/clock.spec` and `packaging/clock.iss` are not ignored before adding them to the repository.

## 6. Validation strategy

Tests must verify behaviors and rules, without requiring a separate test for every trivial method.

| Type | Minimum coverage | Related requirements |
| --- | --- | --- |
| Unit | Angles at 00:00:00, 03:15:30, 06:30:00, 12:00:00, and 23:59:59; equivalence between times 12 hours apart; angles within the defined range. Compare decimal values using an explicit numerical tolerance. | RF-03 |
| Integration with controlled time | One-second advancement; minute and day transitions; forward and backward jumps; changes to the local time supplied by the source; delayed updates without adding increments. | RF-02, RF-04 |
| UI integration | Initial display, updates from a single sample, frame transition rules with controlled timing, cancellation of hiding, keeping the frame visible during menus and operations, checkable items, new-session defaults, and termination through the window or menu. | RF-01, RF-02, RF-06 to RF-08 |
| Windows inspection | Geometry and readability at the specified sizes and scales; native frame and controls; absence of flicker and shifts; transparency and clicks outside the circle; focus and keyboard; menu access by mouse and Shift+F10; always-on-top with and without the frame; minimize/restore; real time/time zone changes in a test environment and sleep/resume. | RF-01 to RF-08, RNF-01 to RNF-04 |
| Distribution validation | Extract the ZIP and run the clock; install per user, launch through the Start menu shortcut, and uninstall; check the optional desktop shortcut. Use a clean Windows 11 x64 environment without Python installed, a standard account, and no network; cover frame states, transparency, the menu, and settings in both distribution formats. Check checksums and script behavior on failures. | RF-01, RF-06 to RF-08, RNF-04, RD-01 to RD-07 |
| Packaged resource measurement | One minute of stabilization, five minutes of idle measurement, and an additional 15-minute stability trial, as described in section 4; record the environment, tool, average CPU usage, sampled private memory peak, and memory time series. | RNF-08 to RNF-10 |

Automated tests must not change the development computer's clock. Real time and time zone changes must only occur in an appropriate test environment, such as a virtual machine. The controlled source covers these scenarios in automation.

## 7. Distribution and project documentation

- **RD-01 — Self-contained package:** generate the Windows 11 x64 application with PyInstaller in `onedir` mode, including the Python interpreter, Qt/PySide6 libraries, required plugins, and application resources. The executable must be named `clock.exe` and open without a console window. Running it must not require a prior Python installation or network access. The ZIP and installer must use the same application folder produced by the build. A portable single-file executable (`onefile`) is outside the scope of this release.
- **RD-02 — Reproducible build:** record and pin exact versions of Python, PySide6, PyInstaller, Inno Setup, and other dependencies and tools, as described in section 5. Version-control the PyInstaller configuration and Inno Setup installation script. Document prerequisites, environment preparation, and commands for running, testing, generating documentation, building, and deploying. The project must allow reproducing the package from these instructions.
- **RD-03 — Declared compatibility:** the initial release supports Windows 11 x64. Record the Windows 11 edition, version, and build number used for package validation. Do not claim validation for an untested environment.
- **RD-04 — Release identification:** identify the package version and record its known limitations. Include notices and licenses required by distributed dependencies.
- **RD-05 — Distribution artifacts:** generate `clock-<version>-windows-x64.zip`, containing the complete portable application folder, and `clock-<version>-windows-x64-setup.exe`, containing the Inno Setup installer. The ZIP must be usable after extraction, without installation. Produce a SHA-256 checksum file for both final artifacts. The version supplied to the scripts must consistently identify the artifacts and installer.
- **RD-06 — Per-user installation:** the installer must install into the current user's profile without requesting administrator privileges and include all files needed for offline use. It must create a Start menu shortcut, offer an optional desktop shortcut, and support uninstallation through Windows mechanisms. Uninstallation must remove the files and shortcuts created by the installer. It must not add automatic startup with Windows.
- **RD-07 — Build and deployment automation:** implement the PowerShell scripts described below. The build must run on Windows with x64 Python. Scripts must check prerequisites and pinned versions, stop on failure, and return a nonzero exit code. A failure in tests, packaging, or installer generation must not be reported as a completed release.

### Scripts and generation workflow

| Planned file | Responsibility |
| --- | --- |
| `scripts/build.ps1` | Accept the release version as a parameter; verify the x64 interpreter and required versions; prepare an isolated virtual environment with pinned dependencies; run automated tests; generate the `onedir` folder with `clock.exe`, dependencies, resources, and licenses. |
| `scripts/deploy.ps1` | Accept the release version as a parameter; invoke the build and proceed only on success; generate a ZIP of the complete folder, compile the installer with Inno Setup, and generate SHA-256 checksums for the final artifacts. |
| `packaging/clock.spec` | PyInstaller configuration: define the application entry point, resources, required plugins, `onedir` mode, and execution without a console. Must be version-controlled in the repository. |
| `packaging/clock.iss` | Inno Setup script: define the version, source files, per-user destination, shortcuts, and uninstallation. Must be version-controlled in the repository and consume the same folder used in the ZIP. |

Example command to be provided when the scripts are implemented:

```powershell
.\scripts\deploy.ps1 -Version 0.1.0
```

In this project, “deploy” means preparing local files for distribution. The script must not publish releases, upload files to external services, or automatically install the application on the development computer. Validation in a clean environment follows artifact generation and must have its results recorded.

Preparing the build environment may require network access to obtain tools and dependencies; installing and running the final artifacts must work offline. PyInstaller and Inno Setup versions must be pinned when preparing and validating the build toolchain. Code signing and automatic updates are outside the scope of the initial release.

Selected tool references: [PyInstaller](https://pyinstaller.org/en/stable/), [Inno Setup command-line compiler](https://jrsoftware.org/inno-setup/documentation/topic_compilercmdline.htm), and [installer privilege configuration](https://jrsoftware.org/inno-setup/documentation/topic_setup_privilegesrequired.htm).

## 8. Completion criteria for the initial release

The initial release is ready for delivery when:

1. Pending technical validations described in section 9 are complete, with decisions and limitations recorded.
2. Functional acceptance criteria and non-functional checks are satisfied in the reference environment.
3. Automated tests pass and manual checks have their results and limitations recorded.
4. Code documentation can be generated and the README contains the procedures described in RD-02.
5. Build and deployment scripts generate the ZIP, installer, and checksums, respecting pinned versions and stopping on failures.
6. The portable package and installer have been validated on Windows 11 x64 without Python installed, including per-user installation, shortcuts, and uninstallation, with compatibility and limitations documented.

## 9. Outstanding items and recommendations

The scope items discussed in this review have been decided. The planned validation activities remain: drawing and native-frame prototypes, compatibility and version pinning of build tools, ZIP and installer validation, and resource measurement. These activities do not reopen product decisions; they must confirm feasibility and record any limitations before delivery.

## 10. Requirements review summary

The original specification established a clear direction but mixed features, technical choices, and future possibilities. This review adds identifiers, verifiable criteria, mathematical conventions, and handling of situations that could lead to inconsistent implementations: time changes, resuming, delayed updates, display scaling, and always-on-top switching.

The initial release platform is Windows 11 x64; package validation in that environment is still required. The initial and minimum sizes and the SVG-based appearance are defined in RF-01 and RF-05, with visual validation still pending. Automatic framing, idle transparency, the context menu with keyboard access, and the absence of persistence are defined in RF-06 to RF-08 and section 5. Native-frame switching and transparency depend on technical prototype validation. The resource budget is defined in RNF-08 to RNF-10 and must be verified in the distributed package using the procedure in section 4.

Packaging is defined as PyInstaller in `onedir` mode, a portable ZIP, and a per-user Inno Setup installer, generated by PowerShell scripts as specified in RD-01 to RD-07. Artifact generation is implemented and packaged startup has passed smoke tests; clean-machine installation and interactive acceptance are still pending, as detailed in section 11.

## 11. Implementation and validation handoff

The 0.1.1 development candidate implements QPainter vector drawing, the session settings, and native region clipping to expose or hide the existing standard Windows frame without recreating the window. Idle backing paint matches the dark outer rim to prevent a white outline at the circular clipping boundary; framed client margins remain white. The implementation uses a 100 ms update timer; automatic hiding is evaluated after the 500 ms delay, subject to that polling cadence and operating-system scheduling.

Build tools are pinned to PyInstaller 6.22.3, Inno Setup 7.1.1, and Doxygen 1.18.0; Python package dependencies are pinned in `requirements/`. The ZIP, installer, and checksums have been generated locally. The installer supports same-version reinstallation and in-place upgrades with a stable application ID and rejects a downgrade over a newer registered version.

See [development instructions](../docs/development.md), [validation status](../docs/validation/0.1.1.md), and [the Windows acceptance checklist](../docs/validation/windows-checklist.md). These records distinguish automated checks from user acceptance. The user reported successful installation and correct clock operation for 0.1.0, with a white rim outline subsequently addressed in 0.1.1. The current implementation status and remaining targeted checks are tracked in the validation report.
