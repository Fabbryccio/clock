# Timer feature specification

## 1. Assumptions

This document complements and depends on the main application specification, [spec.md](spec.md). Its scope is limited to defining requirements for the new Timer feature.

The main specification remains the baseline for shared application requirements and constraints. This document describes an extension beyond the initial release scope defined there; it does not change that release's scope. Any Timer-specific changes to existing requirements must be explicitly identified as this specification evolves.

## 2. Purpose

Add and manage a single countdown timer in the Clock application. Users must be able to set its duration in minutes through the context menu, replace a running countdown, and receive a notification when it finishes.

This document defines the feature's behavior as a basis for implementation and validation. Remaining open decisions are listed in section 4.

## 3. Functional Requirements

### TIMER-RF-01 — Start without a timer

The application must start without an active countdown or completion notification. Timers must not be restored from a previous session.

**Acceptance:** launching or reopening the application does not start a countdown or notification.

### TIMER-RF-02 — Set the duration through the context menu

The existing context menu must include a **Set timer** command. Selecting it must open a popup dialog containing a labeled input field for the duration in minutes, an **OK** button, and a **Cancel** button. The allowed values are the integers from 1 to 360, inclusive; zero, negative numbers, fractions, and values above 360 must not be accepted.

The command must be available through the existing right-click menu and its keyboard access defined in the main specification. Each time the dialog opens, the field must initially contain **30** minutes, including when replacing a running timer.

Selecting **OK** or pressing **Enter** must validate the input. A valid duration must close the dialog and start or replace the countdown. Invalid input, including an empty field, must keep the dialog open and display a red explanatory message directly below the field, within the same dialog. The message must explain the applicable problem, such as a missing value, a non-integer value, or a value outside the 1–360 range. The entered value must remain available for correction, and no countdown may be started or replaced by a failed validation. No validation error is shown on initial opening; validation feedback is triggered by **OK** or **Enter**.

Selecting **Cancel**, pressing **Esc**, or closing the dialog with its **X** button must always close it without starting or replacing a countdown, even when the input is invalid or an error message is visible. These actions cancel only the input dialog, not an existing countdown, and restore interaction with the clock.

The dialog must be modal to the clock window. While it is open, the user must not be able to interact with the clock face, its context menu, or its native frame controls, including moving, resizing, minimizing, or closing the clock through that frame. Other applications must remain available for normal interaction. Only one duration dialog may be open at a time.

The clock must remain in the interacting appearance defined in RF-06 of the main specification throughout the dialog's lifetime: the native frame and title bar remain visible, and margins outside the circular dial remain white, regardless of cursor position. This appearance does not enable interaction with the clock while the modal dialog is open. When the dialog closes, normal frame rules resume: **Keep frame visible** remains effective; otherwise, keep the frame visible while the cursor is over the clock window or another interaction requires it, and start the standard 500 ms hiding delay when the cursor is outside and no other interaction requires the frame. Opening or closing the dialog must not change the frame preference.

Opening the dialog must not start, restart, or pause an existing countdown. The clock must continue displaying and updating the current local time, and any running countdown must continue to elapse while the dialog is open, including while validation errors are displayed. Modality must block user interaction with the clock without blocking its updates.

If the running countdown expires while the duration dialog is open, the application must automatically close that dialog with the same effect as **Cancel** when the completion notification starts. Any unconfirmed input, including invalid input and validation feedback, must be discarded without starting a replacement countdown. The completed timer's notification must proceed normally, and clock interaction and normal frame rules must resume.

Selecting **Set timer** after a completion notification has begun must open the normal duration dialog, initially containing **30**. Opening the dialog or submitting invalid input must not stop, pause, or restart the notification or its 60-second timeout. Confirming a valid duration with **OK** or **Enter** must immediately end the notification and start the new countdown from confirmation. Selecting **Cancel**, pressing **Esc**, or closing the dialog with **X** must leave the notification running for the remainder of its original notification period. If that period expires while this dialog is open, the notification must stop normally while the dialog remains open and usable; subsequent cancellation must not restore the expired notification.

**Acceptance — configuration during notification:** open **Set timer** during an alert and verify that the notification continues behind the modal dialog. Test invalid input and each dialog-cancellation path without resetting the timeout. Confirm a valid duration and verify immediate termination of sound and flashing, restoration of the white dial, and display of the new countdown. Let the notification timeout occur with the dialog open and verify that it remains usable and can still confirm a new timer or be canceled without restoring the old alert.

