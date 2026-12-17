"""Injectable campus clock."""

from abc import ABC, abstractmethod
from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import CAMPUS


class Clock(ABC):
    """Time source for all policies."""

    @abstractmethod
    def now(self) -> datetime:
        """Return local campus wall time."""


class SystemClock(Clock):
    """Real campus time."""

    def now(self) -> datetime:
        """Read Cairo civil time to the second."""
        return datetime.now(ZoneInfo(CAMPUS)).replace(tzinfo=None, microsecond=0)


class FixedClock(Clock):
    """Controllable time source for deterministic scenarios."""

    def __init__(self, time: datetime) -> None:
        """Set the initial instant."""
        self.time = time

    def now(self) -> datetime:
        """Return the configured instant."""
        return self.time
