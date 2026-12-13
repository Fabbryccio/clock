"""Timer UI lifecycle tests with controlled awake time and silent audio doubles."""

import ctypes
from ctypes import wintypes
from datetime import datetime
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QDialogButtonBox, QWidget

from clock.angles import HandAngles
from clock.clock_face import draw_clock
from clock.countdown import Countdown, TimerState
from clock.window import ClockWindow


@pytest.fixture
def setup_timer(qtbot):
    now = [100.0]
    wall_time = Mock()
    wall_time.now.return_value = datetime(2026, 12, 13, 3, 15, 30)
    sound = Mock()
    window = ClockWindow(wall_time, Countdown(lambda: now[0]), sound)
    qtbot.addWidget(window)
    window.show()
    window.timer.stop()
    return window, now, sound, wall_time


def expire(window, now):
    window.countdown.start(1)
    window.refresh()
    now[0] += 60
    window.refresh()


@pytest.mark.parametrize("text", ["", "0", "-1", "361", "1.5", "abc", "9" * 5000])
def test_inline_validation_and_unconditional_escape(setup_timer, qtbot, text):
    window, _, _, _ = setup_timer
    window.open_timer_dialog()
    dialog = window.duration_dialog
    assert dialog.input.text() == "30"
    assert dialog.windowModality() == Qt.WindowModality.WindowModal
    assert not dialog.error.isVisible()
    dialog.input.setText(text)
    qtbot.keyClick(dialog.input, Qt.Key.Key_Return)
    assert window.duration_dialog is dialog
    assert dialog.error.isVisible()
    assert dialog.input.text() == text[:32767]
    assert window.countdown.state is TimerState.IDLE
    qtbot.keyClick(dialog, Qt.Key.Key_Escape)
    assert window.duration_dialog is None
    assert not window.policy.dialog_open


@pytest.mark.parametrize("text, minutes", [("1", 1), ("360", 360), ("30", 30), ("00030", 30)])
def test_confirmation_and_initial_value_on_reopening(setup_timer, qtbot, text, minutes):
    window, _, _, _ = setup_timer
    window.open_timer_dialog()
    dialog = window.duration_dialog
    dialog.input.setText(text)
    qtbot.mouseClick(dialog.buttons.button(QDialogButtonBox.StandardButton.Ok),
                     Qt.MouseButton.LeftButton)
    assert window.duration_dialog is None
    assert window._timer_display == (minutes, False)
    assert window.cancel_timer_action.isVisible()
    window.open_timer_dialog()
    assert window.duration_dialog.input.text() == "30"


def test_countdown_expiry_closes_popup_and_notification_timeout_preserves_new_popup(setup_timer):
    window, now, sound, wall_time = setup_timer
    window.countdown.start(1)
    window.refresh()
    window.open_timer_dialog()
    window.duration_dialog.input.setText("bad")
    window.duration_dialog.accept()
    wall_time.now.return_value = datetime(2030, 1, 1)
    window.refresh()
    assert window._timer_display == (1, False)
    now[0] += 60
    window.refresh()
    assert window.duration_dialog is None
    assert window.countdown.state is TimerState.NOTIFYING
    sound.start.assert_called_once()
    window.open_timer_dialog()
    dialog = window.duration_dialog
    now[0] += 60
    window.refresh()
    assert window.duration_dialog is dialog
    assert dialog.isVisible()
    assert window.countdown.state is TimerState.IDLE
    sound.stop.assert_called_once()
    dialog.input.setText("2")
    dialog.accept()
    assert window._timer_display == (2, False)


@pytest.mark.parametrize("dismiss", ["reject", "close", "escape", "cancel"])
def test_cancel_popup_during_alert_preserves_original_timeout(setup_timer, qtbot, dismiss):
    window, now, sound, _ = setup_timer
    expire(window, now)
    window.open_timer_dialog()
    dialog = window.duration_dialog
    now[0] += 59
    if dismiss == "escape":
        qtbot.keyClick(dialog, Qt.Key.Key_Escape)
    elif dismiss == "cancel":
        qtbot.mouseClick(dialog.buttons.button(QDialogButtonBox.StandardButton.Cancel),
                         Qt.MouseButton.LeftButton)
    else:
        getattr(dialog, dismiss)()
    assert window.countdown.state is TimerState.NOTIFYING
    sound.stop.assert_not_called()
    now[0] += 1
    window.refresh()
    assert window.countdown.state is TimerState.IDLE


def test_confirm_new_timer_stops_alert_and_applies_latest_topmost_preference(setup_timer):
    window, now, sound, _ = setup_timer
    expire(window, now)
    window._native.set_topmost = Mock()
    window.top_action.setChecked(True)
    window.top_action.setChecked(False)
    window._native.set_topmost.assert_called_with(True)
    window.open_timer_dialog()
    window.duration_dialog.accept()
    assert window._timer_display == (30, False)
    sound.stop.assert_called_once()
    window._native.set_topmost.assert_called_with(False)


def test_menu_closes_on_expiry_but_remains_on_alert_timeout(setup_timer):
    window, now, _, _ = setup_timer
    window.countdown.start(1)
    window.refresh()
    window.open_menu()
    now[0] += 60
    window.refresh()
    assert not window.menu.isVisible()
    window.open_menu()
    assert window.menu.isVisible()
    assert all(action.isEnabled() for action in window.menu.actions())
    assert window.cancel_timer_action.isVisible()
    now[0] += 60
    window.refresh()
    assert window.menu.isVisible()
    assert not window.cancel_timer_action.isVisible()


