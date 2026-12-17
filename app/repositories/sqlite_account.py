"""SQLite storage for Account records."""

from app.models.account import Account

from .sqlite_base import SQLiteRepository


class SQLiteAccount(SQLiteRepository[Account]):
    """Map Account by its database key."""

    table = "account"
    keys = ("university_id",)
    model = Account
