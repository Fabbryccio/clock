"""Countdown rules independent of Qt, wall-clock time, and audio playback."""

import math
from collections.abc import Callable
from enum import Enum, auto


class TimerState(Enum):
    """Mutually exclusive states of the single session timer."""

    IDLE = auto()
    RUNNING = auto()
    NOTIFYING = auto()


class Countdown:
    """Measure countdown and notification durations using elapsed awake seconds."""

    def __init__(self, awake_seconds: Callable[[], float]) -> None:
        """Create an idle timer.

        @param awake_seconds Monotonic source excluding sleep and hibernation.
        """
        self._now = awake_seconds
        self.state = TimerState.IDLE
        self._deadline = 0.0
        self._notification_start = 0.0

    def start(self, minutes: int) -> None:
        """Replace any timer or notification with a full new duration.

        @param minutes Integer duration from 1 through 360 inclusive.
        @exception ValueError Invalid duration, including boolean values.
        """
        if type(minutes) is not int or not 1 <= minutes <= 360:
            raise ValueError("Duration must be a whole number from 1 to 360 minutes.")
        self._deadline = self._now() + minutes * 60
        self.state = TimerState.RUNNING

    def cancel(self) -> None:
        """Discard the countdown or notification without restarting it."""
        self.state = TimerState.IDLE

    def refresh(self) -> tuple[int | None, bool]:
        """Advance state and return displayed minutes and the gold-phase flag.

        A delayed update starts one full notification period when completion
        is observed. Subsequent updates never replay missed phases.
        @return Remaining minutes (None when idle), and whether to paint gold.
        """
        now = self._now()
        if self.state is TimerState.RUNNING and now >= self._deadline:
            self.state = TimerState.NOTIFYING
            self._notification_start = now
        if self.state is TimerState.NOTIFYING:
            elapsed = now - self._notification_start
            if elapsed >= 60:
                self.cancel()
            else:
                return 0, int(elapsed) % 2 == 0
        if self.state is TimerState.RUNNING:
            return math.ceil((self._deadline - now) / 60), False
        return None, False
