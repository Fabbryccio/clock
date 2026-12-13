"""Windows timing and audio adapter tests without actual sound or power changes."""

import ctypes
from pathlib import Path
from unittest.mock import MagicMock, Mock
import winsound

import pytest

from clock.timer_platform import AlarmSound, AwakeTimeSource


def test_awake_source_reads_windows_counter_in_seconds():
    source = AwakeTimeSource()
    before = source.now()
    assert source.now() >= before >= 0

    def query(pointer):
        ctypes.cast(pointer, ctypes.POINTER(ctypes.c_ulonglong)).contents.value = 123456789
        return True

    source._query = query
    assert source.now() == pytest.approx(12.3456789)
    source._query = Mock(return_value=False)
    with pytest.raises(OSError):
        source.now()


def test_alarm_uses_complete_file_async_loop_and_explicit_stop(monkeypatch):
    sound = AlarmSound()
    sound.path = MagicMock(spec=Path)
    sound.path.__str__.return_value = r"C:\Windows\Media\Alarm01.wav"
    sound.path.is_file.return_value = True
    play = Mock()
    monkeypatch.setattr(winsound, "PlaySound", play)
    sound.start()
    sound.start()
    play.assert_called_once_with(str(sound.path), winsound.SND_FILENAME
                                 | winsound.SND_ASYNC | winsound.SND_LOOP
                                 | winsound.SND_NODEFAULT)
    sound.stop()
    assert play.call_args.args == (None, 0)
    assert not sound.playing
    sound.stop()
    assert play.call_count == 2


def test_missing_or_unplayable_audio_does_not_raise(monkeypatch):
    sound = AlarmSound()
    sound.path = MagicMock(spec=Path)
    sound.path.__str__.return_value = r"C:\Windows\Media\Alarm01.wav"
    sound.path.is_file.return_value = False
    play = Mock(side_effect=RuntimeError("Audio unavailable"))
    monkeypatch.setattr(winsound, "PlaySound", play)
    sound.start()
    play.assert_not_called()
    sound.path.is_file.return_value = True
    sound.start()
    assert not sound.playing
    sound.stop()


def test_alarm_path_uses_windows_directory():
    sound = AlarmSound()
    assert sound.path is not None
    assert sound.path.name == "Alarm01.wav"
    assert sound.path.parent.name == "Media"
