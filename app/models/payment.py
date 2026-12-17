"""Payment domain model."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(slots=True, repr=False)
class Payment:
    """Payment with read-only public attributes."""

    _receipt_reference: str
    _amount: Decimal
    _payment_date: date
    _violation_id: str

    @property
    def receipt_reference(self) -> str:
        """Return the receipt reference."""
        return self._receipt_reference

    @property
    def amount(self) -> Decimal:
        """Return the amount."""
        return self._amount

    @property
    def payment_date(self) -> date:
        """Return the payment date."""
        return self._payment_date

    @property
    def violation_id(self) -> str:
        """Return the violation id."""
        return self._violation_id

    def is_valid_for(self, fine: Decimal, today: date) -> bool:
        """Validate a full external payment."""
        return self.amount == fine and self.payment_date <= today
