# Windows acceptance checklist

Record the date, Clock version, Windows edition/version/build, processor, RAM,
monitor layout, and display scales. Use a standard Windows 11 x64 account with
no Python installation. Keep the original ZIP, installer, and SHA256SUMS together.
Mark each scenario PASS, FAIL, or NOT TESTED; attach screenshots or notes for failures.

## Package integrity and portable use

1. Calculate SHA-256 for both release artifacts and compare with SHA256SUMS.txt:
   `Get-FileHash .\clock-0.1.1-windows-x64.zip -Algorithm SHA256`.
2. Extract the entire ZIP to a directory containing spaces. Open `clock/clock.exe`.
3. Repeat with the network unavailable. Confirm no Python prompt and no console.
4. Verify immediate correct local time. Compare against the system for 60 seconds;
   displayed time should be less than one second behind while responsive.

## Appearance, frame, and input

1. Verify the white face, black rim/numbers/markers, black hour/minute hands,
   and red second hand against `specs/clock.svg`. Shadows and gradients are optional.
2. Inspect 320 × 320 and 200 × 200 client sizes and a 600 × 400 rectangular client.
   Check readability, circular shape, proportion, and lack of clipping.
3. Move the cursor outside. After the hiding delay, only the circular clock remains.
   Click a visible window behind the clock's transparent corner/margin: it must receive input.
4. Enter the face: the real Windows title bar and border appear without a clock jump.
   Move from the face to the title bar and buttons; the frame must remain usable.
5. Leave and return within 500 ms: hiding is canceled. Leave again: hiding resumes.
6. Move and resize using the native frame, including dragging the cursor outside it.
   Controls remain visible during the operation. Verify no flicker or focus stealing
   merely by hovering over an inactive Clock window.
7. Try these operations near each monitor edge; controls must remain accessible.
8. Minimize, restore, maximize/restore if used, and close. Confirm current time after
   restoration and process termination after closing.

## Menu and settings

1. Right-click the face and inspect the settings, **Set timer**, and **Exit**
   commands. **Cancel timer** appears only during a countdown or its notification.
2. Move the pointer onto the menu outside the window. The frame must stay visible.
3. Enable Always on top; place an ordinary application behind/under the clock.
   Verify topmost behavior with both visible and hidden frames. Disable and retest.
4. Enable Keep frame visible, move the cursor away, and confirm the frame stays.
   Disable it and check automatic hiding resumes.
5. Select Clock through Alt+Tab. Press Shift+F10 with the pointer elsewhere; operate
   the menu by keyboard. Esc closes without changing settings.
6. Choose Exit and confirm there is no remaining Clock process or tray icon.
7. Reopen: 320 × 320, Always on top off, and Keep frame visible off.

For Timer-specific flows, use [the Timer validation report](feature-timer.md),
including its manual sound, focus, sleep, and hibernation checks.

## System events and scaling

1. Inspect at Windows display scales 100%, 150%, and 200%. Repeat resizing and
   frame transitions. Move between monitors with different scales where available.
2. Suspend and resume; confirm the next update displays current time without replay.
3. Lock/unlock the session and verify normal operation afterward.
4. In a VM or other suitable test environment only, change time forward/backward
   and change time zone. Verify the next update follows the system. Do not alter
   your production computer's time merely to run this test.

## Installer and removal

1. Run the setup EXE under a standard account. Installation must not request admin rights.
2. Verify the destination is the current user's profile and the Start menu shortcut works.
3. Verify the optional desktop shortcut is unchecked by default and works when selected.
4. Close Clock. Run the same installer again and confirm it remains usable.
5. When another version is available, test upgrade and downgrade rejection.
6. Uninstall through Windows Installed apps. Verify installed files and created
   shortcuts are removed. No automatic startup entry should have been added.
7. The portable ZIP is independent of the installer; do not expect uninstalling the
   installed copy to delete a separately extracted portable folder.

## Resource measurements

Run the packaged clock, then use a development machine with the pinned measurement
tool to sample it. Python/psutil are measurement tools, not runtime dependencies.
Use a matching local Windows test environment for definitive measurements.

```powershell
$clockProcess = Start-Process .\dist\clock\clock.exe -PassThru
.\.venv\Scripts\python.exe scripts/measure_resources.py --pid $clockProcess.Id --output docs/validation/idle.csv
```

This waits 60 seconds and samples for 300 seconds. Keep the clock visible, cursor
outside, and other applications idle. CPU average must be <= 1% of total capacity;
private bytes must be <= 200,000,000. JSON contains the metrics; CSV contains samples.

For stability, after warmup run an additional 900 seconds. Repeat a cycle every
minute: open/close the menu, show/hide the frame, toggle both preferences on and
off, then leave the clock idle for the rest of the minute. Record deviations.

```powershell
.\.venv\Scripts\python.exe scripts/measure_resources.py --pid $clockProcess.Id --duration 900 --warmup 60 --output docs/validation/stability.csv
```

Check the private-memory limit and review the series for persistent growth after
equivalent cycles. Interaction CPU spikes are not subject to the idle CPU limit.
Record the outcome in a versioned report; the script does not automatically certify
the memory plateau or UI acceptance.
