"""Populate an empty development campus with synthetic accounts and two zones."""

import argparse
from datetime import date, timedelta

from bootstrap import open_campus
from werkzeug.security import generate_password_hash

from app.config import Config
from app.database import transaction
from app.models.account import Account
from app.models.enums import Role
from app.services.container import Services

PEOPLE = [
    ("A1", "Salma Karim", "administrator", "Admin#2026a"),
    ("O1", "Omar Adel", "officer", "Officer#2026a"),
    ("O2", "Noura Samir", "officer", "Officer#2026b"),
    ("S100", "Mariam Hassan", "student", "Student#2026a"),
    ("S101", "Ali Khaled", "student", "Student#2026b"),
    ("S102", "Hana Amin", "student", "Temp#12345"),
    ("E200", "Yara Mostafa", "employee", "Employee#2026a"),
]


def calendar(s: Services, roster: str) -> None:
    """Preserve the course fixture even on a machine outside the demonstration dates."""
    start, end = date(2026, 9, 20), date(2027, 1, 20)
    today = s.clock.now().date()
    periods = [(start, end)]
    if today < start:
        periods.append((today - timedelta(days=100), start - timedelta(days=1)))
    elif today > end:
        periods.append((end + timedelta(days=1), today + timedelta(days=120)))
    for a, b in periods:
        s.setup.term("A1", a, b)
        s.setup.upload("A1", a, roster.encode())


def seed(load: bool = False) -> None:
    """Create the fixture once. The load option is for disposable benchmark copies."""
    db, s = open_campus()
    try:
        with transaction(db):
            if s.r.account.count() or s.r.semester.count():
                print(
                    "Existing campus preserved. To recreate a demo, use the reset script."
                )
                return
            roster = "university_id,name,role\nS103,Laila Gamal,student\n"
            for uid, name, role, password in PEOPLE:
                s.r.account.add(
                    Account(
                        uid,
                        name,
                        "",
                        Role(role),
                        generate_password_hash(password),
                        True,
                        0,
                        None,
                        uid == "S102",
                    )
                )
                s.audit.write("IT", "account", uid, "created", "demo")
                roster += f"{uid},{name},{role}\n"
            if load:
                hashed = generate_password_hash("Bench#2026a")
                for i in range(5000 - len(PEOPLE)):
                    uid = f"L{i:04}"
                    s.r.account.add(
                        Account(
                            uid,
                            "Load test",
                            "",
                            Role.STUDENT,
                            hashed,
                            True,
                            0,
                            None,
                            False,
                        )
                    )
                    s.audit.write("IT", "account", uid, "created", "benchmark")
                    roster += f"{uid},Load test,student\n"
            calendar(s, roster)
            for gate, location in [("G1", "Main entrance"), ("G2", "Library entrance")]:
                s.setup.gate("A1", gate, location)
            for key, name, busy in [("ZA", "Main campus", 31), ("ZB", "Library", 54)]:
                s.setup.zone("A1", key, name, True)
                s.setup.spaces("A1", key, key + "-", 100)
                for i in range(1, busy + 1):
                    s.spaces.update(
                        "O1",
                        f"{key}-{i * 37 % 100 + 1:03}",
                        "restricted" if i == 1 else "closed" if i == 2 else "occupied",
                    )
        (Config.DATA / ".demo").touch()
        print(
            "Demo ready.",
            s.r.account.count(),
            "accounts and",
            s.r.space.count(),
            "spaces.",
        )
        print(
            "Gate API key:",
            Config.GATE_API_KEY
            if Config.GATE_API_KEY == "campus-demo-2026"
            else "custom environment value",
        )
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--load",
        action="store_true",
        help="Create 5,000 accounts in an empty benchmark installation.",
    )
    seed(parser.parse_args().load)
