"""Reset the complete Phase 2 fixture between alternatives."""

import sqlite3
from collections.abc import Iterator
from datetime import date, datetime
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash

from app.database import connect, initialize
from app.models.account import Account
from app.models.enums import Role
from app.repositories import build_stores
from app.services.clock import FixedClock
from app.services.container import Services, build_services

NOW = datetime(2026, 12, 18, 10)
START = date(2026, 9, 20)
END = date(2027, 1, 20)
HASH = generate_password_hash("Password1", method="pbkdf2:sha256:1000")


@pytest.fixture
def clock() -> FixedClock:
    """Expose a movable Cairo clock."""
    return FixedClock(NOW)


@pytest.fixture
def db(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    """Isolate the storage for each test."""
    path = tmp_path / "parking.db"
    initialize(path)
    conn = connect(path)
    yield conn
    conn.close()


@pytest.fixture
def s(
    db: sqlite3.Connection, clock: FixedClock, request: pytest.FixtureRequest
) -> Services:
    """Set up a clean campus, optionally before onboarding or configuration."""
    services = build_services(build_stores(db), clock)
    scenario = getattr(request, "param", "")
    data = {
        "S100": "student",
        "S101": "student",
        "S102": "student",
        "A1": "administrator",
        "O1": "officer",
        "O2": "officer",
        "E200": "employee",
        "E201": "employee",
    }
    with db:
        db.execute("BEGIN")
        for uid, role in data.items():
            if scenario == "onboard" and uid == "S101":
                continue
            services.r.account.add(
                Account(
                    uid,
                    "Test " + uid,
                    "",
                    Role(role),
                    HASH,
                    True,
                    0,
                    None,
                    uid == "S102",
                )
            )
        if scenario != "empty":
            services.setup.term("A1", START, END)
            services.setup.upload(
                "A1",
                START,
                (
                    "university_id,name,role\n"
                    + "".join(f"{k},Test {k},{v}\n" for k, v in data.items())
                ).encode(),
            )
            services.setup.gate("A1", "G1", "North")
            for zone in ("ZA", "ZB"):
                services.setup.zone("A1", zone, zone, True)
                services.setup.spaces("A1", zone, zone + "-", 100)
    return services
