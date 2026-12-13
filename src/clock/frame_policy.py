"""Testable frame visibility policy with an explicit monotonic clock."""

from dataclasses import dataclass


@dataclass
class FramePolicy:
    """Keep the frame visible for interactions and delay hiding by 500 ms."""

    keep_visible: bool = False
    menu_open: bool = False
    dialog_open: bool = False
    moving: bool = False
    visible: bool = False
    hide_at: float | None = None

    def evaluate(self, now: float, hovered: bool) -> bool:
        """Evaluate state without depending on Qt or sleeping.

        @param now Monotonic time in seconds.
        @param hovered Whether this window is under the pointer.
        @return Whether the native frame must be visible.
        """
        if hovered or self.keep_visible or self.menu_open or self.dialog_open or self.moving:
            self.visible = True
            self.hide_at = None
        elif self.visible:
            if self.hide_at is None:
                self.hide_at = now + 0.5
            elif now >= self.hide_at:
                self.visible = False
                self.hide_at = None
        return self.visible
