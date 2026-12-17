"""HTTP acceptance, privacy, role matrix and failure isolation."""

from datetime import timedelta
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from flask import Flask
from flask.testing import FlaskClient
from werkzeug.test import TestResponse as Response

from app import create_app
from app.config import TestConfig
from app.services.clock import FixedClock
from app.services.container import Services
from app.services.gate_service import GateService

from .conftest import NOW
from .helpers import fine, guest, p1, submit


@pytest.fixture
def web(tmp_path: Path, clock: FixedClock, s: Services) -> Flask:
    """Use the same temp file for fixture setup and HTTP clients."""
    return create_app(TestConfig, data=tmp_path, clock=clock)


def token(c: FlaskClient) -> str:
    """Read the signed client's CSRF value."""
    with c.session_transaction() as state:
        return state["csrf"]


def post(c: FlaskClient, url: str, **data: Any) -> Response:
    """Simulate a form with an authentic session token."""
    return c.post(url, data=dict(csrf=token(c), **data))


def login(c: FlaskClient, uid: str, password: str = "Password1") -> Response:
    """Start a browser session and load its landing page."""
    c.get("/login")
    result = post(c, "/login", university_id=uid, password=password)
    return c.get(result.location) if result.location else result


@pytest.mark.parametrize("uid", ["S100", "E200", "A1", "O1"])
def test_role_matrix(web: Flask, uid: str, s: Services, tmp_path: Path) -> None:
    """FR1, FR6, FR14, FR15. Check every role across protected page groups."""
    c = web.test_client()
    v = fine(s)
    permit = p1(s, tmp_path)
    reg = submit(s, tmp_path, "B", uploads=tmp_path / "uploads")
    visitor = s.passes.review("A1", guest(s).request_id, True)
    assert c.get("/").location == "/login"
    assert login(c, uid).status_code == 200
    groups = [
        (
            ("S100", "E200", "A1", "O1"),
            ["/", "/spaces", "/api/spaces/availability", "/about", "/change-password"],
        ),
        (
            ("S100", "E200"),
            ["/driver/registrations/new", "/driver/permit", "/driver/violations"],
        ),
        (
            ("E200",),
            [
                "/host/passes",
                "/host/passes/new",
                f"/host/passes/{visitor.credential_id}/violations",
            ],
        ),
        (("O1", "A1"), ["/gate-simulator"]),
        (
            ("O1",),
            [
                "/officer/" + p
                for p in (
                    "crossings",
                    "crossings/new",
                    "gate-log",
                    "plates",
                    "plates/V",
                    "spaces",
                    "violations/new",
                )
            ],
        ),
        (
            ("A1",),
            [
                "/admin/" + p
                for p in (
                    "accounts",
                    "setup",
                    "sample.csv",
                    "registrations",
                    "registrations/" + reg.registration_id,
                    "permits",
                    "permit-moves",
                    "passes",
                    "violations",
                    "audit",
                    f"violations/{v.violation_id}/payment",
                )
            ],
        ),
        (
            ("S100",),
            [f"/driver/permit/{permit.credential_id}", "/driver/violations/S100"],
        ),
        (("A1", "S100"), ["/evidence/" + reg.registration_id]),
    ]
    for allowed, paths in groups:
        for path in paths:
            result = c.get(path)
            assert result.status_code == (200 if uid in allowed else 403), (path, uid)
            result.close()
    for allowed, paths in [
        (
            ("A1",),
            [
                "/admin/accounts/deactivate",
                "/admin/permits",
                "/admin/registrations",
                "/admin/violations",
                f"/admin/violations/{v.violation_id}/payment",
                "/admin/passes",
                "/admin/setup",
                "/admin/accounts",
                "/admin/permit-moves",
            ],
        ),
        (("S100", "E200"), ["/driver/permit/move", "/driver/registrations/new"]),
        (
            ("O1",),
            [
                "/api/spaces/update",
                "/officer/crossings/new",
                "/officer/violations/new",
                "/officer/spaces",
            ],
        ),
        (("E200",), ["/host/passes/new"]),
        (("A1", "O1"), ["/gate-simulator"]),
    ]:
        if uid not in allowed:
            for path in paths:
                assert post(c, path).status_code == 403, path
    if uid == "S100":
        assert c.get("/driver/violations/E200").status_code == 403
    if uid == "E200":
        other = s.passes.review("A1", guest(s, "G", host="E201").request_id, True)
        assert (
            c.get(f"/host/passes/{other.credential_id}/violations").status_code == 403
        )


def test_login_lock_and_change(web: Flask, clock: FixedClock) -> None:
    """FR1. Failed sign-ins persist across requests."""
    c = web.test_client()
    assert b"Invalid university ID or password" in login(c, "X").data
    for i in range(5):
        response = login(c, "S100", "x")
        assert (
            b"locked" if i == 4 else b"Invalid university ID or password"
        ) in response.data
    clock.time = NOW.replace(minute=10)
    assert b"locked" in login(c, "S100").data
    clock.time = NOW.replace(minute=16)
    assert b"Overview" in login(c, "S100").data
    assert b"New password" in login(c, "S102").data
    assert c.get("/spaces").location == "/change-password"
    assert post(c, "/change-password", password="bad").status_code == 400
    assert c.get("/").location == "/change-password"
    assert post(c, "/change-password", password="Strong990").location == "/"
    assert c.get("/spaces").status_code == 200


