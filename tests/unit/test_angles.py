"""Acceptance cases and boundaries for clockwise angle calculations."""

from datetime import datetime

import pytest

from clock.angles import calculate_angles


@pytest.mark.parametrize("hour,minute,second,expected", [
    (0, 0, 0, (0, 0, 0)),
    (3, 15, 30, (97.75, 93, 180)),
    (6, 30, 0, (195, 180, 0)),
    (12, 0, 0, (0, 0, 0)),
    (23, 59, 59, (359.9916666667, 359.9, 354)),
])
def test_reference_angles(hour, minute, second, expected):
    result = calculate_angles(datetime(2026, 12, 13, hour, minute, second, 999999))
    assert (result.hours, result.minutes, result.seconds) == pytest.approx(expected, abs=1e-8)


def test_angles_are_bounded_and_repeat_after_twelve_hours():
    for hour in range(24):
        for minute in (0, 1, 30, 59):
            for second in (0, 1, 30, 59):
                sample = datetime(2026, 12, 13, hour, minute, second)
                result = calculate_angles(sample)
                assert all(0 <= angle < 360 for angle in
                           (result.hours, result.minutes, result.seconds))
                assert result == calculate_angles(sample.replace(hour=(hour + 12) % 24))
