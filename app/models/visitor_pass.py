"""Visitor pass domain model."""

from dataclasses import dataclass
from datetime import datetime

from app.config import PASS_LENGTH
from app.services.errors import field, require
from app.utils.identity import identifier

from .access_credential import AccessCredential
from .enums import RequestStatus


@dataclass(slots=True, repr=False)
class VisitorPass(AccessCredential):
    """Visitor pass with read-only public attributes."""

    _guest_name: str
    _guest_contact: str
    _purpose: str
    _host: str
    _request_id: str
    _status: RequestStatus = RequestStatus.PENDING
    _rejection_reason: str = ""

    @property
    def guest_name(self) -> str:
        """Return the guest name."""
        return self._guest_name

    @property
    def guest_contact(self) -> str:
        """Return the guest contact."""
        return self._guest_contact

    @property
    def purpose(self) -> str:
        """Return the purpose."""
        return self._purpose

    @property
    def host(self) -> str:
        """Return the host."""
        return self._host

    @property
    def request_id(self) -> str:
        """Return the request id."""
        return self._request_id

    @property
    def status(self) -> RequestStatus:
        """Return the status."""
        return self._status

    @property
    def rejection_reason(self) -> str:
        """Return the rejection reason."""
        return self._rejection_reason

    def approve(self) -> None:
        """Assign the guest credential only after approval."""
        require(self.status == RequestStatus.PENDING, "This pass was already reviewed.")
        self._credential_id = identifier("V")
        self._expiry = self.start + PASS_LENGTH
        self._status = RequestStatus.APPROVED

    def reject(self, reason: str) -> None:
        """Keep the rejection explanation for the host."""
        require(self.status == RequestStatus.PENDING, "This pass was already reviewed.")
        self._rejection_reason = field(reason, "Rejection reason")
        self._status = RequestStatus.REJECTED

    def is_valid_at(self, time: datetime) -> bool:
        """An approved pass may be used repeatedly within its window."""
        return self.status == RequestStatus.APPROVED and self.in_window(time)
