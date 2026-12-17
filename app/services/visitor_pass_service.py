"""UC16, UC17 and UC18 guest credentials."""

from datetime import datetime

from app.config import ADVANCE, MAX_OPEN
from app.models.visitor_pass import VisitorPass
from app.services.audit_service import Service
from app.services.errors import PermissionDenied, field, require
from app.utils.identity import identifier


class VisitorPassService(Service):
    """Validate guest requests and review them once."""

    def request(
        self,
        host: str,
        name: str,
        contact: str,
        plate: str,
        purpose: str,
        start: datetime,
    ) -> VisitorPass:
        """Count pending and unexpired approvals, including future passes."""
        if not self.r.account.find(university_id=host, role="employee", active=True):
            raise PermissionDenied("Only employees may request passes.")
        name = field(name, "Guest name")
        contact = field(contact, "Guest contact")
        purpose = field(purpose, "Purpose")
        now = self.clock.now()
        require(start >= now, "Visit cannot start in the past.")
        require(start <= now + ADVANCE, "Choose a start within 14 days.")
        count = self.r.visitor_pass.count(
            host=host, status="pending"
        ) + self.r.visitor_pass.count(host=host, status="approved", expiry__gt=now)
        require(count < MAX_OPEN, "You already have three open visitor passes.")
        item = VisitorPass(
            None, plate, start, None, name, contact, purpose, host, identifier("Q")
        )
        self.r.visitor_pass.add(item)
        self.audit(host, "visitor_pass", item.request_id, "requested", item.plate)
        return item

    def review(
        self, actor: str, key: str, approve: bool, reason: str = ""
    ) -> VisitorPass:
        """Assign a credential ID only at approval."""
        item = self.r.visitor_pass.get(request_id=key)
        if approve:
            item.approve()
        else:
            item.reject(reason)
        self.r.visitor_pass.save(item)
        self.audit(
            actor, "visitor_pass", key, item.status, item.credential_id or reason
        )
        return item

    def own(self, host: str, key: str) -> VisitorPass:
        """Scope visitor lookups by host."""
        item = self.r.visitor_pass.get(pass_id=key)
        if item.host != host:
            raise PermissionDenied("This visitor pass belongs to another host.")
        return item
