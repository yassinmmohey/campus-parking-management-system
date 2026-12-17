"""UC14 and UC15 occupancy."""

from app.models.parking_space import ParkingSpace
from app.services.audit_service import Service


class SpaceService(Service):
    """Officer observations are independent of crossings."""

    def update(self, actor: str, key: str, status: str) -> ParkingSpace:
        """Accept only a known space."""
        space = self.r.space.get(space_id=key)
        space.update(status, actor, self.clock.now())
        self.r.space.save(space)
        self.audit(actor, "space", key, "updated", status)
        return space

    def availability(self) -> list[dict]:
        """Retrieve fresh general totals."""
        return self.r.space.availability()
