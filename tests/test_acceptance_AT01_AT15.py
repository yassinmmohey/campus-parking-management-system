"""Executable Phase 2 acceptance table with isolated alternatives."""

from datetime import timedelta
from pathlib import Path
from sqlite3 import Connection

import pytest

from app.models.enums import DenyReason
from app.services.clock import FixedClock
from app.services.container import Services
from app.services.errors import (
    ConflictError,
    NotFound,
    PermissionDenied,
    ValidationError,
)

from .conftest import END, NOW, START
from .helpers import approve, fine, guest, p1, submit


def test_AT01_access(s: Services, clock: FixedClock) -> None:
    """AT01 Requirement tracked: FR1. HTTP permissions are also checked in the matrix."""
    # Arrange and exercise both roles.
    for uid, role in [("S100", "student"), ("A1", "administrator")]:
        user, token = s.auth.login(uid, "Password1")
        assert user.role == role and s.auth.resolve(token, True).role == role
    assert s.auth.login("?", "X")[1] == "Invalid university ID or password"
    for _ in range(4):
        assert s.auth.login("S100", "x")[1] == "Invalid university ID or password"
    assert "locked" in s.auth.login("S100", "x")[1]
    assert s.r.account.get(university_id="S100").locked_until == NOW.replace(minute=15)
    clock.time = NOW.replace(minute=10)
    assert not s.auth.login("S100", "Password1")[0]
    clock.time = NOW.replace(minute=16)
    assert s.auth.login("S100", "Password1")[0].failed_attempts == 0
    temp = s.auth.login("S102", "Password1")[0]
    with pytest.raises(ValidationError):
        s.auth.change(temp, "weak")
    assert temp.temporary_password
    s.auth.change(temp, "Newpass9")
    assert not temp.temporary_password


@pytest.mark.parametrize("s", ["onboard"], indirect=True)
def test_AT02_accounts(s: Services, tmp_path: Path) -> None:
    """AT02 Requirement tracked: FR2. Eligible onboarding and immediate withdrawal."""
    p1(s, tmp_path)
    password = s.accounts.create("A1", "S101")
    assert s.auth.login("S101", password)[0].temporary_password
    for uid in ("S101", "X999"):
        with pytest.raises(ValidationError):
            s.accounts.create("A1", uid)
    s.accounts.deactivate("A1", "S100", "Left")
    assert not s.auth.login("S100", "Password1")[0]
    item = s.r.permit.get(permit_id="P1")
    assert (item.status, item.revocation_reason) == ("revoked", "account deactivated")


@pytest.mark.parametrize("s", ["empty"], indirect=True)
def test_AT03_setup(s: Services) -> None:
    """AT03 Requirement tracked: FR3. Bad uploads preserve the previous roster."""
    s.setup.term("A1", START, END)
    for end in (START, START - timedelta(days=1), END):
        with pytest.raises(ValidationError):
            s.setup.term("A1", START, end)
    csv = b"UNIVERSITY_ID,name,role\nS100,Mona,student\n"
    s.setup.upload("A1", START, csv)
    for bad in (
        b"university_id,name",
        csv + b"S100,Ali,employee",
        csv + b"Y,,employee",
        csv + b"Y,B,bad",
    ):
        with pytest.raises(ValidationError):
            s.setup.upload("A1", START, bad)
        assert s.setup.eligible("S100") == ("Mona", "student")
    s.setup.gate("A1", "G2", "South")
    s.setup.zone("A1", "ZC", "West", True)
    s.setup.spaces("A1", "ZC", "ZC-001")
    with pytest.raises(ValidationError):
        s.setup.spaces("A1", "ZC", "ZC-001")
    with pytest.raises(ConflictError):
        s.setup.gate("A1", "G2", "South")
    assert s.r.space.count(zone_id="ZC") == 1


