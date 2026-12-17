"""SQLite storage for Gate records."""

from app.models.gate import Gate

from .sqlite_base import SQLiteRepository


class SQLiteGate(SQLiteRepository[Gate]):
    """Map Gate by its database key."""

    table = "gate"
    keys = ("gate_id",)
    model = Gate
