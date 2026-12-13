"""Deterministic duration, replacement, suspension, and notification boundaries."""

import pytest

from clock.countdown import Countdown, TimerState


@pytest.fixture
def timer():
    now = [100.0]
    return Countdown(lambda: now[0]), now


def test_initial_state_and_minute_rounding(timer):
    countdown, now = timer
    assert countdown.refresh() == (None, False)
    countdown.start(30)
    assert countdown.refresh() == (30, False)
    now[0] += 1
    assert countdown.refresh() == (30, False)
    now[0] += 59
    assert countdown.refresh() == (29, False)
    now[0] += 28 * 60 + 59.9
    assert countdown.refresh() == (1, False)
    now[0] = 1900
    assert countdown.refresh() == (0, True)


@pytest.mark.parametrize("value", [0, -1, 361, 1.5, True, "30", None])
def test_invalid_duration_does_not_replace_existing_timer(timer, value):
    countdown, now = timer
    countdown.start(1)
    with pytest.raises(ValueError):
        countdown.start(value)
    now[0] += 60
    assert countdown.refresh() == (0, True)


def test_replacement_uses_confirmation_time_and_cancels_old_deadline(timer):
    countdown, now = timer
    countdown.start(1)
    now[0] += 59
    countdown.start(360)
    now[0] += 1
    assert countdown.refresh() == (360, False)
    now[0] += 359 * 60
    assert countdown.refresh() == (1, False)


def test_delayed_callback_starts_only_one_full_notification(timer):
    countdown, now = timer
    countdown.start(1)
    now[0] += 120
    assert countdown.refresh() == (0, True)
    for elapsed, gold in ((0.99, True), (1, False), (2, True), (59.9, False)):
        now[0] = 220 + elapsed
        assert countdown.refresh() == (0, gold)
    now[0] = 280
    assert countdown.refresh() == (None, False)
    now[0] += 5000
    assert countdown.refresh() == (None, False)
    assert countdown.state is TimerState.IDLE


def test_sleep_excluded_by_awake_source_for_countdown_and_notification(timer):
    countdown, now = timer
    countdown.start(10)
    # Simulated sleep: elapsed-awake source does not advance with wall time.
    assert countdown.refresh() == (10, False)
    now[0] += 600
    assert countdown.refresh() == (0, True)
    now[0] += 20
    assert countdown.refresh() == (0, True)
    assert countdown.refresh() == (0, True)
    now[0] += 40
    assert countdown.refresh() == (None, False)


def test_cancel_and_start_during_notification(timer):
    countdown, now = timer
    countdown.start(1)
    countdown.cancel()
    now[0] += 100
    assert countdown.refresh() == (None, False)
    countdown.start(1)
    now[0] += 60
    countdown.refresh()
    countdown.start(2)
    assert countdown.refresh() == (2, False)
    now[0] += 60
    assert countdown.refresh() == (1, False)
