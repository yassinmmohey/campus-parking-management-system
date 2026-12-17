"""Parking zone domain model."""

from dataclasses import dataclass
from datetime import datetime

from .enums import SpaceStatus
from .parking_space import ParkingSpace


@dataclass(slots=True, repr=False)
class ParkingZone:
    """Parking zone with read-only public attributes."""

    _zone_id: str
    _name: str
    _general: bool
    _spaces: tuple[ParkingSpace, ...] = ()

    @property
    def zone_id(self) -> str:
        """Return the zone id."""
        return self._zone_id

    @property
    def name(self) -> str:
        """Return the name."""
        return self._name

    @property
    def general(self) -> bool:
        """Return the general."""
        return self._general

    @property
    def spaces(self) -> tuple[ParkingSpace, ...]:
        """Return the spaces."""
        return self._spaces

    def free_count(self) -> int:
        """Count usable spaces only."""
        return sum(s.status == SpaceStatus.FREE for s in self.spaces)

    def last_update(self) -> datetime | None:
        """Return the latest observation or None for an empty zone."""
        return max((s.updated_at for s in self.spaces), default=None)
