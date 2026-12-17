"""Append-only change ledger."""

from datetime import date

from app.models.audit_entry import AuditEntry
from app.models.semester import Semester
from app.repositories.base import Stores
from app.services.clock import Clock
from app.services.errors import require


class AuditService:
    """Write changes inside the same unit of work as the action."""

    def __init__(self, stores: Stores, clock: Clock) -> None:
        """Inject persistence and time."""
        self.log = stores.audit_log
        self.clock = clock

    def write(
        self, actor: str, entity: str, key: str, action: str, details: str = ""
    ) -> None:
        """Never include passwords or evidence contents."""
        self.log.add(
            AuditEntry(actor, action, entity, str(key), self.clock.now(), details)
        )


class Service:
    """Common injected use-case dependencies."""

    def __init__(self, stores: Stores, clock: Clock, audit: AuditService) -> None:
        """Use request-scoped ports."""
        self.r = stores
        self.clock = clock
        self.audit = audit.write

    def semester(self, on: date | None = None) -> Semester:
        """Resolve the unique applicable semester."""
        today = on or self.clock.now().date()
        term = self.r.semester.find(start__le=today, end__ge=today)
        require(
            term,
            "No semester contains the incident date."
            if on
            else "No current semester. Ask an administrator to set the dates.",
        )
        return term

    def eligible(self, uid: str) -> tuple[str, str]:
        """Require an entry on the current list."""
        entry = self.r.semester.eligible(self.semester().start, uid)
        require(entry, "University ID is not on the current eligibility list.")
        return entry

    def owner(self, plate: str) -> str | None:
        """A pending or approved registration identifies the owner."""
        reg = self.r.registration.find(plate=plate, status__ne="rejected")
        return reg.owner if reg else None

    def subjects(self, plate: str) -> list[str]:
        """Apply plate blocks even if ownership subsequently changes."""
        owner = self.owner(plate)
        return ["plate:" + plate] + (["owner:" + owner] if owner else [])