def test_AT04_registration(s: Services, tmp_path: Path) -> None:
    """AT04 Requirement tracked: FR4. Isolate each error before filling both slots."""
    pdf = b"%PDF-".ljust(4 * 1024**2)
    item = submit(s, tmp_path, "ABC1234", data=pdf)
    assert item.status == "pending" and s.r.permit.count() == 0
    assert (tmp_path / item.evidence).read_bytes() == pdf
    for changes, why in [
        ({"colour": ""}, "Colour"),
        ({"owner": "X999"}, "eligibility"),
        ({"data": pdf + pdf[: 2 * 1024**2]}, "5 MB"),
        ({"data": b"PK"}, "PDF"),
        ({"filename": "f.docx"}, "PDF"),
        ({"plate": "abc-1234"}, "already"),
    ]:
        with pytest.raises(ValidationError, match=why):
            submit(s, tmp_path, **changes)
    submit(s, tmp_path, "B")
    with pytest.raises(ValidationError, match="two"):
        submit(s, tmp_path, "C")
    assert s.r.registration.count() == 2


def test_AT05_review(s: Services, tmp_path: Path) -> None:
    """AT05 Requirement tracked: FR5. One permit and a visible resubmission route."""
    item = approve(s, tmp_path)
    assert (item.type, item.plate, item.start, item.expiry.isoformat()) == (
        "student",
        "A",
        NOW,
        "2027-01-20T23:59:00",
    )
    second = submit(s, tmp_path, "B")
    assert "move" in s.registration.review("A1", second.registration_id, True)
    assert s.r.permit.count() == 1 and s.r.registration.count(status="approved") == 2
    other = submit(s, tmp_path, "C", "E200")
    s.registration.review("A1", other.registration_id, False, "Blurred")
    assert s.r.registration.get(owner="E200").rejection_reason == "Blurred"
    assert submit(s, tmp_path, "C", "E200").status == "pending"


@pytest.mark.parametrize("revoke", [True, False])
def test_AT06_permit(
    s: Services, tmp_path: Path, clock: FixedClock, revoke: bool
) -> None:
    """AT06 Requirement tracked: FR6. Check ownership, expiry, revocation and audit."""
    p1(s, tmp_path)
    other = approve(s, tmp_path, "V", "E200")
    with pytest.raises(PermissionDenied):
        s.permits.own("S100", other.credential_id)
    clock.time = NOW.replace(hour=17, minute=59)
    item = s.permits.own("S100", "P1")
    assert (item.plate, item.type, item.status, item.start, item.expiry) == (
        "A",
        "student",
        "active",
        NOW,
        NOW.replace(hour=18),
    )
    assert s.gate.check("G1", "A", "P1", clock.time).allowed
    if revoke:
        s.permits.revoke("A1", "P1", "Lost")
        assert s.r.audit_log.get(entity_id="P1").details == "Lost"
    else:
        clock.time = NOW.replace(hour=18)
        assert s.permits.own("S100", "P1").status == "expired"
        assert s.r.audit_log.get(entity_id="P1").actor == "system"
    assert not s.gate.check("G1", "A", "P1", clock.time).allowed


@pytest.mark.parametrize("accept", [True, False])
def test_AT07_move(s: Services, tmp_path: Path, accept: bool) -> None:
    """AT07 Requirement tracked: FR7. Reject or atomically transfer one permit."""
    first = p1(s, tmp_path)
    with pytest.raises(ValidationError, match="two"):
        s.permits.move("S100")
    approve(s, tmp_path, "B")
    request = s.permits.move("S100")
    with pytest.raises(ValidationError, match="pending"):
        s.permits.move("S100")
    s.permits.review("A1", request.request_id, accept)
    current = s.permits.active("S100")
    assert s.r.permit.count(status="active") == 1
    assert current.expiry == first.expiry and current.plate == ("B" if accept else "A")
    assert s.permits.own("S100", "P1").revocation_reason == (
        "vehicle change" if accept else ""
    )


def test_AT08_availability(s: Services, clock: FixedClock) -> None:
    """AT08 Requirement tracked: FR8. A later officer observation wins."""
    for i, status in enumerate(("occupied", "restricted", "closed"), 1):
        s.spaces.update("O1", f"ZA-00{i}", status)
        assert s.spaces.availability()[0]["free"] == 100 - i
    with pytest.raises(NotFound):
        s.spaces.update("O1", "XYZ", "free")
    clock.time += timedelta(minutes=1)
    s.spaces.update("O2", "ZA-001", "free")
    row = s.spaces.availability()[0]
    assert (row["free"], row["updated"]) == (98, clock.time.isoformat())
    assert s.r.space.get(space_id="ZA-001").updated_by == "O2"


