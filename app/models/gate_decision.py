"""Gate decision domain model."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True, repr=False)
class GateDecision:
    """Gate decision with read-only public attributes."""

    _gate_id: str
    _plate: str
    _credential_id: str
    _time: datetime
    _allowed: bool
    _reason: str
    _decision_id: int | None = None

    @property
    def gate_id(self) -> str:
        """Return the gate id."""
        return self._gate_id

    @property
    def plate(self) -> str:
        """Return the plate."""
        return self._plate

    @property
    def credential_id(self) -> str:
        """Return the credential id."""
        return self._credential_id

    @property
    def time(self) -> datetime:
        """Return the time."""
        return self._time

    @property
    def allowed(self) -> bool:
        """Return the allowed."""
        return self._allowed

    @property
    def reason(self) -> str:
        """Return the reason."""
        return self._reason

    @property
    def decision_id(self) -> int | None:
        """Return the decision id."""
        return self._decision_id

    def is_allowed(self) -> bool:
        """Return the logged decision."""
        return self.allowed
