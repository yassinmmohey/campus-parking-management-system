"""Violation domain model."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from app.services.errors import field, require
from app.services.fine_rules import FineCalculator

from .enums import Category, ViolationStatus


@dataclass(slots=True, repr=False)
class Violation:
    """Violation with read-only public attributes."""

    _violation_id: str
    _plate: str
    _incident_time: datetime
    _location: str
    _categories: tuple[Category, ...]
    _amount: Decimal
    _subject_key: str
    _semester: date
    _status: ViolationStatus = ViolationStatus.UNPAID
    _cancellation_reason: str = ""

    @property
    def violation_id(self) -> str:
        """Return the violation id."""
        return self._violation_id

    @property
    def plate(self) -> str:
        """Return the plate."""
        return self._plate

    @property
    def incident_time(self) -> datetime:
        """Return the incident time."""
        return self._incident_time

    @property
    def location(self) -> str:
        """Return the location."""
        return self._location

    @property
    def categories(self) -> tuple[Category, ...]:
        """Return the categories."""
        return self._categories

    @property
    def amount(self) -> Decimal:
        """Return the amount."""
        return self._amount

    @property
    def subject_key(self) -> str:
        """Return the subject key."""
        return self._subject_key

    @property
    def semester(self) -> date:
        """Return the semester."""
        return self._semester

    @property
    def status(self) -> ViolationStatus:
        """Return the status."""
        return self._status

    @property
    def cancellation_reason(self) -> str:
        """Return the cancellation reason."""
        return self._cancellation_reason

    def calculate_fine(self) -> Decimal:
        """Apply the highest applicable fine once."""
        return FineCalculator().calculate(self.categories)

    def cancel(self, reason: str) -> None:
        """Cancel an unpaid incident in error."""
        require(
            self.status == ViolationStatus.UNPAID,
            "Only unpaid violations can be cancelled.",
        )
        self._cancellation_reason = field(reason, "Cancellation reason")
        self._status = ViolationStatus.CANCELLED

    def mark_paid(self) -> None:
        """A settled or cancelled incident cannot be paid."""
        require(
            self.status == ViolationStatus.UNPAID, "Only unpaid violations can be paid."
        )
        self._status = ViolationStatus.PAID
