"""SQLite composition boundary."""

from sqlite3 import Connection

from .base import Stores
from .sqlite_account import SQLiteAccount
from .sqlite_audit_log import SQLiteAuditEntry
from .sqlite_crossing import SQLiteCrossing
from .sqlite_gate import SQLiteGate
from .sqlite_gate_decision import SQLiteGateDecision
from .sqlite_payment import SQLitePayment
from .sqlite_permit import SQLitePermit
from .sqlite_permit_move_request import SQLitePermitMoveRequest
from .sqlite_registration import SQLiteRegistration
from .sqlite_semester import SQLiteSemester
from .sqlite_sessions import SQLiteSessions
from .sqlite_space import SQLiteParkingSpace
from .sqlite_suspension import SQLiteSuspension
from .sqlite_violation import SQLiteViolation
from .sqlite_visitor_pass import SQLiteVisitorPass
from .sqlite_zone import SQLiteParkingZone


def build_stores(db: Connection) -> Stores:
    """Wire aggregate implementations to one connection."""
    return Stores(
        permit=SQLitePermit(db),
        visitor_pass=SQLiteVisitorPass(db),
        account=SQLiteAccount(db),
        registration=SQLiteRegistration(db),
        permit_move_request=SQLitePermitMoveRequest(db),
        semester=SQLiteSemester(db),
        space=SQLiteParkingSpace(db),
        zone=SQLiteParkingZone(db),
        gate_decision=SQLiteGateDecision(db),
        crossing=SQLiteCrossing(db),
        gate=SQLiteGate(db),
        violation=SQLiteViolation(db),
        suspension=SQLiteSuspension(db),
        payment=SQLitePayment(db),
        audit_log=SQLiteAuditEntry(db),
        sessions=SQLiteSessions(db),
    )
