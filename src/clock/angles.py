"""Pure angle calculation, independent of the GUI and system clock."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class HandAngles:
    """Clockwise angles in degrees, with zero at twelve o'clock."""

    hours: float
    minutes: float
    seconds: float


def calculate_angles(sample: datetime) -> HandAngles:
    """Convert one local time sample to angles, discarding microseconds.

    @param sample Local date and time used consistently for all hands.
    @return Hour, minute, and second angles in [0, 360).
    """
    return HandAngles(
        30 * (sample.hour % 12 + sample.minute / 60 + sample.second / 3600),
        6 * (sample.minute + sample.second / 60),
        6 * sample.second,
    )
