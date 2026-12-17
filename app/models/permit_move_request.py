"""Permit move request domain model."""

from dataclasses import dataclass

from app.services.errors import require

from .enums import RequestStatus


@dataclass(slots=True, repr=False)
class PermitMoveRequest:
    """Permit move request with read-only public attributes."""

    _request_id: str
    _target_plate: str
    _permit_id: str
    _registration_id: str
    _owner: str
    _status: RequestStatus = RequestStatus.PENDING

    @property
    def request_id(self) -> str:
        """Return the request id."""
        return self._request_id

    @property
    def target_plate(self) -> str:
        """Return the target plate."""
        return self._target_plate

    @property
    def permit_id(self) -> str:
        """Return the permit id."""
        return self._permit_id

    @property
    def registration_id(self) -> str:
        """Return the registration id."""
        return self._registration_id

    @property
    def owner(self) -> str:
        """Return the owner."""
        return self._owner

    @property
    def status(self) -> RequestStatus:
        """Return the status."""
        return self._status

    def approve(self) -> None:
        """Authorize replacement of the linked permit."""
        require(self.status == RequestStatus.PENDING, "Move already reviewed.")
        self._status = RequestStatus.APPROVED

    def reject(self) -> None:
        """Close a move without changing its permit."""
        require(self.status == RequestStatus.PENDING, "Move already reviewed.")
        self._status = RequestStatus.REJECTED