**Acceptance:** verify that each opening starts with 30 minutes and offers the minutes field, **OK**, and **Cancel**. Confirming 1 or 360 through either **OK** or **Enter** closes the dialog and starts the corresponding countdown. Submitting an empty field, non-integer, zero, negative number, or value above 360 keeps the dialog open with red explanatory text below the field, preserves the entered value for correction, and does not start or replace a countdown. Correcting the input and confirming must succeed. Test **Cancel**, **Esc**, and **X** with valid and invalid input, including after a validation error: each closes only the dialog and restores clock interaction. While the dialog is open, clock and countdown updates continue, clock interactions and frame controls are blocked, a second duration dialog cannot be opened, and other applications remain usable. Move the cursor outside both windows for longer than 500 ms and verify that the clock frame remains visible while the dialog is open. After confirmation or cancellation, verify that normal frame rules resume without changing **Keep frame visible**.

### TIMER-RF-03 — Maintain only one timer and allow replacement

The application must maintain at most one countdown. Selecting **Set timer** while a countdown is running must allow the user to choose another duration using the same input flow. Confirming a valid duration must replace the previous countdown and start the full newly selected duration from confirmation, even when the selected value matches the previous one. Durations must not be added together or queued.

**Acceptance:** replacing a running timer with 10 minutes starts a fresh 10-minute countdown; the previous countdown cannot trigger a later notification.

### TIMER-RF-04 — Notify the user on completion

When the countdown reaches zero, it must stop counting and start a completion notification. The completed countdown must not restart automatically or generate repeated completion notifications after its notification ends.

If the context menu is open when the countdown reaches zero, the application must automatically close it without activating any menu command, then start the completion notification immediately. No further user action is required. Normal frame visibility rules resume after the menu closes. This automatic closure does not dismiss or delay the notification and must not start or replace a countdown.

The notification must combine both of the following for the notification period:

