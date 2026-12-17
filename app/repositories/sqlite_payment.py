"""SQLite storage for Payment records."""

from app.models.payment import Payment

from .sqlite_base import SQLiteRepository


class SQLitePayment(SQLiteRepository[Payment]):
    """Map Payment by its database key."""

    table = "payment"
    keys = ("receipt_reference",)
    model = Payment
