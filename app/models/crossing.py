"""Crossing domain model."""

from dataclasses import dataclass
from datetime import datetime

from .enums import Direction


@dataclass(slots=True, repr=False)
class Crossing:
    """Crossing with read-only public attributes."""

    _message_id: str
    _plate: str
    _time: datetime
    _direction: Direction
    _gate_id: str
    _needs_review: bool = False
    _decision_id: int | None = None

    @property
    def message_id(self) -> str:
        """Return the message id."""
        return self._message_id

    @property
    def plate(self) -> str:
        """Return the plate."""
        return self._plate

    @property
    def time(self) -> datetime:
        """Return the time."""
        return self._time

    @property
    def direction(self) -> Direction:
        """Return the direction."""
        return self._direction

    @property
    def gate_id(self) -> str:
        """Return the gate id."""
        return self._gate_id

    @property
    def needs_review(self) -> bool:
        """Return the needs review."""
        return self._needs_review

    @property
    def decision_id(self) -> int | None:
        """Return the decision id."""
        return self._decision_id

    def mark_for_review(self) -> None:
        """Flag an anomaly without losing the crossing."""
        self._needs_review = True
