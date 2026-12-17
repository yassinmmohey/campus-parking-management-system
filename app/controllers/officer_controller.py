"""Gate demonstration, crossings and enforcement."""

from typing import Any

from flask import Blueprint, g, redirect, request, url_for

from app.utils.plate import normalize
from app.utils.timeutil import moment

from .security import done, listing, officer, page, role_required

bp = Blueprint("officer", __name__)


@bp.route("/gate-simulator", methods=["GET", "POST"])
@role_required("administrator", "officer")
def simulator() -> str:
    """UC19. Run the same service as the gate controller."""
    result = None
    if request.method == "POST":
        f = request.form
        result = g.s.gate.check(
            f.get("gate_id", ""),
            f.get("plate", ""),
            f.get("credential_id", ""),
            moment(f.get("time", "")),
        )
    return page(
        "officer/gate",
        "Gate Controller Simulator",
        "For demonstration only. The real gate controller is external.",
        "UC19 · UC20",
        result=result,
        rows=g.s.r.gate_decision.all(limit=10),
    )


@bp.get("/officer/gate-log")
@officer
def log() -> str:
    """UC20. Inspect all logged decisions."""
    return page(
        "officer/log",
        "Gate log",
        "Entry decisions, including denied checks.",
        "UC20",
        **listing(g.s.r.gate_decision),
    )


@bp.get("/officer/crossings")
@officer
def crossings() -> str:
    """UC21. Optionally restrict the list to anomalies."""
    filters = {"needs_review": True} if request.args.get("review") else {}
    return page(
        "officer/crossings",
        "Crossings",
        "Confirmed vehicle entries and exits.",
        "UC21",
        **listing(g.s.r.crossing, **filters),
    )


@bp.route("/officer/crossings/new", methods=["GET", "POST"])
@officer
def crossing() -> Any:
    """UC21. Record a physical observation."""
    if request.method == "POST":
        f = request.form
        _item, duplicate = g.s.gate.crossing(
            *[f.get(k, "") for k in ("gate_id", "plate", "message_id", "direction")],
            moment(f.get("time", "")),
        )
        return done(
            "Duplicate message. Original crossing retained."
            if duplicate
            else "Crossing recorded.",
            "/officer/crossings",
        )
    return page(
        "officer/crossing",
        "Record crossing",
        "Use a unique message ID for each confirmed entry or exit.",
        "UC21",
    )


@bp.route("/officer/violations/new", methods=["GET", "POST"])
@officer
def record() -> Any:
    """UC22. Redirect to the saved incident to avoid duplicate submissions."""
    if request.method == "POST":
        f = request.form
        item, block = g.s.violations.record(
            g.user.university_id,
            f.get("plate", ""),
            moment(f.get("incident_time", "")),
            f.get("location", ""),
            f.getlist("category"),
        )
        return done(
            "Violation saved." + (" Seven-day suspension started." if block else ""),
            url_for("officer.lookup", plate=item.plate),
        )
    return page(
        "officer/record",
        "Record violation",
        "Select all categories that apply. Only the highest fine is charged.",
        "UC22",
    )


@bp.get("/officer/plates")
@bp.get("/officer/plates/<plate>")
@officer
def lookup(plate: str | None = None) -> Any:
    """UC24. Search by plate, including visitors."""
    if request.args.get("plate"):
        return redirect(
            url_for("officer.lookup", plate=normalize(request.args["plate"]))
        )
    return page(
        "report",
        "Plate lookup",
        "Check violations and suspensions for a vehicle.",
        "UC24",
        **(g.s.violations.report(plate=plate) if plate else {}),
    )
