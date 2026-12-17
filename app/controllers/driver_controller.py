"""Driver-only records and authorized evidence downloads."""

from typing import Any

from flask import Blueprint, Response, g, request, send_from_directory

from app.config import MAX_FILE
from app.services.errors import PermissionDenied, ValidationError

from .security import done, driver, page, role_required

bp = Blueprint("driver", __name__)


@bp.route("/driver/registrations/new", methods=["GET", "POST"])
@driver
def register() -> Any:
    """UC06, UC07. Submit only for the signed-in owner."""
    error = ""
    if request.method == "POST":
        f = request.form
        file = request.files.get("evidence")
        try:
            g.s.registration.submit(
                g.user.university_id,
                *[
                    f.get(k, "")
                    for k in (
                        "university_id",
                        "name",
                        "contact",
                        "plate",
                        "make",
                        "colour",
                    )
                ],
                file.filename if file else "",
                file.read(MAX_FILE + 1) if file else b"",
                g.uploads,
            )
            return done("Vehicle submitted for review.", "/driver/permit")
        except ValidationError as exc:
            error = str(exc)
    return page(
        "driver/register",
        "Register vehicle",
        "Submit one vehicle for administrator review.",
        "UC06 · UC07",
        error=error,
    ), 400 if error else 200


@bp.get("/evidence/<key>")
@role_required("administrator", "student", "employee")
def evidence(key: str) -> Response:
    """Download a controlled, non-inline attachment."""
    item = g.s.registration.download(g.user, key)
    return send_from_directory(
        g.uploads,
        item.evidence,
        download_name=item.original_name,
        as_attachment=True,
        mimetype="application/octet-stream",
    )


@bp.get("/driver/permit")
@bp.get("/driver/permit/<key>")
@driver
def permit(key: str | None = None) -> str:
    """UC10. Limit permit selection to the current driver."""
    uid = g.user.university_id
    r = g.s.r
    return page(
        "driver/permit",
        "My vehicles",
        "Track applications, permits and vehicle changes.",
        "UC10 · UC12",
        permit=g.s.permits.own(uid, key) if key else r.permit.find(owner=uid),
        vehicle_rows=r.registration.all(owner=uid),
        history=r.permit.all(owner=uid),
        move=r.permit_move_request.find(owner=uid),
    )


@bp.post("/driver/permit/move")
@driver
def move() -> Any:
    """UC12. Request a move to the other approved vehicle."""
    g.s.permits.move(g.user.university_id)
    return done("Move submitted for review.", "/driver/permit")


@bp.get("/driver/violations")
@bp.get("/driver/violations/<uid>")
@driver
def violations(uid: str | None = None) -> str:
    """UC24. Enforce the owner's record scope."""
    if uid and uid != g.user.university_id:
        raise PermissionDenied("You can only see your own records.")
    return page(
        "report",
        "My fines",
        "Review incidents, payment status and suspension dates.",
        "UC24",
        **g.s.violations.report(owner=g.user.university_id),
    )
