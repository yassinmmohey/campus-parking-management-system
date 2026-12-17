"""UC04 semester and physical inventory configuration."""

from datetime import date
from io import StringIO

from app.models.enums import (
    SpaceStatus,
)
from app.models.gate import Gate
from app.models.parking_space import ParkingSpace
from app.models.parking_zone import ParkingZone
from app.models.semester import Semester
from app.services.audit_service import Service
from app.services.errors import (
    ValidationError,
    field,
    require,
)


class SetupService(Service):
    """Keep eligibility tied to an explicit semester."""

    def term(self, actor: str, start: date, end: date) -> Semester:
        """Add a disjoint calendar interval."""
        term = Semester(start, end)
        require(
            not self.r.semester.count(start__le=end, end__ge=start),
            "Semester overlaps existing dates.",
        )
        self.r.semester.add(term)
        self.audit(actor, "semester", str(start), "created", str(end))
        return term

    def upload(self, actor: str, start: date, data: bytes) -> None:
        """Reject a broken file before replacing the current list."""
        term = self.r.semester.get(start=start)
        try:
            term.replace_list(StringIO(data.decode("utf-8-sig"), newline=""))
        except UnicodeError:
            raise ValidationError("Use a UTF-8 CSV file.") from None
        self.r.semester.replace(term)
        self.audit(
            actor,
            "eligibility",
            str(start),
            "replaced",
            f"{len(term.eligibility_names)} entries",
        )

    def gate(self, actor: str, key: str, location: str) -> None:
        """Register one controller location."""
        gate = Gate(field(key, "Gate ID"), field(location, "Location"))
        self.r.gate.add(gate)
        self.audit(actor, "gate", gate.gate_id, "created", gate.location)

    def zone(self, actor: str, key: str, name: str, general: bool) -> None:
        """Create a general or restricted zone."""
        zone = ParkingZone(field(key, "Zone ID"), field(name, "Zone name"), general)
        self.r.zone.add(zone)
        self.audit(actor, "zone", zone.zone_id, "created", zone.name)

    def spaces(self, actor: str, zone: str, key: str, count: int | None = None) -> None:
        """Build one space or a numbered set, as an atomic batch."""
        self.r.zone.get(zone_id=zone)
        key = field(key, "Space ID or prefix")
        require(count is None or 1 <= count <= 1000, "Enter a count from 1 to 1000.")
        ids = [f"{key}{i:03}" for i in range(1, count + 1)] if count else [key]
        require(
            not any(self.r.space.find(space_id=k) for k in ids),
            "Duplicate space ID. Choose an unused ID or prefix.",
        )
        for item in ids:
            self.r.space.add(
                ParkingSpace(item, SpaceStatus.FREE, actor, self.clock.now(), zone)
            )
            self.audit(actor, "space", item, "created", f"{zone} · free")
