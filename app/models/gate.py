"""Gate domain model."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from app.utils.plate import normalize

from .crossing import Crossing
from .enums import (
    Direction,
)
from .gate_decision import GateDecision


@dataclass(slots=True, repr=False)
class Gate:
    """Gate with read-only public attributes."""

    _gate_id: str
    _location: str

    @property
    def gate_id(self) -> str:
        """Return the gate id."""
        return self._gate_id

    @property
    def location(self) -> str:
        """Return the location."""
        return self._location

    def check_entry(
        self, plate: str, id: str, time: datetime, *, evaluate: Callable[[], str]
    ) -> GateDecision:
        """Delegate conditions to the application-supplied rule chain."""
        reason = evaluate()
        return GateDecision(
            self.gate_id, normalize(plate), id, time, not reason, reason
        )

    def record_crossing(
        self,
        message_id: str,
        plate: str,
        direction: Direction,
        time: datetime,
        decision_id: int | None = None,
    ) -> Crossing:
        """Bind an observed crossing to this gate."""
        return Crossing(
            message_id,
            normalize(plate),
            time,
            direction,
            self.gate_id,
            False,
            decision_id,
        )
