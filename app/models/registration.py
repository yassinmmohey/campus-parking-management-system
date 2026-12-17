"""Registration domain model."""

from dataclasses import dataclass

from app.services.errors import field, require
from app.utils.plate import normalize

from .enums import RegistrationStatus


@dataclass(slots=True, repr=False)
class Registration:
    """Registration with read-only public attributes."""

    _registration_id: str
    _plate: str
    _make: str
    _colour: str
    _evidence: str
    _original_name: str
    _owner: str
    _name: str
    _contact: str
    _status: RegistrationStatus = RegistrationStatus.PENDING
    _rejection_reason: str = ""

    @property
    def registration_id(self) -> str:
        """Return the registration id."""
        return self._registration_id

    @property
    def plate(self) -> str:
        """Return the plate."""
        return self._plate

    @property
    def make(self) -> str:
        """Return the make."""
        return self._make

    @property
    def colour(self) -> str:
        """Return the colour."""
        return self._colour

    @property
    def evidence(self) -> str:
        """Return the evidence."""
        return self._evidence

    @property
    def original_name(self) -> str:
        """Return the original name."""
        return self._original_name

    @property
    def owner(self) -> str:
        """Return the owner."""
        return self._owner

    @property
    def name(self) -> str:
        """Return the name."""
        return self._name

    @property
    def contact(self) -> str:
        """Return the contact."""
        return self._contact

    @property
    def status(self) -> RegistrationStatus:
        """Return the status."""
        return self._status

    @property
    def rejection_reason(self) -> str:
        """Return the rejection reason."""
        return self._rejection_reason

    def validate(self) -> bool:
        """Require complete vehicle and owner information."""
        self._plate = normalize(self.plate)
        for key in ("make", "colour", "owner", "name", "contact", "evidence"):
            field(getattr(self, key), key.capitalize())
        return True

    def approve(self) -> None:
        """Approve a complete pending registration."""
        require(
            self.status == RegistrationStatus.PENDING, "Registration already reviewed."
        )
        self.validate()
        self._status = RegistrationStatus.APPROVED

    def reject(self, reason: str) -> None:
        """Release the plate for resubmission."""
        require(
            self.status == RegistrationStatus.PENDING, "Registration already reviewed."
        )
        self._rejection_reason = field(reason, "Rejection reason")
        self._status = RegistrationStatus.REJECTED
