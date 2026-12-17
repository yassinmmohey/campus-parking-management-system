"""SQLite storage for Visitor pass records."""

from typing import ClassVar

from app.models.visitor_pass import VisitorPass

from .sqlite_base import SQLiteRepository


class SQLiteVisitorPass(SQLiteRepository[VisitorPass]):
    """Map VisitorPass by its database key."""

    table = "visitor_pass"
    keys = ("request_id",)
    model = VisitorPass
    aliases: ClassVar[dict[str, str]] = {"credential_id": "pass_id"}
