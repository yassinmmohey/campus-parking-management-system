"""Administrator queues and configuration. All writes require the administrator role."""

from typing import Any

from flask import Blueprint, Response, g, request

from app.models.enums import Role
from app.services.errors import require
from app.utils.timeutil import day

from .security import admin, confirm, done, listing, page

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/accounts", methods=["GET", "POST"])
@admin
def accounts() -> Any:
    """UC03. Display a newly generated temporary password once."""
    temp = None
    if request.method == "POST":
        f = request.form
        temp = g.s.accounts.create(
            g.user.university_id,
            f.get("university_id", ""),
            f.get("role", ""),
            f.get("password", ""),
        )
    return page(
        "admin/accounts",
        "Accounts",
        "Create accounts from the current eligibility list.",
        "UC03",
        roles=Role,
        temp=temp,
        **listing(g.s.r.account),
    )


@bp.post("/accounts/deactivate")
@admin
def deactivate() -> Any:
    """UC03. Confirm deactivation."""
    if review := confirm("Deactivate account"):
        return review
    g.s.accounts.deactivate(
        g.user.university_id,
        request.form["university_id"],
        request.form.get("reason", ""),
    )
    return done("Account deactivated.", "/admin/accounts")


@bp.route("/setup", methods=["GET", "POST"])
@admin
def setup() -> Any:
    """UC04. Dispatch one independent configuration operation."""
    s = g.s
    if request.method == "POST":
        f = request.form
        actor = g.user.university_id
        action = f.get("action")
        if action == "semester":
            s.setup.term(actor, day(f["start"]), day(f["end"]))
        elif action == "upload":
            require(request.files.get("csv"), "Select a CSV file.")
            s.setup.upload(actor, day(f["semester"]), request.files["csv"].read())
        elif action == "gate":
            s.setup.gate(actor, f["gate_id"], f["location"])
        elif action == "zone":
            s.setup.zone(actor, f["zone_id"], f["name"], "general" in f)
        else:
            require(action in ("single", "bulk"), "Choose an action.")
            s.setup.spaces(
                actor,
                f["zone_id"],
                f["space_id"],
                f.get("count", 0, type=int) if action == "bulk" else None,
            )
        return done("Campus settings saved.", "/admin/setup")
    today = g.now.date()
    term = s.r.semester.find(start__le=today, end__ge=today)
    return page(
        "admin/setup",
        "Campus setup",
        "Manage semesters, eligibility and parking infrastructure.",
        "UC04",
        terms=s.r.semester.all(),
        term=term,
        size=s.r.semester.size(term.start) if term else 0,
        zones=s.r.zone.all(),
        gates=s.r.gate.all(),
    )


@bp.get("/sample.csv")
@admin
def sample() -> Response:
    """Offer a valid example."""
    return Response(
        "university_id,name,role\nS100,Mona Ali,student\nS101,Ali Said,student\nE200,Omar Hassan,employee\nS103,Hana Adel,student\n",
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=eligibility.csv"},
    )


@bp.route("/registrations", methods=["GET", "POST"])
@admin
def registrations() -> Any:
    """UC08. Review pending applications."""
    if request.method == "POST":
        return done(g.s.registration.review(*review_data()), request.path)
    return queue(
        "registrations",
        "Vehicle registrations",
        "Check the evidence and current eligibility before approval.",
        "UC08",
        g.s.r.registration,
    )


@bp.get("/registrations/<key>")
@admin
def registration(key: str) -> str:
    """UC08. Show proof and submitted owner information."""
    item = g.s.r.registration.get(registration_id=key)
    term = g.s.r.semester.find(start__le=g.now.date(), end__ge=g.now.date())
    return page(
        "admin/detail",
        "Review registration",
        "Compare the submitted details with the evidence.",
        "UC08",
        item=item,
        eligible=term and g.s.r.semester.eligible(term.start, item.owner),
    )


