"""Clock window, native framing, context menu, and update lifecycle."""

import time
import ctypes
from ctypes import wintypes

from PySide6.QtCore import QEvent, QPoint, QRectF, QTimer, Qt
from PySide6.QtGui import QAction, QColor, QKeySequence, QPainter
from PySide6.QtWidgets import QDialog, QMenu, QWidget

from clock.angles import calculate_angles
from clock.clock_face import OUTER_RIM_COLOR, clock_icon, draw_clock
from clock.frame_policy import FramePolicy
from clock.countdown import Countdown, TimerState
from clock.native_window import NativeWindow, native_message
from clock.time_source import SystemTimeSource, TimeSource
from clock.timer_dialog import TimerDialog
from clock.timer_platform import AlarmSound, AwakeTimeSource


class ClockWindow(QWidget):
    """Display current local time with an automatically clipped native frame."""

    def __init__(self, time_source: TimeSource | None = None,
                 countdown: Countdown | None = None, alarm: AlarmSound | None = None) -> None:
        """Create an initially 320 × 320 clock with session-only preferences.

        @param time_source Optional controlled clock for deterministic tests.
        @param countdown Optional countdown with a controlled elapsed-time source.
        @param alarm Optional audio adapter for tests without audible playback.
        """
        super().__init__()
        self.time_source = time_source if time_source is not None else SystemTimeSource()
        self.policy = FramePolicy()
        self.angles = calculate_angles(self.time_source.now())
        self._native: NativeWindow | None = None
        self._applied_visibility: bool | None = None
        self.countdown = countdown if countdown is not None else Countdown(AwakeTimeSource().now)
        self.alarm = alarm if alarm is not None else AlarmSound()
        self.duration_dialog: TimerDialog | None = None
        self._timer_state = TimerState.IDLE
        self._timer_display: tuple[int | None, bool] = (None, False)
        self._closing = False
        self._restoring_notification = False
        self.setWindowTitle("Clock")
        self.setWindowIcon(clock_icon())
        self.setMinimumSize(200, 200)
        self.resize(320, 320)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.menu = QMenu(self)
        self.top_action = self.menu.addAction("Always on top")
        self.top_action.setCheckable(True)
        self.top_action.toggled.connect(self.set_always_on_top)
        self.frame_action = self.menu.addAction("Keep frame visible")
        self.frame_action.setCheckable(True)
        self.frame_action.toggled.connect(self.set_keep_frame_visible)
        self.menu.addSeparator()
        self.set_timer_action = self.menu.addAction("Set timer")
        self.set_timer_action.triggered.connect(self.open_timer_dialog)
        self.cancel_timer_action = self.menu.addAction("Cancel timer")
        self.cancel_timer_action.setVisible(False)
        self.cancel_timer_action.triggered.connect(self.cancel_timer)
        self.menu.addSeparator()
        self.exit_action = self.menu.addAction("Exit")
        self.exit_action.triggered.connect(self.close)
        self.menu.aboutToShow.connect(self._menu_opened)
        self.menu.aboutToHide.connect(self._menu_closed)
        self.menu_action = QAction(self)
        self.menu_action.setShortcut(QKeySequence("Shift+F10"))
        self.menu_action.triggered.connect(self.open_menu)
        self.addAction(self.menu_action)
        self.timer = QTimer(self)
        self.timer.setInterval(100)
        self.timer.timeout.connect(self.refresh)

    def refresh(self) -> None:
        """Update wall time, countdown, and frame; repaint only on visual changes."""
        if self._closing:
            return
        self._sync_countdown()
        angles = calculate_angles(self.time_source.now())
        if angles != self.angles:
            self.angles = angles
            self.update()
        if self._native is not None and not self.isMinimized():
            visible = self.policy.evaluate(time.monotonic(), self._native.is_hovered())
            self._apply_frame(visible)

    def _sync_countdown(self) -> None:
        display = self.countdown.refresh()
        previous = self._timer_state
        current = self.countdown.state
        # Publish before closing child windows: their signals can reenter refresh.
        self._timer_state = current
        self.cancel_timer_action.setVisible(current is not TimerState.IDLE)
        if previous is not current:
            if previous is TimerState.NOTIFYING:
                self.alarm.stop()
                if self._native is not None:
                    self._native.set_topmost(self.top_action.isChecked())
            if current is TimerState.NOTIFYING:
                self.menu.close()
                if self.duration_dialog is not None:
                    self.duration_dialog.reject()
                if self._native is not None:
                    self._restoring_notification = True
                    try:
                        self._native.show_notification()
                    finally:
                        self._restoring_notification = False
                self.alarm.start()
        if display != self._timer_display:
            self._timer_display = display
            self.update()

    def open_timer_dialog(self) -> None:
        """Open one window-modal duration dialog while clock updates continue."""
        if self.duration_dialog is not None or self._closing:
            return
        self.menu.close()
        self.policy.dialog_open = True
        dialog = TimerDialog(self)
        self.duration_dialog = dialog
        dialog.finished.connect(self._duration_finished)
        self.refresh()
        # Completion can reject this dialog during refresh before it is shown.
        if self.duration_dialog is dialog:
            dialog.open()

    def _duration_finished(self, result: int) -> None:
        dialog = self.duration_dialog
        self.duration_dialog = None
        self.policy.dialog_open = False
        if dialog is not None:
            if not self._closing and result == QDialog.DialogCode.Accepted:
                self.countdown.start(dialog.minutes)
            dialog.deleteLater()
        self.refresh()

    def cancel_timer(self) -> None:
        """Cancel the current countdown or immediately dismiss its notification."""
        self.countdown.cancel()
        self.refresh()

    def _apply_frame(self, visible: bool, force: bool = False) -> None:
        if self._native is not None and (force or visible != self._applied_visibility):
            self._native.set_frame_visible(visible)
            self._applied_visibility = visible
            self.update()

    def set_always_on_top(self, enabled: bool) -> None:
        """Apply the checked setting without changing focus or geometry."""
        if self._native is not None:
            self._native.set_topmost(enabled or self.countdown.state is TimerState.NOTIFYING)

    def set_keep_frame_visible(self, enabled: bool) -> None:
        """Enable persistent framing for this session, or resume automatic mode."""
        self.policy.keep_visible = enabled
        self.refresh()

    def _menu_opened(self) -> None:
        self.policy.menu_open = True
        self.refresh()

    def _menu_closed(self) -> None:
        self.policy.menu_open = False
        self.refresh()

    def open_menu(self, position: QPoint | None = None) -> None:
        """Open the shared settings menu with the native frame visible.

        @param position Optional global logical position; defaults to dial center.
        """
        if self.menu.isVisible() or self.duration_dialog is not None or self._closing:
            return
        self.policy.menu_open = True
        self.refresh()
        self.menu.popup(position if isinstance(position, QPoint)
                        else self.mapToGlobal(self.rect().center()))

    def contextMenuEvent(self, event) -> None:
        """Handle mouse and keyboard context requests through the same menu."""
        self.open_menu(event.globalPos())
        event.accept()

    def keyPressEvent(self, event) -> None:
        """Also handle the menu key sequence directly when receiving key events."""
        if event.key() == Qt.Key.Key_F10 and event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            self.open_menu()
            event.accept()
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event) -> None:
        """Dismiss alerts on left-click inside the face or rim, excluding margins."""
        offset = event.position() - self.rect().center()
        radius = min(self.width(), self.height()) / 2
        if (event.button() == Qt.MouseButton.LeftButton
                and self.duration_dialog is None
                and self.countdown.state is TimerState.NOTIFYING
                and offset.x() ** 2 + offset.y() ** 2 <= radius ** 2):
            self.cancel_timer()
        super().mousePressEvent(event)

    def changeEvent(self, event) -> None:
        """Treat user minimization during an alert as notification dismissal."""
        super().changeEvent(event)
        if (event.type() == QEvent.Type.WindowStateChange
                and hasattr(self, "countdown") and self.isMinimized()
                and not self._restoring_notification
                and self.countdown.state is TimerState.NOTIFYING):
            self.cancel_timer()

    def showEvent(self, event) -> None:
        """Attach to the existing HWND and immediately synchronize time and region."""
        super().showEvent(event)
        if self._native is None:
            self._native = NativeWindow(int(self.winId()))
        self._apply_frame(self.policy.visible, force=True)
        self.refresh()
        self.timer.start()

    def resizeEvent(self, event) -> None:
        """Rebuild the physical clipping region after resizing or DPI changes."""
        super().resizeEvent(event)
        if hasattr(self, "policy"):
            QTimer.singleShot(0, self._refresh_region)

    def _refresh_region(self) -> None:
        if self.isVisible() and not self.isMinimized():
            self._apply_frame(self.policy.visible, force=True)

    def nativeEvent(self, event_type, message):
        """Keep controls exposed for native interactive move and resize loops."""
        if hasattr(self, "policy") and self._native is not None:
            number = native_message(message)
            if number in (0x0231, 0x0232):  # WM_ENTERSIZEMOVE / WM_EXITSIZEMOVE
                self.policy.moving = number == 0x0231
                self.refresh()
            elif number == 0x02E0:  # WM_DPICHANGED; resizeEvent handles WM_SIZE
                QTimer.singleShot(0, self._refresh_region)
            elif number == 0x0218:  # WM_POWERBROADCAST
                power_event = ctypes.cast(int(message), ctypes.POINTER(wintypes.MSG)).contents.wParam
                if power_event == 4:  # PBT_APMSUSPEND
                    self.alarm.stop()
                elif power_event in (7, 18):  # PBT_APMRESUMESUSPEND / RESUMEAUTOMATIC
                    self.refresh()
                    if self.countdown.state is TimerState.NOTIFYING:
                        self.alarm.start()
        return False, 0

    def paintEvent(self, event) -> None:
        """Paint the dial over a backing color appropriate to the native region."""
        painter = QPainter(self)
        # The native circular region reaches slightly beyond the antialiased
        # outer ellipse. A white backing would leak into its exposed edge.
        # Idle backing matches the rim; Windows clips all exterior pixels.
        background = (Qt.GlobalColor.white if self._applied_visibility
                      else QColor(OUTER_RIM_COLOR))
        painter.fillRect(self.rect(), background)
        draw_clock(painter, QRectF(self.rect()), self.angles, *self._timer_display)
        painter.end()

    def closeEvent(self, event) -> None:
        """Stop all update activity and close the child menu before exiting."""
        self.timer.stop()
        self._closing = True
        self.countdown.cancel()
        self.alarm.stop()
        self.menu.close()
        if self.duration_dialog is not None:
            self.duration_dialog.reject()
        self._native = None
        super().closeEvent(event)
