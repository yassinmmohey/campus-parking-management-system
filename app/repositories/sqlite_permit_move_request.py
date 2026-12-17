"""SQLite storage for Permit move request records."""

from app.models.permit_move_request import PermitMoveRequest

from .sqlite_base import SQLiteRepository


class SQLitePermitMoveRequest(SQLiteRepository[PermitMoveRequest]):
    """Map PermitMoveRequest by its database key."""

    table = "permit_move_request"
    keys = ("request_id",)
    model = PermitMoveRequest
