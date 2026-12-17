"""Small structural interfaces for injected persistence."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Protocol, TypeVar

from app.models.account import Account
from app.models.audit_entry import AuditEntry
from app.models.crossing import Crossing
from app.models.gate import Gate
from app.models.gate_decision import GateDecision
from app.models.parking_space import ParkingSpace
from app.models.parking_zone import ParkingZone
from app.models.payment import Payment
from app.models.permit import Permit
from app.models.permit_move_request import PermitMoveRequest
from app.models.registration import Registration
from app.models.semester import Semester
from app.models.suspension import Suspension
from app.models.violation import Violation
from app.models.visitor_pass import VisitorPass

T = TypeVar("T")


class Reader(Protocol[T]):
    """Read a single aggregate type."""

    def find(self, **filters: Any) -> T | None:
        """Return the newest match or None."""

    def get(self, **filters: Any) -> T:
        """Require a matching record."""

    def all(self, **filters: Any) -> list[T]:
        """Read matching objects newest first."""

    def count(self, **filters: Any) -> int:
        """Count matching records."""


class RecordStore(Reader[T], Protocol[T]):
    """Insert an aggregate without deletion."""

    def add(self, entity: T) -> None:
        """Insert a new record."""


class Repository(RecordStore[T], Protocol[T]):
    """Store editable domain objects."""

    def save(self, entity: T) -> None:
        """Write an existing aggregate."""


class SessionStore(Protocol):
    """Manage expiring login tickets."""

    def open(self, token: str, user: str, time: datetime) -> None:
        """Store a new ticket."""

    def resolve(self, token: str, time: datetime, refresh: bool) -> str | None:
        """Validate idle time."""

    def close(self, token: str) -> None:
        """Invalidate a ticket."""


class SemesterRepository(Repository[Semester], Protocol):
    """Store a semester and its roster."""

    def replace(self, term: Semester) -> None:
        """Write both maps atomically."""

    def eligible(self, start: date, uid: str) -> tuple[str, str] | None:
        """Look up one ID."""

    def size(self, start: date) -> int:
        """Count eligibility entries."""


class SpaceRepository(Repository[ParkingSpace], Protocol):
    """Read zone totals efficiently."""

    def availability(self) -> list[dict]:
        """Group by general zone."""


class DecisionRepository(RecordStore[GateDecision], Protocol):
    """Find an unused admission authorization."""

    def available(self, gate: str, plate: str, time: datetime) -> int | None:
        """Return an unconsumed decision ID."""


class CrossingRepository(RecordStore[Crossing], Protocol):
    """Access crossing sequence by event time."""

    def previous_entry(self, plate: str, time: datetime) -> bool:
        """Was the last earlier crossing an entry?"""


@dataclass
class Stores:
    """Repository dependencies share one transaction."""

    permit: Repository[Permit]
    visitor_pass: Repository[VisitorPass]
    account: Repository[Account]
    registration: Repository[Registration]
    permit_move_request: Repository[PermitMoveRequest]
    semester: SemesterRepository
    space: SpaceRepository
    zone: RecordStore[ParkingZone]
    gate_decision: DecisionRepository
    crossing: CrossingRepository
    gate: RecordStore[Gate]
    violation: Repository[Violation]
    suspension: Repository[Suspension]
    payment: RecordStore[Payment]
    audit_log: RecordStore[AuditEntry]
    sessions: SessionStore