- A visual signal that alternates the circular dial background between white (**#FFFFFF**) and gold (**#FFD700**). The clock hands, numbers, markers, and rim remain visible, and the clock continues displaying the current local time.
- Looping playback of the Windows sound file **Alarm01.wav**, located in the Windows **Media** directory (normally `%WINDIR%\Media\Alarm01.wav`). The file must be resolved from the actual Windows directory rather than assuming a fixed drive or installation path.

The visual change is a Timer-specific exception to the white dial defined in RF-01 of the main specification. It applies only while the completion notification is active; it does not change the window margins or transparency rules. References to yellow in this specification mean gold **#FFD700**.

The visual notification must use a repeating 2-second cycle: 1 second of yellow followed by 1 second of white, starting with yellow. Audio playback must start when the notification starts, play the complete **Alarm01.wav** file, and repeat it until the notification ends. Audio repetition follows the file's own duration and must not be cut into the previously proposed beep/silence intervals or synchronized to each visual cycle. Dismissal, the 60-second notification timeout, or application exit must stop playback immediately without waiting for the file or current visual cycle to finish.

The Windows sound file replaces the generated beep and its pitch, timbre, and pulse-duration requirements. Universal audibility across all users and age groups is not an acceptance requirement.

Audio playback must follow the current Windows output volume and applicable mixer volume and mute settings. The application must not change those settings, unmute sound, or increase the volume automatically. If output is muted or unavailable, the visual notification and its normal dismissal and timeout behavior must continue without interruption.

The application must not provide separate controls or preferences for enabling, disabling, or adjusting the visual and audible notification channels. Both channels must be used together whenever audio is available and not muted by Windows. Sound level and muting are controlled through Windows; no additional notification settings are required in the application.

**Acceptance:** reaching zero starts a single completion notification with both visual and audible signals while the clock remains responsive and continues displaying the current time. Let the countdown expire with the context menu open: verify that the menu closes automatically without activating a command and that the notification starts immediately. Verify the 1-second yellow / 1-second white cycle and looping playback of the complete Windows **Alarm01.wav** file independently of that cycle. Verify immediate audio interruption on dismissal, timeout, and exit, including partway through the file. Verify that playback follows changes to system volume and applicable mixer settings without modifying them. With sound muted or unavailable, including a missing or unreadable sound file, verify that the visual notification still runs and can be dismissed or end automatically.

### TIMER-RF-05 — End the notification manually or automatically

A left-click on the clock face or rim must immediately end the active completion notification. A right-click must open the normal context menu, including **Cancel timer**, without dismissing or restarting the notification. Selecting **Cancel timer** must immediately end the notification. Merely opening or closing the menu must not reset the 60-second notification period.

Minimizing the clock while a completion notification is active must immediately dismiss that notification with the same effect as a left-click on the dial or **Cancel timer**. Sound and flashing must stop, the displayed **0** must be removed, and the temporary above-window override must end. The clock must remain minimized until the user restores it; restoring it must not restart the dismissed notification. Minimizing during a running countdown must not cancel or pause that countdown.

**Acceptance — minimization during notification:** minimize the clock during an alert and verify immediate termination of sound and flashing and removal of the temporary above-window override. Verify that the clock stays minimized and that restoring it shows the normal white dial without **0**, resumed playback, or another notification from the completed countdown. Separately, verify that minimizing during a countdown leaves it running and that its eventual completion restores the clock as defined in TIMER-RF-09.

All context-menu commands must remain enabled and retain their normal behavior during the notification. **Set timer** opens the duration dialog as defined in TIMER-RF-02, **Always on top** and **Keep frame visible** apply their normal settings without dismissing the notification, **Cancel timer** dismisses it, and **Exit** closes the application and stops all timer activity. Clicks used to select menu commands must not be treated as left-click dismissal on the dial. If the notification times out while a reopened context menu is still open, the menu must remain open and usable, with **Cancel timer** removed because no countdown or notification remains active; other commands retain their normal behavior.

**Acceptance — menu during notification:** reopen the context menu during an alert and verify that all commands are enabled and behave as described above. Let the notification timeout occur with the menu open: sound and flashing stop, **0** disappears, and the menu remains usable with **Cancel timer** absent.

There must be no dedicated keyboard shortcut for dismissing the completion notification, whether local or global. **Esc** must not dismiss the notification; it retains its normal behavior of closing the context menu or canceling the duration dialog. Standard keyboard navigation and activation of context-menu commands remain available as required by the main specification.

If the user does not dismiss the notification, it must end automatically 60 seconds after it starts. Ending the notification must stop all its visual and audible signals, restore the normal white dial, and remove the displayed **0**. No countdown remains active after completion unless the user explicitly starts another one.

**Acceptance:** verify immediate dismissal by left-click and **Cancel timer** in separate trials. Verify that right-click opens the menu with **Cancel timer** while the notification continues, and that closing the menu without choosing a command does not dismiss or restart it. Press **Esc** with the clock focused and with its context menu open: the notification must continue, and an open menu must close normally. Verify automatic dismissal at the 60-second limit. In every dismissal path, sound and flashing stop and the **0** disappears. Let a countdown expire with the duration dialog open, testing both valid unconfirmed input and invalid input with an error visible: the dialog closes as canceled, no replacement countdown starts, and the completion notification begins normally.

### TIMER-RF-06 — Cancel all timer activity when the application closes

Closing the application, including through **Exit**, must cancel any running countdown and stop any active completion notification. No Timer-related process, countdown, or sound may continue in the background after the application exits.

**Acceptance:** close the application during a countdown and during a completion notification. In both cases, the process terminates, no subsequent sound playback or completion notification occurs, and reopening starts without a timer.

### TIMER-RF-07 — Display the remaining time on the dial

While a countdown is running, its remaining time must be displayed on the clock face as a single integer representing total remaining minutes, without seconds, an hours component, or a unit suffix. Positive remaining durations must be rounded up to the next whole minute: for example, 30:00 and 29:59 remaining both display **30**, 29:00 displays **29**, and the final positive minute displays **1**. The display must update whenever the remaining whole-minute value decreases, including while the duration dialog is open. It must show **0** when the countdown reaches zero and throughout the completion notification.

The text must be horizontally centered on the dial. Its visual center must be placed at the vertical midpoint between the dial center and the visual center of the hour numeral **6**, so that it sits below the center and above **6**. The text must use Arial at approximately 50% of the size used for the clock's hour numerals and scale with the dial when the window is resized.

The remaining-time text must be red **#C81022**, matching the second hand, both during countdown and when displaying **0** during notification. It must appear as part of the dial, drawn above its background and below all clock hands and the center cap. The hands must pass over and may temporarily obscure the text, rather than the text covering the hands.

Replacing the countdown must immediately update the display to the new duration. No remaining-time text is shown on application startup, after countdown cancellation, or after the completion notification ends.

**Acceptance:** start and replace a countdown and verify that the display shows total minutes, including values above 59, with no seconds or unit suffix. Verify the 30:00 → 29:59 → 29:00 examples, the final positive minute displaying **1**, and **0** throughout the completion notification. Check horizontal centering, vertical midpoint placement, Arial font, and relative text size at the minimum and initial window sizes and after resizing. Verify that hands are drawn over the remaining-time text when they cross it. Cancel the countdown or end its completion notification and verify that the text disappears.

### TIMER-RF-08 — Cancel a timer or its notification through the context menu

While a countdown is running or its completion notification is active, the existing context menu must include a **Cancel timer** command, available by right-clicking the clock and through the same keyboard access as the other menu commands. The command must be absent when neither a countdown nor a completion notification is active.

Selecting **Cancel timer** during a countdown must immediately stop and discard that countdown and remove its remaining-time display. A canceled countdown must not trigger a completion notification. Selecting the same command during a completion notification must immediately stop that notification as defined in TIMER-RF-05. This command is distinct from **Cancel** in the duration dialog, which only dismisses that dialog and preserves the existing countdown.

The Timer feature must not offer pause or resume controls.

**Acceptance:** verify that **Cancel timer** appears while a countdown or completion notification is active and is absent otherwise. Activate it by mouse and keyboard in separate trials during both states. Verify that countdown cancellation removes its display and prevents any notification at its former deadline; notification cancellation stops sound and flashing and removes **0**. The command must disappear after cancellation. Verify that no pause or resume commands are offered.

### TIMER-RF-09 — Make the clock visible when notification starts

When a completion notification starts, the application must restore the clock if it is minimized and place it temporarily above ordinary windows without activating it or taking keyboard focus from the user's current application. The clock must preserve its position and size, using its previous restored geometry if it was minimized.

The temporary above-window behavior must remain effective during the notification without changing the **Always on top** preference or its menu check mark. When the notification ends, including by confirmation of a new timer, the application must remove this temporary override and apply the current **Always on top** preference, including any changes the user made during the notification.

The clock must remain restored after the notification ends; it must not automatically return to its previously minimized state. The exception is user-requested minimization during the notification: this must dismiss the notification and leave the clock minimized, as defined in TIMER-RF-05. Normal frame visibility rules remain applicable.

The Timer feature must not request additional taskbar attention signals, such as flashing the taskbar button or adding a notification badge. Automatic window restoration, temporary above-window behavior, dial flashing, and sound provide the notification defined by this specification.

Visibility is required over ordinary desktop windows; it is not guaranteed over Windows secure desktops, exclusive full-screen applications, or all competing topmost windows. The notification must not bypass Windows focus restrictions.

**Acceptance:** start notification with the clock minimized and, separately, covered by an ordinary application receiving keyboard input. Verify that the clock becomes visible at its previous restored position and size while keyboard focus stays in the other application. Verify temporary above-window behavior with **Always on top** both off and on, and confirm that the preference and check mark are not changed automatically. Change the preference during notification and verify that the latest value takes effect when the notification ends. Verify that the clock remains restored afterward, including after the 60-second timeout and confirmation of a new timer. Validate restoration and focus preservation in the Windows prototype; record any platform limitations observed.

### TIMER-RF-10 — Measure elapsed awake time independently of wall-clock time

The countdown must measure elapsed time using a monotonic time source that excludes system sleep and hibernation. Changes to the Windows date, time, time zone, daylight saving settings, or time synchronization must not change the remaining duration or trigger completion. The analog clock must continue to follow Windows local time as required by the main specification.

During sleep or hibernation, the countdown must pause automatically and resume with its remaining duration when the system wakes, provided the same application session is restored. The application must not schedule wake timers, wake the system for notification, or prevent normal sleep or hibernation. This automatic suspension behavior does not introduce user-accessible pause or resume controls. For example, a timer with 10 minutes remaining before a 2-hour sleep must still have approximately 10 minutes remaining on resume and must not issue an immediate completion notification because of the sleeping interval.

Remaining duration must be calculated from elapsed time, not by subtracting a fixed amount per UI callback. Delayed callbacks or temporary UI blockage while the system is awake must not pause the countdown or accumulate drift; on the next update, the display and completion state must reflect actual elapsed awake time. Completion must be notified only once.

For consistency, the 60-second completion-notification timeout must also exclude sleep and hibernation. If the system sleeps during notification, its remaining notification period resumes on waking, without replaying missed visual cycles or queuing sound repetitions. No notification is delivered while the system is asleep. The application must continue to follow the close-and-cancel behavior of TIMER-RF-06; shutdown or a new application session must not restore a timer.

Windows **QueryUnbiasedInterruptTime** provides a suitable elapsed-time source because it excludes sleep and hibernation and is unaffected by wall-clock adjustments. This is an implementation option, not a requirement to use a specific API. See [Microsoft documentation](https://learn.microsoft.com/en-us/windows/win32/api/realtimeapiset/nf-realtimeapiset-queryunbiasedinterrupttime).

**Acceptance:** change system time forward and backward and change the time zone during a countdown: remaining duration must continue according to elapsed awake time while the analog clock reflects local time. Test sleep and hibernation with a partially elapsed countdown and verify that the sleeping interval is excluded, no wake-up is requested, and the countdown resumes rather than notifying immediately. Delay UI callbacks while awake and verify that the countdown catches up without drift or duplicate notifications. Suspend during an active notification and verify that its remaining timeout resumes without replayed signals. Record any suspension scenarios unavailable in the test environment.

## 4. Open Points

There are currently no open points. New questions may be added here as the specification evolves.
