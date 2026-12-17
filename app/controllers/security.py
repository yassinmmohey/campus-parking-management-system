"""Browser and gate trust boundaries."""

from collections.abc import Callable
from functools import wraps
from secrets import compare_digest, token_urlsafe
from typing import Any

from flask import (
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
)

from app.config import PAGE_SIZE
from app.services.errors import PermissionDenied, ValidationError


def csrf() -> str:
    """Issue a per-session token."""
    return session.setdefault("csrf", token_urlsafe(32))


def guard() -> Any:
    """Require server sessions everywhere except sign-in, health, assets and keyed gate endpoints."""
    g.user = None
    if request.blueprint == "gate_api":
        key = request.headers.get("X-Gate-Key", "")
        if not compare_digest(
            key.encode(), current_app.config["GATE_API_KEY"].encode()
        ):
            abort(401)
        return
    if request.method == "POST":
        token = request.headers.get("X-CSRF-Token") or request.form.get("csrf", "")
        if not token or not compare_digest(
            token.encode(), session.get("csrf", "").encode()
        ):
            raise ValidationError(
                "This form has expired. Reload the page and try again."
            )
    if request.endpoint in ("auth.login", "health", None):
        return
    token = session.get("ticket", "")
    g.user = (
        g.s.auth.resolve(token, request.endpoint != "spaces.availability")
        if token
        else None
    )
    if not g.user:
        session.clear()
        if token:
            flash("Session expired. Please sign in again.", "error")
        if request.path.startswith("/api/"):
            abort(401)
        return redirect("/login")
    if g.user.temporary_password and request.endpoint not in (
        "auth.password",
        "auth.logout",
    ):
        return redirect("/change-password")


def role_required(*roles: str) -> Callable:
    """Enforce the same restrictions for POST and GET."""

    def decorate(fn: Callable) -> Callable:
        """Bind the required roles to one handler."""

        @wraps(fn)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            """Reject missing or unauthorized identities."""
            if not g.user or (roles and g.user.role not in roles):
                raise PermissionDenied("Your role cannot open this page.")
            return fn(*args, **kwargs)

        return wrapped

    return decorate


login_required = role_required()
admin = role_required("administrator")
driver = role_required("employee", "student")
officer = role_required("officer")
host = role_required("employee")


def page(template: str, title: str, help_text: str, uc: str = "", **data: Any) -> str:
    """Render one accessible page header."""
    # Personal reports need full totals, independent of which page is displayed.
    if template in ("report", "driver/permit"):
        for key in ("rows", "vehicle_rows", "history"):
            if key in data:
                items = data[key]
                param = key + "_page"
                number = max(1, request.args.get(param, 1, type=int))
                data[key] = items[(number - 1) * PAGE_SIZE : number * PAGE_SIZE]
                data[param] = (number, (len(items) + PAGE_SIZE - 1) // PAGE_SIZE)
    return render_template(
        template + ".html", title=title, help_text=help_text, uc=uc, **data
    )


def listing(repo: Any, **filters: Any) -> dict:
    """Keep lists bounded to one page."""
    number = max(1, min(1000000, request.args.get("page", 1, type=int)))
    return {
        "rows": repo.all(limit=PAGE_SIZE, offset=(number - 1) * PAGE_SIZE, **filters),
        "number": number,
        "pages": (repo.count(**filters) + PAGE_SIZE - 1) // PAGE_SIZE,
    }


def done(message: str, path: str) -> Any:
    """Post, redirect, get."""
    flash(message, "success")
    return redirect(path, 303)


def confirm(title: str) -> str | None:
    """Provide a working review step when scripts are disabled."""
    if request.form.get("confirmed") != "yes":
        return page(
            "confirm",
            title,
            "Review the details before continuing.",
            fields=request.form,
        )
    return None