def test_AT09_visitor(s: Services) -> None:
    """AT09 Requirement tracked: FR9. Limits, boundaries and host details."""
    for changes, reason in [
        ({"contact": ""}, "contact"),
        ({"start": NOW - timedelta(seconds=1)}, "past"),
        ({"start": NOW + timedelta(days=15)}, "14 days"),
    ]:
        with pytest.raises(ValidationError, match=reason):
            guest(s, **changes)
    rejected = guest(s)
    assert not s.gate.check("G1", "V", rejected.request_id, NOW).allowed
    assert (
        s.passes.review("A1", rejected.request_id, False, "Missing").rejection_reason
        == "Missing"
    )
    assert not s.gate.check("G1", "V", rejected.request_id, NOW).allowed
    guest(s, start=NOW + timedelta(days=14))
    guest(s)
    tomorrow = NOW + timedelta(days=1)
    third = guest(s, start=tomorrow)
    assert third.status == "pending" and third.credential_id is None
    key = s.passes.review("A1", third.request_id, True).credential_id
    view = s.passes.own("E200", key)
    assert (view.start, view.expiry, view.plate, view.status) == (
        tomorrow,
        tomorrow.replace(hour=18),
        "V",
        "approved",
    )
    with pytest.raises(ValidationError, match="three"):
        guest(s)


def test_AT10_gate(s: Services, tmp_path: Path, db: Connection) -> None:
    """AT10 Requirement tracked: FR10. Exercise all ordered refusals and side effects."""
    p1(s, tmp_path)
    # Act at all four boundary instants.
    for h, m, allow in [(9, 59, False), (10, 0, True), (17, 59, True), (18, 0, False)]:
        assert (
            s.gate.check("G1", "A", "P1", NOW.replace(hour=h, minute=m)).is_allowed()
            == allow
        )
    item = s.passes.review("A1", guest(s).request_id, True)
    assert all(
        s.gate.check("G1", "V", item.credential_id, NOW).allowed for _ in range(2)
    )
    pending = guest(s)
    db.execute("UPDATE space SET status='occupied'")
    assert s.gate.check("G1", "A", "P1", NOW).reason == DenyReason.FULL
    for _ in range(3):
        fine(s)
    assert s.gate.check("G1", "A", "P1", NOW).reason == DenyReason.SUSPENDED
    assert s.gate.check("G1", "A", "P1", NOW.replace(hour=18)).reason == DenyReason.TIME
    for _ in range(2):
        assert (
            s.gate.check("G1", "V", pending.request_id, NOW.replace(hour=9)).reason
            == DenyReason.PENDING
        )
        if _ == 0:
            s.passes.review("A1", pending.request_id, False, "Invalid")
    s.permits.revoke("A1", "P1", "Lost")
    assert (
        s.gate.check("G1", "A", "P1", NOW.replace(hour=19)).reason == DenyReason.REVOKED
    )
    assert s.gate.check("G1", "B", "P1", NOW).reason == DenyReason.MATCH
    assert s.gate.check("G9", "B", "P1", NOW).reason == DenyReason.GATE
    rows = s.r.gate_decision.all()
    assert len(rows) == 14 and all(
        x.plate and x.gate_id and x.time and x.credential_id and (x.allowed or x.reason)
        for x in rows
    )
    assert not s.r.crossing.count() and s.r.space.count(status="occupied") == 200


def test_AT11_crossings(s: Services, tmp_path: Path) -> None:
    """AT11 Requirement tracked: FR11. Idempotence and anomalous observations."""
    p1(s, tmp_path)
    s.gate.check("G1", "A", "P1", NOW)
    assert s.r.crossing.count() == 0
    for duplicate in (False, True):
        item, flag = s.gate.crossing("G1", "A", "M1", "entry", NOW)
        assert flag == duplicate and not item.needs_review
    s.permits.revoke("A1", "P1", "Test")
    assert not s.gate.crossing("G1", "A", "M2", "exit", NOW)[0].needs_review
    assert s.gate.crossing("G1", "A", "M3", "entry", NOW)[0].needs_review
    assert s.gate.crossing("G1", "B", "M4", "exit", NOW)[0].needs_review
    assert s.r.crossing.count() == 4


