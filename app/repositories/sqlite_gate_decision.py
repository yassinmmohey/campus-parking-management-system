"""SQLite storage for Gate decision records."""

from datetime import datetime

from app.models.gate_decision import GateDecision

from .sqlite_base import SQLiteRepository


class SQLiteGateDecision(SQLiteRepository[GateDecision]):
    """Map GateDecision by its database key."""

    table = "gate_decision"
    keys = ("decision_id",)
    model = GateDecision

    def available(self, gate: str, plate: str, time: datetime) -> int | None:
        """The unique crossing link consumes an authorization once."""
        row = self.db.execute(
            """SELECT d.decision_id FROM gate_decision d
        WHERE gate_id=? AND plate=? AND time<=? AND allowed=1
        AND NOT EXISTS (SELECT 1 FROM crossing c WHERE c.decision_id=d.decision_id)
        ORDER BY time DESC, decision_id DESC LIMIT 1""",
            (gate, plate, time.isoformat()),
        ).fetchone()
        return row[0] if row else None
