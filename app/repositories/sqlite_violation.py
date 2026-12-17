"""SQLite storage for Violation records."""

from app.models.violation import Violation

from .sqlite_base import SQLiteRepository


class SQLiteViolation(SQLiteRepository[Violation]):
    """Map Violation by its database key."""

    table = "violation"
    keys = ("violation_id",)
    model = Violation
