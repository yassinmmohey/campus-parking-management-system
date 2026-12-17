"""Public identifiers and password policy."""

from secrets import token_hex

from app.services.errors import require


def identifier(prefix: str) -> str:
    """Produce a nonsequential public ID."""
    return f"{prefix}-{token_hex(5).upper()}"


def validate_password(password: str) -> None:
    """Enforce A15 before hashing."""
    require(
        len(password) >= 8
        and any(c.isalpha() for c in password)
        and any(c.isdigit() for c in password),
        "Use at least 8 characters with a letter and a digit.",
    )
