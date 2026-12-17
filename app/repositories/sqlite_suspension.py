"""SQLite storage for Suspension records."""

from app.models.suspension import Suspension

from .sqlite_base import SQLiteRepository


class SQLiteSuspension(SQLiteRepository[Suspension]):
    """Map Suspension by its database key."""

    table = "suspension"
    keys = ("subject_key", "semester")
    model = Suspension
