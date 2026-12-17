"""SQLite storage for Semester records."""

from datetime import date

from app.models.semester import Semester

from .sqlite_base import SQLiteRepository


class SQLiteSemester(SQLiteRepository[Semester]):
    """Map Semester by its database key."""

    table = "semester"
    keys = ("start",)
    model = Semester
    omit = ("eligibility_names", "eligibility_roles")

    def eligible(self, start: date, uid: str) -> tuple[str, str] | None:
        """Resolve the name and recommended role."""
        row = self.db.execute(
            "SELECT name,role FROM eligibility_entry WHERE semester=? AND university_id=?",
            (start.isoformat(), uid),
        ).fetchone()
        return tuple(row) if row else None

    def size(self, start: date) -> int:
        """Measure the roster."""
        return self.db.execute(
            "SELECT COUNT(*) FROM eligibility_entry WHERE semester=?",
            (start.isoformat(),),
        ).fetchone()[0]

    def replace(self, term: Semester) -> None:
        """Replace a validated roster within the transaction."""
        key = term.start.isoformat()
        self.db.execute("DELETE FROM eligibility_entry WHERE semester=?", (key,))
        roles = term.eligibility_roles
        self.db.executemany(
            "INSERT INTO eligibility_entry VALUES (?,?,?,?)",
            (
                (key, uid, name, roles[uid])
                for uid, name in term.eligibility_names.items()
            ),
        )
