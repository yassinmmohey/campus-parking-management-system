"""SQLite storage for Registration records."""

from app.models.registration import Registration

from .sqlite_base import SQLiteRepository


class SQLiteRegistration(SQLiteRepository[Registration]):
    """Map Registration by its database key."""

    table = "registration"
    keys = ("registration_id",)
    model = Registration
