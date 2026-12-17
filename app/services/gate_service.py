"""UC19, UC20 and UC21 controller integration."""

from datetime import datetime

from app.models.crossing import Crossing
from app.models.enums import Direction
from app.models.gate import Gate
from app.models.gate_decision import GateDecision
from app.repositories.base import Stores
from app.services.audit_service import Service
from app.services.clock import Clock
from app.services.errors import field, require
from app.utils.plate import normalize

from .audit_service import AuditService
from .gate_rules import Check, GateRuleChain


class GateService(Service):
    """Separate authorization decisions from physical observations."""

    def __init__(
        self, stores: Stores, clock: Clock, audit: AuditService, chain: GateRuleChain
    ) -> None:
        """Inject an ordered access policy."""
        super().__init__(stores, clock, audit)
        self.chain = chain

    def check(
        self, gate_id: str, plate: str, credential_id: str, time: datetime
    ) -> GateDecision:
        """Audit even unknown gate IDs. Do not touch occupancy."""
        gate_id = field(gate_id, "Gate ID")
        plate = normalize(plate)
        key = field(credential_id, "Credential ID")
        gate = self.r.gate.find(gate_id=gate_id)
        credential = self.r.permit.find(permit_id=key) or self.r.visitor_pass.find(
            pass_id=key
        )
        if not credential:
            credential = self.r.visitor_pass.find(request_id=key, status__ne="approved")
        suspended = any(
            s.is_active_at(time)
            for k in self.subjects(plate)
            for s in self.r.suspension.all(subject_key=k)
        )
        free = any(z["free"] for z in self.r.space.availability())
        ctx = Check(bool(gate), plate, credential, time, suspended, free)
        decision = (gate or Gate(gate_id, "Unknown")).check_entry(
            plate, key, time, evaluate=lambda: self.chain.evaluate(ctx)
        )
        self.r.gate_decision.add(decision)
        return decision

    def crossing(
        self, gate_id: str, plate: str, message_id: str, direction: str, time: datetime
    ) -> tuple[Crossing, bool]:
        """Consume at most one ALLOW. Never block exit for a credential problem."""
        key = field(message_id, "Message ID")
        plate = normalize(plate)
        require(direction in ("entry", "exit"), "Direction must be entry or exit.")
        gate = self.r.gate.find(gate_id=field(gate_id, "Gate ID"))
        require(gate, "unregistered gate ID")
        prior = self.r.crossing.find(message_id=key)
        if prior:
            return prior, True
        entry = direction == "entry"
        match = (
            self.r.gate_decision.available(gate.gate_id, plate, time) if entry else None
        )
        item = gate.record_crossing(key, plate, Direction(direction), time, match)
        if (entry and match is None) or (
            not entry and not self.r.crossing.previous_entry(plate, time)
        ):
            item.mark_for_review()
        self.r.crossing.add(item)
        return item, False
