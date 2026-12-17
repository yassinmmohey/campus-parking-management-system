"""NFR5 and NFR6 recovery, replay, retention and concurrent writes."""

import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from sqlite3 import Connection, IntegrityError
from threading import Barrier

import pytest

from app.database import connect, transaction
from app.repositories import build_stores
from app.services.clock import FixedClock
from app.services.container import Services, build_services
from app.services.errors import ValidationError

from .conftest import NOW
from .helpers import approve, fine, guest, submit


def test_restart(s: Services, db: Connection, tmp_path: Path) -> None:
    """Recover a complete committed workflow through a new connection."""
    with transaction(db):
        item = approve(s, tmp_path)
        visitor = s.passes.review("A1", guest(s).request_id, True)
        s.gate.check("G1", "A", item.credential_id, NOW)
        s.gate.crossing("G1", "A", "M1", "entry", NOW)
        s.spaces.update("O1", "ZA-001", "occupied")
        violations = [fine(s) for _ in range(3)]
        s.payments.record(
            "A1", violations[0].violation_id, "Receipt", "300", NOW.date()
        )
        s.violations.cancel("A1", violations[1].violation_id, "Error")
    count = s.r.audit_log.count()
    db.close()
    reopened = connect(tmp_path / "parking.db")
    try:
        r = build_stores(reopened)
        assert r.permit.get().credential_id == item.credential_id
        assert (tmp_path / r.registration.get().evidence).read_bytes() == b"%PDF-1.4"
        assert r.visitor_pass.get().credential_id == visitor.credential_id
        assert r.gate_decision.get().allowed and r.crossing.get().message_id == "M1"
        assert r.space.get(space_id="ZA-001").status == "occupied"
        assert (
            r.violation.count() == 3
            and r.payment.count() == 1
            and r.suspension.get().ended_at == NOW
        )
        assert r.audit_log.count() == count and r.account.count() == 8
    finally:
        reopened.close()


def test_replay_100(s: Services, db: Connection) -> None:
    """Replaying 100 committed messages twice inserts zero duplicates."""
    for attempt in range(3):
        for i in range(100):
            with transaction(db):
                _item, duplicate = s.gate.crossing(
                    "G1", "a", f"M{i}", "entry" if i % 2 == 0 else "exit", NOW
                )
                assert duplicate == bool(attempt)
        assert s.r.crossing.count() == 100


def test_sample_20_changes(s: Services, tmp_path: Path, db: Connection) -> None:
    """Sample across 30+ mixed changes and prohibit log edits at the DB level."""
    start = s.r.audit_log.count()
    permit = approve(s, tmp_path)
    s.permits.revoke("A1", permit.credential_id, "Lost")
    s.passes.review("A1", guest(s).request_id, True)
    for i in range(8):
        s.spaces.update("O1", f"ZA-{i + 1:03}", "closed")
        v = fine(s)
        if i % 2:
            s.violations.cancel("A1", v.violation_id, "Mistake")
        else:
            s.payments.record("A1", v.violation_id, str(i), "300", NOW.date())
    rows = s.r.audit_log.all(audit_id__gt=start)
    assert {
        "payment",
        "violation",
        "permit",
        "visitor_pass",
        "space",
        "suspension",
    } <= {e.entity for e in rows}
    assert {"paid", "cancelled", "revoked", "issued", "requested", "approved"} <= {
        e.action for e in rows
    }
    for entry in random.Random(26).sample(rows, 20):
        assert (
            entry.actor
            and entry.entity_id
            and isinstance(entry.timestamp, datetime)
            and entry.timestamp.tzinfo is None
        )
    with pytest.raises(IntegrityError):
        db.execute("UPDATE audit_log SET actor='Other'")
    with pytest.raises(IntegrityError):
        db.execute("DELETE FROM audit_log")
    assert s.r.audit_log.count() == start + len(rows)


def test_duplicate_race(s: Services, tmp_path: Path, clock: FixedClock) -> None:
    """S1. Two independent writers attempt the same canonical plate."""
    ready = Barrier(2)

    def compete(driver: str) -> bool:
        """Start both requests before either acquires the write lock."""
        db = connect(tmp_path / "parking.db")
        stores = build_stores(db)
        try:
            ready.wait(timeout=5)
            with transaction(db):
                submit(
                    build_services(stores, clock),
                    tmp_path,
                    "a-1" if driver == "S100" else "A 1",
                    driver,
                )
            return True
        except ValidationError:
            return False
        finally:
            db.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(compete, ["S100", "S101"])) == 1
    assert s.r.registration.count(plate="A1") == 1