def test_AT12_enforcement(s: Services, tmp_path: Path, clock: FixedClock) -> None:
    """AT12 Requirement tracked: FR12. One seven-day suspension across both plates."""
    p1(s, tmp_path)
    approve(s, tmp_path, "B")
    v = s.passes.review("A1", guest(s, "B").request_id, True)
    fine(s)
    fine(s, "B")
    third = fine(s)
    assert third.calculate_fine() == third.amount == 300 and third.status == "unpaid"
    for plate, key in (("A", "P1"), ("B", v.credential_id)):
        assert s.gate.check("G1", plate, key, NOW).reason == "suspended"
    assert s.gate.crossing("G1", "A", "M1", "exit", NOW)[0].direction == "exit"
    clock.time += timedelta(hours=1)
    fine(s)
    block = s.r.suspension.get(subject_key="owner:S100")
    assert (
        block.start == NOW
        and block.end == NOW + timedelta(days=7)
        and s.r.suspension.count() == 1
    )
    with pytest.raises(ValidationError, match="future"):
        s.violations.record("O1", "A", NOW + timedelta(days=1), "ZA", ["outside"])
    assert fine(s, "X").subject_key == "plate:X"


def test_AT13_cancel(s: Services, clock: FixedClock) -> None:
    """AT13 Requirement tracked: FR13. End early only if count falls below three."""
    a, b, _c = [fine(s) for _ in range(3)]
    s.payments.record("A1", a.violation_id, "R1", "300", NOW.date())
    with pytest.raises(ValidationError):
        s.violations.cancel("A1", a.violation_id, "Paid")
    clock.time += timedelta(minutes=5)
    s.violations.cancel("A1", b.violation_id, "Mistake")
    assert s.r.suspension.get().ended_at == clock.time
    assert s.violations.report(plate="A")["total"] == 300
    assert s.r.violation.count(status__ne="cancelled") == 2
    fine(s)
    assert s.r.suspension.count() == 1 and not s.r.suspension.get().is_active_at(
        clock.time
    )


def test_AT14_privacy(s: Services, tmp_path: Path) -> None:
    """AT14 Requirement tracked: FR14. Own and visitor scopes plus HTTP cross-user tests."""
    p1(s, tmp_path)
    for _ in range(3):
        fine(s)
    report = s.violations.report(owner="S100")
    assert report["total"] == 900 and report["suspensions"][0].start == NOW
    assert all(
        v.violation_id
        and v.incident_time == NOW
        and v.categories
        and v.amount == 300
        and v.status == "unpaid"
        for v in report["rows"]
    )
    fine(s, "V")
    for host in ("E200", "E201"):
        item = s.passes.review("A1", guest(s, host=host).request_id, True)
        if host == "E201":
            with pytest.raises(PermissionDenied):
                s.passes.own("E200", item.credential_id)
        else:
            assert (
                s.violations.report(plate=s.passes.own(host, item.credential_id).plate)[
                    "total"
                ]
                == 300
            )
    assert s.violations.report(owner="E200")["total"] == 0


def test_AT15_payment(s: Services) -> None:
    """AT15 Requirement tracked: FR15. Exact external receipt, HTTP role tests separately."""
    a, b, _c, d = [fine(s).violation_id for _ in range(4)]
    before = s.r.suspension.get().end
    s.payments.record("A1", a, "R1", "300", NOW.date())
    assert s.r.violation.get(violation_id=a).status == "paid"
    assert s.violations.report(plate="A")["total"] == 900
    assert s.r.suspension.get().end == before
    s.violations.cancel("A1", d, "Error")
    for key, ref, amount, days in [
        (b, "R1", "300", 0),
        (b, "R2", "200", 0),
        (b, "R2", "300", 1),
        (a, "R2", "300", 0),
        (d, "R2", "300", 0),
    ]:
        with pytest.raises(ValidationError):
            s.payments.record("A1", key, ref, amount, NOW.date() + timedelta(days=days))
    assert s.r.payment.count() == 1
