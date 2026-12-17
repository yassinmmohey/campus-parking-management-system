"""Employee visitor management."""

from typing import Any

from flask import Blueprint, g, request

from app.services.errors import ValidationError
from app.utils.timeutil import moment

from .security import done, host, listing, page

bp = Blueprint("host", __name__, url_prefix="/host/passes")


@bp.get("")
@host
def passes() -> str:
    """UC17. Share only the host's own credentials."""
    return page(
        "host/passes",
        "Visitor passes",
        "Share approved pass details directly with your guest.",
        "UC17",
        **listing(g.s.r.visitor_pass, host=g.user.university_id),
    )


@bp.route("/new", methods=["GET", "POST"])
@host
def new() -> Any:
    """UC16. Request a guest visit."""
    error = ""
    if request.method == "POST":
        f = request.form
        try:
            g.s.passes.request(
                g.user.university_id,
                *[
                    f.get(k, "")
                    for k in ("guest_name", "guest_contact", "plate", "purpose")
                ],
                moment(f.get("start", "")),
            )
            return done("Visitor request submitted.", "/host/passes")
        except ValidationError as exc:
            error = str(exc)
    return page(
        "host/new",
        "Request visitor pass",
        "A pass is valid for eight hours from the requested start.",
        "UC16",
        error=error,
    ), 400 if error else 200


@bp.get("/<key>/violations")
@host
def report(key: str) -> str:
    """UC24. Resolve the plate through a host-owned pass."""
    item = g.s.passes.own(g.user.university_id, key)
    return page(
        "report",
        "Visitor fines",
        "Records for this guest plate.",
        "UC24",
        **g.s.violations.report(plate=item.plate),
    )
