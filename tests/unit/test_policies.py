"""Additional rule and rollback tests for the most consequential boundaries."""

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from sqlite3 import Connection, IntegrityError

import pytest

from app.database import transaction
from app.models.enums import Category, DenyReason, SpaceStatus
from app.models.parking_space import ParkingSpace
from app.models.parking_zone import ParkingZone
from app.services.clock import FixedClock
from app.services.container import Services
from app.services.errors import ValidationError
from app.services.fine_rules import FineCalculator, FineCategory
from app.services.gate_rules import Check, GateRuleChain
from app.utils.files import evidence
from tests.conftest import NOW
from tests.helpers import approve, fine, guest, p1, submit


def test_individual_rules(s: Services, tmp_path: Path) -> None:
    """Match each strategy to its literal contract and priority."""
    item = p1(s, tmp_path)
    ctx = Check(True, "A", item, NOW, False, True)
    chain = GateRuleChain()
    assert chain.evaluate(ctx) == ""
    changes = [
        dict(registered=False),
        dict(plate="X"),
        dict(credential=replace(item, _status="revoked")),
        dict(credential=guest(s, "A")),
        dict(time=item.expiry),
        dict(suspended=True),
        dict(free=False),
    ]
    for rule, params, reason in zip(chain.rules, changes, DenyReason, strict=True):
        assert rule.evaluate(replace(ctx, **params)) == reason.value
        assert chain.evaluate(replace(ctx, **params)) == reason.value
    assert (
        chain.evaluate(replace(ctx, registered=False, credential=None, free=False))
        == "unregistered gate ID"
    )


def test_move_rollback(
    s: Services, db: Connection, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A fault after revocation restores the original permit and audit history."""
    p1(s, tmp_path)
    approve(s, tmp_path, "B")
    req = s.permits.move("S100")
    before = s.r.audit_log.count()

    def fail(*args: object) -> None:
        """Inject a failed insert during transfer."""
        raise RuntimeError("failure")

    monkeypatch.setattr(s.r.permit, "add", fail)
    with pytest.raises(RuntimeError), transaction(db):
        s.permits.review("A1", req.request_id, True)
    assert s.permits.active("S100").credential_id == "P1"
    assert (
        s.r.permit_move_request.get().status == "pending"
        and s.r.audit_log.count() == before
    )


def test_database_constraints(s: Services, db: Connection, tmp_path: Path) -> None:
    """SQLite is the last defense even if service validation is bypassed."""
    p1(s, tmp_path)
    assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert db.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    with pytest.raises(IntegrityError, match="registration.plate"):
        db.execute(
            """INSERT INTO registration SELECT 'other',plate,make,colour,'other',original_name,owner,name,contact,status,rejection_reason FROM registration"""
        )
    with pytest.raises(IntegrityError, match="permit.owner"):
        db.execute(
            """INSERT INTO permit SELECT 'P2',plate,start,expiry,type,owner,registration_id,status,revocation_reason FROM permit"""
        )
    assert "Password1" not in s.r.account.get(university_id="S100").password_hash


def test_semester_missing(s: Services, clock: FixedClock, tmp_path: Path) -> None:
    """A pending application cannot be approved after the final teaching date."""
    reg = submit(s, tmp_path)
    clock.time = NOW.replace(year=2028)
    with pytest.raises(ValidationError, match="current semester"):
        s.registration.review("A1", reg.registration_id, True)
    with pytest.raises(ValidationError, match="incident date"):
        s.violations.record("O1", "A", clock.time, "Main", ["outside"])
    assert s.r.registration.get().status == "pending"


def test_suspension_boundaries(s: Services, clock: FixedClock) -> None:
    """An unregistered plate is blocked for exactly seven days, once per term."""
    for _ in range(4):
        fine(s, "XYZ")
    block = s.r.suspension.get(subject_key="plate:XYZ")
    assert block.is_active_at(block.start) and not block.is_active_at(block.end)
    s.violations.cancel("A1", s.r.violation.get().violation_id, "Wrong")
    assert s.r.suspension.get().ended_at is None
    clock.time = block.end + timedelta(seconds=1)
    fine(s, "XYZ")
    assert s.r.suspension.count() == 1 and not s.r.suspension.get().is_active_at(
        clock.time
    )


def test_crossing_order(s: Services, tmp_path: Path) -> None:
    """Later decisions and different gates do not authorize an earlier crossing."""
    p1(s, tmp_path)
    s.setup.gate("A1", "G2", "South")
    s.gate.check("G1", "A", "P1", NOW)
    assert s.gate.crossing("G1", "A", "1", "entry", NOW - timedelta(seconds=1))[
        0
    ].needs_review
    assert s.gate.crossing("G2", "A", "2", "entry", NOW)[0].needs_review
    assert not s.gate.crossing("G1", "A", "3", "entry", NOW)[0].needs_review
    assert not s.gate.crossing("G2", "A", "4", "exit", NOW)[0].needs_review
    assert s.gate.crossing("G2", "A", "5", "exit", NOW)[0].needs_review


def test_file_validation() -> None:
    """Check signatures, exact size and safe display name."""
    for name, prefix in [
        ("a.PDF", b"%PDF-"),
        ("b.jpg", b"\xff\xd8\xff"),
        ("c.png", b"\x89PNG\r\n\x1a\n"),
    ]:
        assert evidence("../" + name, prefix.ljust(5 * 1024**2)) == name
        for invalid in (b"PK", prefix.ljust(5 * 1024**2 + 1)):
            with pytest.raises(ValidationError):
                evidence(name, invalid)


def test_domain_zone_and_tariff() -> None:
    """Verify a pure zone snapshot and substitute pricing strategy."""
    spaces = tuple(
        ParkingSpace(str(i), status, "O1", NOW, "Z")
        for i, status in enumerate(SpaceStatus)
    )
    zone = ParkingZone("Z", "Main", True, spaces)
    assert zone.free_count() == 1 and zone.last_update() == NOW
    assert (
        FineCalculator((FineCategory(Category.OUTSIDE, Decimal(20)),)).calculate(
            (Category.OUTSIDE,)
        )
        == 20
    )


@pytest.mark.parametrize(
    "location,choices", [("", ["outside"]), ("ZA", []), ("ZA", ["invented"])]
)
def test_incident_fields(s: Services, location: str, choices: list[str]) -> None:
    """Reject incomplete or unknown incident details."""
    with pytest.raises(ValidationError):
        s.violations.record("O1", "A", NOW, location, choices)
    assert s.r.violation.count() == 0
