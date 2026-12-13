"""Replaceable local time acquisition."""

from datetime import datetime
from typing import Protocol


class TimeSource(Protocol):
    """Interface for real and controlled time sources."""

    def now(self) -> datetime:
        """Return one consistent local date-and-time sample."""
        ...


class SystemTimeSource:
    """Read the operating system's current local time on every call."""

    def now(self) -> datetime:
        """Return current local time without caching the timezone or offset."""
        return datetime.now()
