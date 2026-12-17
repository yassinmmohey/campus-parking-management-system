"""UC01, UC02 and shared role dashboards."""

from typing import Any

from flask import Blueprint, flash, g, redirect, request, session

from .security import done, login_required, page

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login() -> Any:
    """Start a server-side session."""
    if request.method == "POST":
        user, result = g.s.auth.login(
            request.form.get("university_id", ""), request.form.get("password", "")
        )
        if user:
            if session.get("ticket"):
                g.s.r.sessions.close(session["ticket"])
            session.clear()
            session.permanent = True
            session["ticket"] = result
            return redirect("/change-password" if user.temporary_password else "/")
        flash(result, "error")
    return page(
        "auth/login", "Sign in", "Use your Cairo University parking account.", "UC01"
    )


@bp.post("/logout")
@login_required
def logout() -> Any:
    """Revoke the server-side ticket."""
    g.s.r.sessions.close(session["ticket"])
    session.clear()
    return redirect("/login")


@bp.route("/change-password", methods=["GET", "POST"])
@login_required
def password() -> Any:
    """Clear the first-use restriction after validation."""
    if request.method == "POST":
        g.s.auth.change(g.user, request.form.get("password", ""))
        return done("Password changed.", "/")
    return page(
        "auth/password",
        "Change password",
        "Choose a new password to access your account.",
        "UC02",
    )


@bp.get("/")
@login_required
def dashboard() -> str:
    """Select role-specific actions and live metrics."""
    s = g.s
    uid = g.user.university_id
    info = {}
    if g.user.role == "administrator":
        info["counts"] = [
            r.count(status="pending")
            for r in (s.r.registration, s.r.visitor_pass, s.r.permit_move_request)
        ]
    elif g.user.role == "officer":
        info["recent"] = s.r.gate_decision.all(limit=5)
    else:
        info.update(s.violations.report(owner=uid))
        info.update(
            permit=s.r.permit.find(owner=uid),
            vehicle_rows=s.r.registration.all(owner=uid, limit=3),
        )
    return page(
        "dashboard",
        "Overview",
        "Campus parking at a glance.",
        zones=s.spaces.availability(),
        **info,
    )


@bp.get("/about")
@login_required
def about() -> str:
    """Show project credits."""
    return page(
        "about", "About the project", "Software Engineering · Phase 3 · Fall 2026"
    )
