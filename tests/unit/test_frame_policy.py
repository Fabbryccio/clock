"""Deterministic tests of automatic and forced frame visibility."""

import pytest

from clock.frame_policy import FramePolicy


def test_starts_idle_and_hides_only_after_full_delay():
    policy = FramePolicy()
    assert not policy.evaluate(0, False)
    assert policy.evaluate(1, True)
    assert policy.evaluate(2, False)
    assert policy.evaluate(2.499, False)
    assert not policy.evaluate(2.5, False)


def test_return_cancels_pending_hide_and_restarts_delay():
    policy = FramePolicy()
    policy.evaluate(0, True)
    policy.evaluate(1, False)
    assert policy.evaluate(1.4, True)
    assert policy.hide_at is None
    assert policy.evaluate(2, False)
    assert policy.evaluate(2.49, False)
    assert not policy.evaluate(2.5, False)


@pytest.mark.parametrize("hold", ["menu_open", "dialog_open", "moving", "keep_visible"])
def test_interaction_holds_frame_and_resets_delay_on_release(hold):
    policy = FramePolicy()
    setattr(policy, hold, True)
    assert policy.evaluate(0, False)
    assert policy.evaluate(100, False)
    setattr(policy, hold, False)
    assert policy.evaluate(101, False)
    assert not policy.evaluate(101.5, False)
