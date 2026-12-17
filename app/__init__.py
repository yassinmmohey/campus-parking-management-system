"""Flask application factory, request transaction and error boundaries."""

import secrets
import sqlite3
from pathlib import Path
from typing import Any

from flask import Flask, Response, g, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from app.config import FINE_AMOUNTS, Config
from app.controllers import (
    admin_controller,
    auth_controller,
    driver_controller,
    gate_api_controller,
    host_controller,
    officer_controller,
    spaces_controller,
)
from app.controllers.security import csrf, guard
from app.database import connect, initialize
from app.repositories import build_stores
from app.services.clock import Clock, SystemClock
from app.services.container import build_services
from app.services.errors import ParkingError


def create_app(
    config: type = Config, *, data: Path | None = None, clock: Clock | None = None
) -> Flask:
    """Initialize one campus. Tests provide independent storage and time."""
    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="views/static",
        static_url_path="/static",
    )
    app.config.from_object(config)
    root = Path(data or app.config["DATA"])
    root.mkdir(parents=True, exist_ok=True)
    key = root / ".secret"
    if not app.secret_key:
        if not key.exists():
            key.write_text(secrets.token_hex(32))
            key.chmod(0o600)
        app.secret_key = key.read_text().strip()
    path = root / "parking.db"
    initialize(path)
    clock = clock or SystemClock()
    for module in (
        auth_controller,
        admin_controller,
        driver_controller,
        host_controller,
        officer_controller,
        gate_api_controller,
        spaces_controller,
    ):
        app.register_blueprint(module.bp)
    app.jinja_env.globals.update(
        csrf=csrf,
        tariff=FINE_AMOUNTS,
        categories={
            "outside": "Outside a marked space",
            "invalid": "No valid permit or pass",
            "blocking": "Blocking an entrance or emergency route",
        },
    )
    app.jinja_env.filters["stamp"] = lambda x: (
        str(x).replace("T", " ")[:16] if x else "—"
    )

    @app.before_request
    def begin() -> Any:
        """Guard and execute within one serialized use case."""
        if request.endpoint == "static":
            return
        g.db = connect(path)
        g.db.execute("BEGIN IMMEDIATE" if request.endpoint != "health" else "BEGIN")
        g.s = build_services(build_stores(g.db), clock)
        g.now = clock.now()
        g.uploads = root / "uploads"
        result = guard()
        if result is None and request.endpoint not in ("health", "auth.login"):
            g.s.permits.refresh_statuses(g.now)
        return result

    @app.get("/health")
    def health() -> Any:
        """Check that storage is readable."""
        g.db.execute("SELECT count(*) FROM semester").fetchone()
        return jsonify(status="ok")

    @app.after_request
    def finish(response: Response) -> Response:
        """Commit before reporting success and prohibit third-party assets."""
        if "db" in g and g.db.in_transaction:
            if response.status_code >= 400:
                g.db.rollback()
            else:
                try:
                    g.db.commit()
                except sqlite3.Error:
                    g.db.rollback()
                    app.logger.exception("Commit failed")
                    response = app.make_response(
                        error_response(503, "Save failed. Please retry.")
                    )
        response.headers.update(
            {
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Referrer-Policy": "same-origin",
                "Content-Security-Policy": "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
                "Cache-Control": "no-store",
            }
        )
        return response

    @app.teardown_request
    def close(error: BaseException | None) -> None:
        """Discard any unfinished work."""
        if "db" in g:
            g.db.close()

    def error_response(status: int, message: str) -> Any:
        """Fail closed even if a gate decision could not be committed."""
        if request.path.startswith("/api/") or request.path == "/health":
            return jsonify(decision="DENY", reason=message), status
        return render_template(
            "error.html", title=f"Error {status}", status=status, message=message
        ), status

    @app.errorhandler(Exception)
    def handle(error: Exception) -> Any:
        """Hide internal details and expose only known validation messages."""
        if isinstance(error, ParkingError):
            return error_response(error.status, str(error))
        if isinstance(error, HTTPException):
            return error_response(
                error.code,
                "File is too large. Evidence must be 5 MB or smaller."
                if error.code == 413
                else error.description,
            )
        app.logger.exception("Request failed")
        return error_response(
            500, "The service could not complete your request. Please try again."
        )

    return app
