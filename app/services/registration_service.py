"""UC06, UC07 and UC08 application and review."""

from datetime import datetime, time
from pathlib import Path
from secrets import token_hex

from app.config import MAX_VEHICLES
from app.models.account import Account
from app.models.registration import Registration
from app.repositories.base import Stores
from app.services.audit_service import Service
from app.services.clock import Clock
from app.services.errors import PermissionDenied, field, require
from app.utils.files import evidence
from app.utils.identity import identifier
from app.utils.plate import normalize

from .audit_service import AuditService
from .permit_service import PermitService


class RegistrationService(Service):
    """Validate an owner's evidence before queuing review."""

    def __init__(
        self, stores: Stores, clock: Clock, audit: AuditService, permits: PermitService
    ) -> None:
        """Inject the issuing policy."""
        super().__init__(stores, clock, audit)
        self.permits = permits

    def submit(
        self,
        owner: str,
        uid: str,
        name: str,
        contact: str,
        plate: str,
        make: str,
        colour: str,
        filename: str,
        data: bytes,
        uploads: Path,
    ) -> Registration:
        """Store only validated evidence under a server-generated name."""
        if field(uid, "University ID") != owner:
            raise PermissionDenied("Use your own university ID.")
        self.eligible(uid)
        plate = normalize(plate)
        require(not self.owner(plate), "Plate is already registered.")
        require(
            self.r.registration.count(owner=uid, status__ne="rejected") < MAX_VEHICLES,
            "You already have two registered vehicles.",
        )
        original = evidence(filename, data)
        reg = Registration(
            identifier("R"),
            plate,
            make.strip(),
            colour.strip(),
            token_hex(20),
            original,
            uid,
            name.strip(),
            contact.strip(),
        )
        reg.validate()
        self.r.registration.add(reg)
        self.audit(owner, "registration", reg.registration_id, "submitted", plate)
        uploads.mkdir(parents=True, exist_ok=True)
        (uploads / reg.evidence).write_bytes(data)
        return reg

    def download(self, user: Account, key: str) -> Registration:
        """Limit access to administrators and the submitting owner."""
        reg = self.r.registration.get(registration_id=key)
        if user.role != "administrator" and user.university_id != reg.owner:
            raise PermissionDenied("This evidence is private.")
        return reg

    def review(self, actor: str, key: str, approve: bool, reason: str = "") -> str:
        """Issue at most one permit, ending at 23:59 on the final day."""
        reg = self.r.registration.get(registration_id=key)
        if approve:
            term = self.semester()
            self.eligible(reg.owner)
            require(
                self.r.account.get(university_id=reg.owner).active,
                "The owner's account is inactive.",
            )
            reg.approve()
            if self.permits.active(reg.owner):
                result = "Approved. The driver can request a permit move (FR7)."
            else:
                expiry = datetime.combine(term.end, time(23, 59))
                item = self.permits.issue(reg, expiry, actor)
                result = f"Approved. Permit {item.credential_id} issued."
        else:
            reg.reject(reason)
            result = "Registration rejected."
        self.r.registration.save(reg)
        self.audit(actor, "registration", key, reg.status, reason or reg.plate)
        return result