@bp.route("/permits", methods=["GET", "POST"])
@admin
def permits() -> Any:
    """UC11. Revoke an active credential."""
    if request.method == "POST":
        if review := confirm("Revoke permit"):
            return review
        g.s.permits.revoke(
            g.user.university_id,
            request.form["permit_id"],
            request.form.get("reason", ""),
        )
        return done("Permit revoked.", request.path)
    return page(
        "admin/permits",
        "Permits",
        "Inspect digital permits and withdraw access.",
        "UC11",
        **listing(g.s.r.permit),
    )


def review_data() -> tuple[str, str, bool, str]:
    """Extract the shared decision fields."""
    f = request.form
    require(f.get("decision") in ("approve", "reject"), "Choose approve or reject.")
    return (
        g.user.university_id,
        f["key"],
        f["decision"] == "approve",
        f.get("reason", ""),
    )


def queue(kind: str, title: str, help_text: str, uc: str, repo: Any) -> str:
    """Render pending records or decision history."""
    history = request.args.get("view") == "history"
    return page(
        "admin/queue",
        title,
        help_text,
        uc,
        kind=kind,
        history=history,
        **listing(
            repo, **({"status__ne": "pending"} if history else {"status": "pending"})
        ),
    )


@bp.route("/permit-moves", methods=["GET", "POST"])
@admin
def moves() -> Any:
    """UC13. Review a change of plate."""
    if request.method == "POST":
        g.s.permits.review(*review_data()[:3])
        return done("Permit move reviewed.", request.path)
    return queue(
        "moves",
        "Permit moves",
        "Review transfers between a driver's approved vehicles.",
        "UC13",
        g.s.r.permit_move_request,
    )


@bp.route("/passes", methods=["GET", "POST"])
@admin
def passes() -> Any:
    """UC18. Review guest details."""
    if request.method == "POST":
        g.s.passes.review(*review_data())
        return done("Visitor request reviewed.", request.path)
    return queue(
        "passes",
        "Visitor passes",
        "Review guest requests for eight-hour access.",
        "UC18",
        g.s.r.visitor_pass,
    )


@bp.route("/violations", methods=["GET", "POST"])
@admin
def violations() -> Any:
    """UC25. Cancel a mistaken unpaid incident."""
    if request.method == "POST":
        if review := confirm("Cancel violation"):
            return review
        g.s.violations.cancel(
            g.user.university_id, request.form["key"], request.form.get("reason", "")
        )
        return done("Violation cancelled.", request.path)
    return page(
        "admin/violations",
        "Violations",
        "Record external payments or cancel an unpaid fine.",
        "UC25 · UC27",
        **listing(g.s.r.violation),
    )


@bp.route("/violations/<key>/payment", methods=["GET", "POST"])
@admin
def payment(key: str) -> Any:
    """UC27. Confirm a receipt without taking payment."""
    if request.method == "POST":
        if review := confirm("Record payment"):
            return review
        f = request.form
        g.s.payments.record(
            g.user.university_id,
            key,
            f.get("receipt", ""),
            f.get("amount", ""),
            day(f.get("payment_date", "")),
        )
        return done("Payment recorded.", "/admin/violations")
    return page(
        "admin/payment",
        "Record payment",
        "Use the receipt from the external payment office.",
        "UC27",
        item=g.s.r.violation.get(violation_id=key),
        receipt=g.s.r.payment.find(violation_id=key),
    )


@bp.get("/audit")
@admin
def audit() -> str:
    """NFR6. Scope immutable changes by user, entity and inclusive dates."""
    filters = {}
    for key in ("entity", "actor"):
        if request.args.get(key):
            filters[key] = request.args[key]
    for key, op in (("from", "ge"), ("to", "le")):
        if request.args.get(key):
            filters["timestamp__" + op] = day(request.args[key]).isoformat() + (
                "T23:59:59" if key == "to" else ""
            )
    return page(
        "admin/audit",
        "Audit log",
        "Search recorded changes by actor, entity or campus date.",
        **listing(g.s.r.audit_log, **filters),
    )
