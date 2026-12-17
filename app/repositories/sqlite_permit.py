"""SQLite storage for Permit records."""

from app.models.permit import Permit

from .sqlite_base import SQLiteRepository


class SQLitePermit(SQLiteRepository[Permit]):
    """Map Permit by its database key."""

    table = "permit"
    keys = ("permit_id",)
    model = Permit
    aliases = {"credential_id": "permit_id"}
