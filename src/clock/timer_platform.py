"""Windows elapsed-awake-time acquisition and nonblocking alarm playback."""

import ctypes
from ctypes import wintypes
from pathlib import Path
import winsound


class AwakeTimeSource:
    """Read Windows elapsed time excluding sleep, hibernation, and clock edits."""

    def __init__(self) -> None:
        """Bind the Windows unbiased interrupt-time API."""
        self._kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self._query = self._kernel.QueryUnbiasedInterruptTime
        self._query.argtypes = [ctypes.POINTER(ctypes.c_ulonglong)]
        self._query.restype = wintypes.BOOL

    def now(self) -> float:
        """Return elapsed awake seconds, raising OSError on an API failure."""
        ticks = ctypes.c_ulonglong()
        if not self._query(ctypes.byref(ticks)):
            raise ctypes.WinError(ctypes.get_last_error())
        return ticks.value / 10_000_000


class AlarmSound:
    """Loop the installed Windows alarm without changing output or mixer settings."""

    def __init__(self) -> None:
        """Resolve Alarm01.wav from the actual Windows installation directory."""
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetWindowsDirectoryW.argtypes = [wintypes.LPWSTR, wintypes.UINT]
        kernel.GetWindowsDirectoryW.restype = wintypes.UINT
        buffer = ctypes.create_unicode_buffer(32768)
        length = kernel.GetWindowsDirectoryW(buffer, len(buffer))
        self.path = (Path(buffer.value) / "Media" / "Alarm01.wav"
                     if 0 < length < len(buffer) else None)
        self.playing = False

    def start(self) -> None:
        """Start asynchronous looping, tolerating missing files and audio failures."""
        if self.playing or self.path is None or not self.path.is_file():
            return
        try:
            winsound.PlaySound(str(self.path), winsound.SND_FILENAME
                               | winsound.SND_ASYNC | winsound.SND_LOOP
                               | winsound.SND_NODEFAULT)
            self.playing = True
        except (RuntimeError, OSError):
            self.playing = False

    def stop(self) -> None:
        """Stop this process's waveform playback immediately, if started."""
        if self.playing:
            try:
                winsound.PlaySound(None, 0)
            except (RuntimeError, OSError):
                pass
            self.playing = False
