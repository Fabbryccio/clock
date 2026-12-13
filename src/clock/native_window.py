"""Windows region and Z-order operations without recreating the Qt window.

The native frame always exists. In idle mode the visible/input region is
restricted to the client-area circle, clipping the frame and empty margins.
This preserves the HWND, native controls, client geometry, and keyboard focus.
"""

import ctypes
from ctypes import wintypes
import sys


class NativeWindow:
    """Own checked Win32 calls for one existing top-level window."""

    def __init__(self, handle: int) -> None:
        """Bind Win32 APIs with pointer-sized signatures.

        @param handle Existing HWND; ownership remains with Qt.
        """
        if sys.platform != "win32":
            raise RuntimeError("Clock requires Windows 11 x64.")
        self.handle = handle
        self.user = ctypes.WinDLL("user32", use_last_error=True)
        self.gdi = ctypes.WinDLL("gdi32", use_last_error=True)
        signatures = {
            "GetWindowRect": ([wintypes.HWND, ctypes.POINTER(wintypes.RECT)], wintypes.BOOL),
            "GetClientRect": ([wintypes.HWND, ctypes.POINTER(wintypes.RECT)], wintypes.BOOL),
            "ClientToScreen": ([wintypes.HWND, ctypes.POINTER(wintypes.POINT)], wintypes.BOOL),
            "GetCursorPos": ([ctypes.POINTER(wintypes.POINT)], wintypes.BOOL),
            "WindowFromPoint": ([wintypes.POINT], wintypes.HWND),
            "GetAncestor": ([wintypes.HWND, wintypes.UINT], wintypes.HWND),
            "SetWindowRgn": ([wintypes.HWND, wintypes.HRGN, wintypes.BOOL], ctypes.c_int),
            "SetWindowPos": ([wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                              ctypes.c_int, ctypes.c_int, wintypes.UINT], wintypes.BOOL),
            "IsIconic": ([wintypes.HWND], wintypes.BOOL),
            "ShowWindow": ([wintypes.HWND, ctypes.c_int], wintypes.BOOL),
        }
        for name, (arguments, result) in signatures.items():
            function = getattr(self.user, name)
            function.argtypes, function.restype = arguments, result
        self.gdi.CreateEllipticRgn.argtypes = [ctypes.c_int] * 4
        self.gdi.CreateEllipticRgn.restype = wintypes.HRGN
        self.gdi.DeleteObject.argtypes = [wintypes.HANDLE]
        self.gdi.DeleteObject.restype = wintypes.BOOL

    @staticmethod
    def _check(result: int) -> None:
        if not result:
            raise ctypes.WinError(ctypes.get_last_error())

    def is_hovered(self) -> bool:
        """Return whether this window, rather than an occluding one, is under the pointer."""
        cursor = wintypes.POINT()
        # Input desktops can be inaccessible while Windows is locked. Keep
        # updating time and treat unavailable input as no hover, not a crash.
        if not self.user.GetCursorPos(ctypes.byref(cursor)):
            return False
        target = self.user.WindowFromPoint(cursor)
        return bool(target and self.user.GetAncestor(target, 2) == self.handle)

    def set_frame_visible(self, visible: bool) -> None:
        """Expose the complete native window or restrict it to the circular dial.

        @param visible True exposes native frame and white client margins.
        @exception OSError A required native operation failed.
        """
        if visible:
            self._check(self.user.SetWindowRgn(self.handle, None, True))
            return
        window = wintypes.RECT()
        client = wintypes.RECT()
        origin = wintypes.POINT(0, 0)
        self._check(self.user.GetWindowRect(self.handle, ctypes.byref(window)))
        self._check(self.user.GetClientRect(self.handle, ctypes.byref(client)))
        self._check(self.user.ClientToScreen(self.handle, ctypes.byref(origin)))
        width, height = client.right, client.bottom
        diameter = min(width, height)
        # Region coordinates include the non-client frame and use physical pixels.
        left = origin.x - window.left + (width - diameter) // 2
        top = origin.y - window.top + (height - diameter) // 2
        region = self.gdi.CreateEllipticRgn(left, top, left + diameter, top + diameter)
        self._check(region)
        if not self.user.SetWindowRgn(self.handle, region, True):
            self.gdi.DeleteObject(region)
            raise ctypes.WinError(ctypes.get_last_error())
        # Windows owns the region after a successful SetWindowRgn call.

    def set_topmost(self, enabled: bool) -> None:
        """Change Z order without activation, movement, or resizing."""
        self._check(self.user.SetWindowPos(self.handle, -1 if enabled else -2,
                                         0, 0, 0, 0, 0x0013))

    def show_notification(self) -> None:
        """Restore and raise the clock without activating it or changing geometry."""
        if self.user.IsIconic(self.handle):
            self.user.ShowWindow(self.handle, 4)  # SW_SHOWNOACTIVATE
        self.set_topmost(True)


def native_message(message: object) -> int:
    """Read the message number from Qt's borrowed Win32 MSG pointer."""
    return wintypes.MSG.from_address(int(message)).message
