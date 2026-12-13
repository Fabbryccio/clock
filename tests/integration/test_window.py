"""Qt integration tests using controlled time and actual native regions."""

import ctypes
from datetime import datetime
from unittest.mock import Mock

from PySide6.QtCore import QRectF
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter

from clock.angles import calculate_angles
from clock.clock_face import draw_clock
from clock.window import ClockWindow


def make_window(qtbot):
    source = Mock()
    source.now.return_value = datetime(2026, 12, 13, 3, 15, 30)
    window = ClockWindow(source)
    qtbot.addWidget(window)
    return window, source


def test_reads_one_sample_per_update_and_handles_time_jumps(qtbot):
    window, source = make_window(qtbot)
    source.reset_mock()
    for sample in (datetime(2026, 12, 13, 23, 59, 59),
                   datetime(2026, 12, 14), datetime(2026, 1, 1, 8, 30),
                   datetime(2026, 12, 15, 15, 40, 1)):
        source.now.return_value = sample
        window.refresh()
        assert window.angles == calculate_angles(sample)
    assert source.now.call_count == 4


def test_unchanged_seconds_do_not_request_repaint(qtbot):
    window, source = make_window(qtbot)
    window.update = Mock()
    window.refresh()
    window.update.assert_not_called()
    source.now.return_value = datetime(2026, 12, 13, 3, 15, 31)
    window.refresh()
    window.update.assert_called_once()


def test_native_region_switch_preserves_client_geometry_and_handle(qtbot):
    window, _ = make_window(qtbot)
    window.show()
    window.timer.stop()
    native = window._native
    geometry = window.geometry()
    handle = int(window.winId())
    region = native.gdi.CreateEllipticRgn(0, 0, 1, 1)
    native.user.GetWindowRgn.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    native.user.GetWindowRgn.restype = ctypes.c_int
    try:
        for _ in range(10):
            window._apply_frame(False, force=True)
            assert native.user.GetWindowRgn(handle, region) == 3  # COMPLEXREGION (ellipse)
            assert window.geometry() == geometry
            window._apply_frame(True)
            assert native.user.GetWindowRgn(handle, region) == 0  # no clipping region
            assert int(window.winId()) == handle
            assert window.geometry() == geometry
        window.set_always_on_top(True)
        window.set_always_on_top(False)
        assert window.geometry() == geometry
    finally:
        native.gdi.DeleteObject(region)


def test_menu_and_session_defaults(qtbot):
    window, _ = make_window(qtbot)
    assert window.size().width() == 320
    assert window.minimumWidth() == 200
    assert not window.top_action.isChecked()
    assert not window.frame_action.isChecked()
    window.show()
    window.open_menu()
    assert window.menu.isVisible()
    assert window.policy.menu_open
    assert window._applied_visibility
    window.frame_action.setChecked(True)
    window.menu.close()
    assert not window.policy.menu_open
    assert window.policy.visible
    assert window.policy.keep_visible
    window.close()
    assert not window.timer.isActive()
    other, _ = make_window(qtbot)
    assert not other.frame_action.isChecked()


def test_vector_rendering_at_required_sizes(qapp):
    for width, height in ((200, 200), (320, 320), (600, 400)):
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        image.fill(0xFFFFFFFF)
        painter = QPainter(image)
        draw_clock(painter, QRectF(0, 0, width, height),
                   calculate_angles(datetime(2026, 12, 13, 3, 15, 30)))
        painter.end()
        assert image.pixelColor(0, 0).name() == "#ffffff"
        assert image.pixelColor(width // 2, height // 2).name() == "#c7c7c7"
        diameter = min(width, height)
        assert image.pixelColor(width // 2, (height - diameter) // 2 + 3).value() < 100


def test_keyboard_menu_and_escape_preserve_preferences(qtbot):
    window, _ = make_window(qtbot)
    window.show()
    qtbot.keyClick(window, Qt.Key.Key_F10, Qt.KeyboardModifier.ShiftModifier)
    qtbot.waitUntil(window.menu.isVisible)
    assert window.policy.visible
    qtbot.keyClick(window.menu, Qt.Key.Key_Escape)
    qtbot.waitUntil(lambda: not window.menu.isVisible())
    assert not window.top_action.isChecked()
    assert not window.frame_action.isChecked()


def test_unavailable_input_desktop_is_not_fatal(qtbot):
    window, _ = make_window(qtbot)
    window.show()
    window._native.user.GetCursorPos = Mock(return_value=0)
    assert not window._native.is_hovered()
    window.refresh()


def test_idle_rim_has_no_white_backing_at_native_circle_boundary(qtbot):
    window, _ = make_window(qtbot)
    for width, height in ((200, 200), (320, 320), (600, 400)):
        window.resize(width, height)
        diameter = min(width, height)
        left, top = (width - diameter) // 2, (height - diameter) // 2
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        # Render the actual widget, including its backing paint, rather than
        # just draw_clock. These are exposed pixels of the native idle region.
        window._applied_visibility = False
        window.render(image)
        for x, y in ((width // 2, top), (width // 2, top + diameter - 1),
                     (left, height // 2), (left + diameter - 1, height // 2)):
            assert image.pixelColor(x, y).name() == "#161616"
        window._applied_visibility = True
        window.render(image)
        assert image.pixelColor(0, 0).name() == "#ffffff"
