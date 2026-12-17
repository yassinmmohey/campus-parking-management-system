"""SQLite storage for Parking zone records."""

from app.models.parking_zone import ParkingZone

from .sqlite_base import SQLiteRepository


class SQLiteParkingZone(SQLiteRepository[ParkingZone]):
    """Map ParkingZone by its database key."""

    table = "zone"
    keys = ("zone_id",)
    model = ParkingZone
    omit = ("spaces",)
