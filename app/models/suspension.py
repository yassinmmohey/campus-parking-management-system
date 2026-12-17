"""Suspension domain model."""

from dataclasses import dataclass
from datetime import date, datetime

from app.services.errors import require


@dataclass(slots=True, repr=False)
class Suspension:
    """Suspension with read-only public attributes."""

    _subject_key: str
    _start: datetime
    _end: datetime
    _semester: date
    _ended_at: datetime | None = None

    @property
    def subject_key(self) -> str:
        """Return the subject key."""
        return self._subject_key

    @property
    def start(self) -> datetime:
        """Return the start."""
        return self._start

    @property
    def end(self) -> datetime:
        """Return the end."""
        return self._end

    @property
    def semester(self) -> date:
        """Return the semester."""
        return self._semester

    @property
    def ended_at(self) -> datetime | None:
        """Return the ended at."""
        return self._ended_at

    def is_active_at(self, time: datetime) -> bool:
        """Apply an early release from its recording instant."""
        return self.start <= time < (self.ended_at or self.end)

    def end_now(self, time: datetime) -> None:
        """Release early while retaining the original period."""
        require(self.is_active_at(time), "Suspension is not active.")
        self._ended_at = time
