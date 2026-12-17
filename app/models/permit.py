"""Permit domain model."""

from dataclasses import dataclass
from datetime import datetime

from app.services.errors import field, require

from .access_credential import AccessCredential
from .enums import PermitStatus, PermitType


@dataclass(slots=True, repr=False)
class Permit(AccessCredential):
    """Permit with read-only public attributes."""

    _type: PermitType
    _owner: str
    _registration_id: str
    _status: PermitStatus = PermitStatus.ACTIVE
    _revocation_reason: str = ""

    @property
    def type(self) -> PermitType:
        """Return the type."""
        return self._type

    @property
    def owner(self) -> str:
        """Return the owner."""
        return self._owner

    @property
    def registration_id(self) -> str:
        """Return the registration id."""
        return self._registration_id

    @property
    def status(self) -> PermitStatus:
        """Return the status."""
        return self._status

    @property
    def revocation_reason(self) -> str:
        """Return the revocation reason."""
        return self._revocation_reason

    def revoke(self, reason: str) -> None:
        """Revoke a live permit with an explanation."""
        require(
            self.status == PermitStatus.ACTIVE, "Only active permits can be revoked."
        )
        self._revocation_reason = field(reason, "Revocation reason")
        self._status = PermitStatus.REVOKED

    def expire(self, time: datetime) -> None:
        """Record the natural end of an active permit."""
        require(
            self.status == PermitStatus.ACTIVE and time >= self.expiry,
            "Permit is not due for expiry.",
        )
        self._status = PermitStatus.EXPIRED

    def is_valid_at(self, time: datetime) -> bool:
        """Check active status and dates."""
        return self.status == PermitStatus.ACTIVE and self.in_window(time)
