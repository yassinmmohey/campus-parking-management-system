"""Readable setup actions shared by acceptance and regression tests."""

from datetime import datetime
from pathlib import Path
from typing import Any

from app.models.enums import PermitType
from app.models.permit import Permit
from app.models.registration import Registration
from app.models.violation import Violation
from app.models.visitor_pass import VisitorPass
from app.services.container import Services

from .conftest import NOW


def submit(
    s: Services, path: Path, plate: str = "A", owner: str = "S100", **overrides: Any
) -> Registration:
    """Supply a complete application, varying one detail."""
    data = {
        "uid": owner,
        "name": "Mona",
        "contact": "123",
        "plate": plate,
        "make": "Kia",
        "colour": "Blue",
        "filename": "proof.pdf",
        "data": b"%PDF-1.4",
        "uploads": path,
    }
    return s.registration.submit(owner, **(data | overrides))


def approve(s: Services, path: Path, plate: str = "A", owner: str = "S100") -> Permit:
    """Approve one registration and retrieve the active permit."""
    reg = submit(s, path, plate, owner)
    s.registration.review("A1", reg.registration_id, True)
    return s.permits.active(owner)


def p1(s: Services, path: Path) -> Permit:
    """Arrange the short 10:00 to 18:00 P1 window."""
    reg = submit(s, path)
    reg.approve()
    s.r.registration.save(reg)
    item = Permit(
        "P1",
        "A",
        NOW,
        NOW.replace(hour=18),
        PermitType.STUDENT,
        "S100",
        reg.registration_id,
    )
    s.r.permit.add(item)
    return item


def guest(
    s: Services,
    plate: str = "V",
    start: datetime = NOW,
    host: str = "E200",
    contact: str = "555",
) -> VisitorPass:
    """Create a pending visitor request."""
    return s.passes.request(host, "Nadia", contact, plate, "Seminar", start)


def fine(s: Services, plate: str = "A") -> Violation:
    """Record one multi-category incident."""
    return s.violations.record("O1", plate, NOW, "North", ["outside", "blocking"])[0]
