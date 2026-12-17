"""SQLite storage for Crossing records."""

from datetime import datetime

from app.models.crossing import Crossing

from .sqlite_base import SQLiteRepository


class SQLiteCrossing(SQLiteRepository[Crossing]):
    """Map Crossing by its database key."""

    table = "crossing"
    keys = ("message_id",)
    model = Crossing

    def previous_entry(self, plate: str, time: datetime) -> bool:
        """Break ties at equal times by insertion order."""
        row = self.db.execute(
            "SELECT direction FROM crossing WHERE plate=? AND time<=? ORDER BY time DESC,rowid DESC LIMIT 1",
            (plate, time.isoformat()),
        ).fetchone()
        return bool(row and row[0] == "entry")
