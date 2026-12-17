"""UC27 external receipt recording."""

from datetime import date
from decimal import Decimal, InvalidOperation

from app.models.payment import Payment
from app.services.audit_service import Service
from app.services.errors import (
    ValidationError,
    field,
    require,
)


class PaymentService(Service):
    """Record external receipts without handling money."""

    def record(
        self, actor: str, key: str, reference: str, amount: str, payment_date: date
    ) -> Payment:
        """Insert one receipt and settle its incident together."""
        item = self.r.violation.get(violation_id=key)
        require(item.status == "unpaid", "Only unpaid violations can be paid.")
        reference = field(reference, "Receipt reference")
        require(
            not self.r.payment.find(receipt_reference=reference),
            "Receipt reference already used.",
        )
        try:
            value = Decimal(amount)
        except (InvalidOperation, TypeError):
            raise ValidationError("Enter a valid amount.") from None
        require(
            value.is_finite() and value == item.amount, "Enter the exact fine amount."
        )
        receipt = Payment(reference, value, payment_date, key)
        require(
            receipt.is_valid_for(item.amount, self.clock.now().date()),
            "Payment date cannot be in the future.",
        )
        item.mark_paid()
        self.r.payment.add(receipt)
        self.r.violation.save(item)
        self.audit(actor, "payment", reference, "recorded", key)
        self.audit(actor, "violation", key, "paid", reference)
        return receipt
