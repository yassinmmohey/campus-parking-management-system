"""Access credential domain model."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from app.models.enums import PermitStatus, RequestStatus
from app.services.errors import require
from app.utils.plate import normalize


@dataclass(slots=True, repr=False)
class AccessCredential(ABC):
    """Access credential with read-only public attributes."""

    _credential_id: str | None
    _plate: str
    _start: datetime
    _expiry: datetime | None

    @property
    def credential_id(self) -> str | None:
        """Return the credential id."""
        return self._credential_id

    @property
    def plate(self) -> str:
        """Return the plate."""
        return self._plate

    @property
    def start(self) -> datetime:
        """Return the start."""
        return self._start

    @property
    def expiry(self) -> datetime | None:
        """Return the expiry."""
        return self._expiry

    def __post_init__(self) -> None:
        """Standardize plates for every type of credential."""
        self._plate = normalize(self.plate)
        if self.expiry:
            require(self.expiry > self.start, "Expiry must follow the start.")

    def in_window(self, time: datetime) -> bool:
        """The window includes its start and excludes its expiry."""
        return self.expiry is not None and self.start <= time < self.expiry

    @property
    @abstractmethod
    def status(self) -> PermitStatus | RequestStatus:
        """Return the stored status for ordered gate checks."""

    @abstractmethod
    def is_valid_at(self, time: datetime) -> bool:
        """Apply subtype status and window rules."""
