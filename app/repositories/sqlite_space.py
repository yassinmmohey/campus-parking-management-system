"""SQLite storage for Parking space records."""

from app.models.parking_space import ParkingSpace

from .sqlite_base import SQLiteRepository


class SQLiteParkingSpace(SQLiteRepository[ParkingSpace]):
    """Map ParkingSpace by its database key."""

    table = "space"
    keys = ("space_id",)
    model = ParkingSpace

    def availability(self) -> list[dict]:
        """One query, including empty general zones."""
        return [
            dict(row)
            for row in self.db.execute("""
        SELECT z.zone_id,z.name,COUNT(s.space_id) AS total,
        COUNT(CASE WHEN s.status='free' THEN 1 END) AS free,
        MAX(s.updated_at) AS updated FROM zone z
        LEFT JOIN space s ON s.zone_id=z.zone_id WHERE z.general=1
        GROUP BY z.zone_id ORDER BY z.zone_id""")
        ]
