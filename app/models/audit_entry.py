"""Audit entry domain model."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True, repr=False)
class AuditEntry:
    """Audit entry with read-only public attributes."""

    _actor: str
    _action: str
    _entity: str
    _entity_id: str
    _timestamp: datetime
    _details: str
    _audit_id: int | None = None

    @property
    def actor(self) -> str:
        """Return the actor."""
        return self._actor

    @property
    def action(self) -> str:
        """Return the action."""
        return self._action

    @property
    def entity(self) -> str:
        """Return the entity."""
        return self._entity

    @property
    def entity_id(self) -> str:
        """Return the entity id."""
        return self._entity_id

    @property
    def timestamp(self) -> datetime:
        """Return the timestamp."""
        return self._timestamp

    @property
    def details(self) -> str:
        """Return the details."""
        return self._details

    @property
    def audit_id(self) -> int | None:
        """Return the audit id."""
        return self._audit_id
