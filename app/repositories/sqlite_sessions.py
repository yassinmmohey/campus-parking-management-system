"""Server-side session expiry."""

from datetime import datetime
from sqlite3 import Connection

from app.config import SESSION_TIME


class SQLiteSessions:
    """Store opaque random identifiers and activity."""

    def __init__(self, db: Connection) -> None:
        """Join the current request."""
        self.db = db

    def open(self, token: str, user: str, time: datetime) -> None:
        """Prune expired sessions before issuing a ticket."""
        self.db.execute(
            "DELETE FROM login_session WHERE touched<=?",
            ((time - SESSION_TIME).isoformat(),),
        )
        self.db.execute(
            "INSERT INTO login_session VALUES(?,?,?)", (token, user, time.isoformat())
        )

    def resolve(self, token: str, time: datetime, refresh: bool) -> str | None:
        """Polling never refreshes the inactivity timer."""
        row = self.db.execute(
            "SELECT user_id FROM login_session WHERE token=? AND touched>?",
            (token, (time - SESSION_TIME).isoformat()),
        ).fetchone()
        if row and refresh:
            self.db.execute(
                "UPDATE login_session SET touched=? WHERE token=?",
                (time.isoformat(), token),
            )
        return row[0] if row else None

    def close(self, token: str) -> None:
        """End a login immediately."""
        self.db.execute("DELETE FROM login_session WHERE token=?", (token,))
