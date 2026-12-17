"""Parking space domain model."""

from dataclasses import dataclass
from datetime import datetime

from app.services.errors import field, require

from .enums import SpaceStatus


@dataclass(slots=True, repr=False)
class ParkingSpace:
    """Parking space with read-only public attributes."""

    _space_id: str
    _status: SpaceStatus
    _updated_by: str
    _updated_at: datetime
    _zone_id: str

    @property
    def space_id(self) -> str:
        """Return the space id."""
        return self._space_id

    @property
    def status(self) -> SpaceStatus:
        """Return the status."""
        return self._status

    @property
    def updated_by(self) -> str:
        """Return the updated by."""
        return self._updated_by

    @property
    def updated_at(self) -> datetime:
        """Return the updated at."""
        return self._updated_at

    @property
    def zone_id(self) -> str:
        """Return the zone id."""
        return self._zone_id

    def update(self, status: SpaceStatus, by: str, time: datetime) -> None:
        """Keep the latest saved observation."""
        require(
            status in SpaceStatus._value2member_map_, "Choose a valid space status."
        )
        self._updated_by = field(by, "Officer")
        self._status = SpaceStatus(status)
        self._updated_at = time
