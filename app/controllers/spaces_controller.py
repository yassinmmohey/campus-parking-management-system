"""UC14, UC15. Live counts and officer grid."""

from typing import Any
from urllib.parse import urlencode

from flask import Blueprint, Response, g, jsonify, request

from app.models.enums import SpaceStatus
from app.services.errors import require

from .security import done, login_required, officer, page

bp = Blueprint("spaces", __name__)


@bp.get("/spaces")
@login_required
def spaces() -> str:
    """List general zones."""
    return page(
        "spaces/availability",
        "Parking availability",
        "Free spaces in general zones. A permit does not reserve a space.",
        "UC14",
        zones=g.s.spaces.availability(),
    )


@bp.get("/api/spaces/availability")
@login_required
def availability() -> Response:
    """Supply a live snapshot without extending the login."""
    return jsonify(zones=g.s.spaces.availability())


@bp.post("/api/spaces/update")
@officer
def update() -> Response:
    """Save one CSRF-protected officer observation."""
    data = request.get_json(silent=True)
    require(
        isinstance(data, dict)
        and all(isinstance(data.get(k), str) for k in ("space_id", "status")),
        "Enter a space ID and status.",
    )
    item = g.s.spaces.update(g.user.university_id, data["space_id"], data["status"])
    return jsonify(space_id=item.space_id, status=item.status)


@bp.route("/officer/spaces", methods=["GET", "POST"])
@officer
def grid() -> Any:
    """Browse one zone and edit a selected space."""
    if request.method == "POST":
        item = g.s.spaces.update(
            g.user.university_id,
            request.form.get("space_id", ""),
            request.form.get("status", ""),
        )
        return done(
            f"{item.space_id} is now {item.status}.",
            "/officer/spaces?" + urlencode(dict(zone=item.zone_id)),
        )
    zones = g.s.r.zone.all()[::-1]
    key = request.args.get("zone", zones[0].zone_id if zones else "")
    return page(
        "spaces/grid",
        "Update spaces",
        "Choose a space to record its current status.",
        "UC15",
        zones=zones,
        key=key,
        items=g.s.r.space.all(zone_id=key)[::-1],
        statuses=SpaceStatus,
    )