def test_csrf_timeout_headers(web: Flask, clock: FixedClock) -> None:
    """FR1. Passive polling must not defeat timeout."""
    c = web.test_client()
    assert c.post("/login").status_code == 400
    result = login(c, "S100")
    assert "default-src 'self'" in result.headers["Content-Security-Policy"]
    assert (
        "HttpOnly" in result.headers["Set-Cookie"]
        and "SameSite=Lax" in result.headers["Set-Cookie"]
    )
    assert c.post("/logout").status_code == 400
    clock.time += timedelta(minutes=14)
    assert c.get("/api/spaces/availability").status_code == 200
    clock.time += timedelta(minutes=1)
    assert c.get("/spaces").location == "/login"
    assert b"Session expired" in c.get("/login").data


def test_gate_http(
    web: Flask, s: Services, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FR10, FR11. Fail closed for bad messages and simulated faults."""
    c = web.test_client()
    p1(s, tmp_path)
    path = "/api/gate/check"
    headers = {"X-Gate-Key": web.config["GATE_API_KEY"]}
    data = {
        "plate": "A",
        "credential_id": "P1",
        "time": NOW.isoformat(),
        "gate_id": "G1",
    }
    for target in (path, "/api/gate/crossing"):
        for h in ({}, {"X-Gate-Key": "wrong"}):
            assert c.post(target, headers=h, json=data).status_code == 401
        assert c.post(target, headers=headers, data="{").status_code == 400
    for bad in ({}, {"time": "bad"}, {"plate": []}, {"time": "2026-10-07"}):
        assert (
            c.post(path, headers=headers, json=(data | bad) if bad else bad).status_code
            == 400
        )
    assert c.post(path, headers=headers, json=data).json["decision"] == "ALLOW"
    msg = {
        "plate": "A",
        "gate_id": "G1",
        "message_id": "Z1",
        "time": NOW.isoformat(),
        "direction": "entry",
    }
    for duplicate in (False, True):
        assert (
            c.post("/api/gate/crossing", headers=headers, json=msg).json["duplicate"]
            == duplicate
        )

    def fail(*args: Any, **kwargs: Any) -> None:
        """Simulate an internal controller failure."""
        raise RuntimeError("sensitive")

    monkeypatch.setattr(GateService, "check", fail)
    error = c.post(path, headers=headers, json=data)
    assert (
        error.status_code == 500
        and error.json["decision"] == "DENY"
        and b"sensitive" not in error.data
    )


def test_presentation_flow(web: Flask, s: Services) -> None:
    """Exercise the principal S1 through S4 paths as four independent browsers."""
    student, admin, host, officer = [web.test_client() for _ in range(4)]
    for client, user in zip(
        [student, admin, host, officer], ["S100", "A1", "E200", "O1"]
    ):
        assert login(client, user).status_code == 200
    app = {
        "university_id": "S100",
        "name": "Mona",
        "contact": "555",
        "plate": "a-1",
        "make": "Kia",
        "colour": "Blue",
        "evidence": (BytesIO(b"%PDF-1.4"), "../../proof.pdf"),
    }
    assert post(student, "/driver/registrations/new", **app).status_code == 303
    reg = s.r.registration.get()
    assert reg.original_name == "proof.pdf" and reg.evidence != "proof.pdf"
    assert (
        post(
            admin, "/admin/registrations", key=reg.registration_id, decision="approve"
        ).status_code
        == 303
    )
    key = s.permits.active("S100").credential_id
    assert key.encode() in student.get("/driver/permit").data
    assert (
        post(
            host,
            "/host/passes/new",
            guest_name="Guest",
            guest_contact="999",
            plate="V",
            purpose="Seminar",
            start=NOW.isoformat(),
        ).status_code
        == 303
    )
    assert (
        post(
            admin,
            "/admin/passes",
            key=s.r.visitor_pass.get().request_id,
            decision="approve",
        ).status_code
        == 303
    )
    assert b"Copy pass details" in host.get("/host/passes").data
    check = {"gate_id": "G1", "time": NOW.isoformat(), "plate": "A1"}
    assert b"ALLOW" in post(officer, "/gate-simulator", credential_id=key, **check).data
    assert (
        post(
            officer,
            "/officer/crossings/new",
            direction="entry",
            message_id="M1",
            **check,
        ).status_code
        == 303
    )
    assert (
        post(
            officer, "/officer/spaces", space_id="ZA-001", status="occupied"
        ).status_code
        == 303
    )
    assert student.get("/api/spaces/availability").json["zones"][0]["free"] == 99
    assert (
        officer.post(
            "/api/spaces/update",
            json={"space_id": "X", "status": "free"},
            headers={"X-CSRF-Token": token(officer)},
        ).status_code
        == 404
    )
    for _ in range(3):
        result = post(
            officer,
            "/officer/violations/new",
            plate="A1",
            location="ZA",
            incident_time=NOW.isoformat(),
            category=["outside", "blocking"],
        )
        assert result.status_code == 303
    assert b"Seven-day suspension" in officer.get(result.location).data
    assert b"EGP 900" in student.get("/driver/violations").data
    a, b, _ = s.r.violation.all()
    pay = f"/admin/violations/{a.violation_id}/payment"
    fields = {"receipt": "R1", "amount": "300", "payment_date": str(NOW.date())}
    assert b"Confirm" in post(admin, pay, **fields).data
    assert s.r.payment.count() == 0
    assert post(admin, pay, confirmed="yes", **fields).status_code == 303
    assert (
        post(
            admin,
            "/admin/violations",
            key=b.violation_id,
            reason="Duplicate",
            confirmed="yes",
        ).status_code
        == 303
    )
    assert b"EGP 300" in student.get("/driver/violations").data
    assert b"R1" in admin.get(pay).data
    assert b"Duplicate" in admin.get("/admin/audit?entity=violation&actor=A1").data