def test_left_click_cancel_menu_and_escape_behaviors(setup_timer, qtbot):
    window, now, sound, _ = setup_timer
    expire(window, now)
    qtbot.keyClick(window, Qt.Key.Key_Escape)
    assert window.countdown.state is TimerState.NOTIFYING
    window.open_menu()
    qtbot.keyClick(window.menu, Qt.Key.Key_Escape)
    assert window.countdown.state is TimerState.NOTIFYING
    qtbot.mouseClick(window, Qt.MouseButton.LeftButton, pos=window.rect().center())
    assert window.countdown.state is TimerState.IDLE
    sound.stop.assert_called_once()
    expire(window, now)
    window.cancel_timer_action.trigger()
    assert window._timer_display == (None, False)


def test_dialog_holds_frame_and_blocks_second_dialog(setup_timer):
    window, _, _, _ = setup_timer
    window.open_timer_dialog()
    dialog = window.duration_dialog
    window.open_timer_dialog()
    window.open_menu()
    assert window.duration_dialog is dialog
    assert not window.menu.isVisible()
    window._native.user.IsWindowEnabled.argtypes = [wintypes.HWND]
    window._native.user.IsWindowEnabled.restype = wintypes.BOOL
    assert not window._native.user.IsWindowEnabled(int(window.winId()))
    assert window.policy.evaluate(10000, False)
    assert window.policy.evaluate(20000, False)
    window._native.is_hovered = Mock(return_value=False)
    dialog.reject()
    assert window._native.user.IsWindowEnabled(int(window.winId()))
    assert window.policy.hide_at is not None
    assert not window.policy.evaluate(window.policy.hide_at, False)


def test_minimization_dismisses_alert_but_not_countdown(setup_timer, qtbot):
    window, now, sound, _ = setup_timer
    window.countdown.start(1)
    window.refresh()
    window.showMinimized()
    qtbot.waitUntil(window.isMinimized)
    assert window.countdown.state is TimerState.RUNNING
    now[0] += 60
    window.refresh()
    qtbot.waitUntil(lambda: not window.isMinimized())
    assert window.countdown.state is TimerState.NOTIFYING
    window.showMinimized()
    qtbot.waitUntil(window.isMinimized)
    assert window.countdown.state is TimerState.IDLE
    sound.stop.assert_called_once()
    window.showNormal()
    assert window._timer_display == (None, False)


def test_native_restoration_preserves_focus_and_geometry(setup_timer, qtbot):
    window, now, _, _ = setup_timer
    other = QWidget()
    qtbot.addWidget(other)
    other.show()
    other.activateWindow()
    qtbot.waitUntil(other.isActiveWindow)
    user = ctypes.WinDLL("user32", use_last_error=True)
    user.GetForegroundWindow.restype = wintypes.HWND
    foreground = user.GetForegroundWindow()
    geometry = window.geometry()
    window.showMinimized()
    expire(window, now)
    qtbot.waitUntil(lambda: not window.isMinimized())
    assert user.GetForegroundWindow() == foreground
    assert window.geometry() == geometry
    assert not window.top_action.isChecked()


def test_close_discards_timer_and_audio_and_popup(setup_timer):
    window, now, sound, _ = setup_timer
    expire(window, now)
    window.open_timer_dialog()
    window.close()
    assert not window.timer.isActive()
    assert window.duration_dialog is None
    assert window.countdown.state is TimerState.IDLE
    sound.stop.assert_called_once()


def test_suspend_stops_audio_and_resume_restarts_only_remaining_alert(setup_timer):
    window, now, sound, _ = setup_timer
    expire(window, now)
    message = wintypes.MSG()
    message.message = 0x0218  # WM_POWERBROADCAST
    message.wParam = 4  # PBT_APMSUSPEND
    window.nativeEvent(b"windows_generic_MSG", ctypes.addressof(message))
    sound.stop.assert_called_once()
    # Elapsed-awake time is unchanged across suspension.
    message.wParam = 18  # PBT_APMRESUMEAUTOMATIC
    window.nativeEvent(b"windows_generic_MSG", ctypes.addressof(message))
    assert sound.start.call_count == 2
    assert window.countdown.state is TimerState.NOTIFYING
    now[0] += 60
    window.refresh()
    window.nativeEvent(b"windows_generic_MSG", ctypes.addressof(message))
    assert sound.start.call_count == 2


def test_expiry_during_dialog_creation_does_not_reopen_rejected_dialog(setup_timer):
    window, now, _, _ = setup_timer
    window.countdown.start(1)
    window.refresh()
    now[0] += 60
    window.open_timer_dialog()
    assert window.duration_dialog is None
    assert not window.policy.dialog_open
    assert window.countdown.state is TimerState.NOTIFYING


def test_notification_rendering_preserves_margins_and_draws_hands_above_timer(qapp):
    for size in (200, 320):
        image = QImage(size, size, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.white)
        painter = QPainter(image)
        draw_clock(painter, QRectF(0, 0, size, size), HandAngles(180, 180, 0), 360, True)
        painter.end()
        assert image.pixelColor(0, 0).name() == "#ffffff"
        assert image.pixelColor(int(size * .7), int(size * .5)).name() == "#ffd700"
        # Downward hour/minute hands pass directly over the timer's position.
        assert image.pixelColor(size // 2, round(size * (447 + 311 / 2) / 894)).name() == "#231f20"
