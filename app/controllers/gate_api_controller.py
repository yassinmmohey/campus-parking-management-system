"""Key-authenticated JSON interface for the external controller."""

from typing import Any

from flask import Blueprint, Response, g, jsonify, request

from app.services.errors import require
from app.utils.timeutil import moment

bp = Blueprint("gate_api", __name__, url_prefix="/api/gate")


def payload(*keys: str) -> dict[str, Any]:
    """Require a flat string-based message with local time."""
    data = request.get_json(silent=True)
    required = {"gate_id", "plate", "time", *keys}
    require(
        isinstance(data, dict)
        and set(data) == required
        and all(isinstance(v, str) and v.strip() for v in data.values()),
        "Expected JSON fields " + ", ".join(sorted(required)) + ".",
    )
    data["time"] = moment(data["time"])
    return data


@bp.post("/check")
def check() -> Response:
    """UC19 and UC20. Make and log one decision."""
    item = g.s.gate.check(**payload("credential_id"))
    return jsonify(
        decision="ALLOW" if item.allowed else "DENY",
        reason=item.reason,
        plate=item.plate,
        time=item.time.isoformat(),
        gate_id=item.gate_id,
    )


@bp.post("/crossing")
def crossing() -> Response:
    """UC21. Replay-safe physical confirmation."""
    item, duplicate = g.s.gate.crossing(**payload("message_id", "direction"))
    return jsonify(
        message_id=item.message_id, duplicate=duplicate, needs_review=item.needs_review
    )
