"""Domain and application exceptions."""


class ParkingError(Exception):
    """An expected failure safe to display."""

    status = 400


class ValidationError(ParkingError):
    """Invalid input or state transition."""


class NotFound(ParkingError):
    """Missing record."""

    status = 404


class PermissionDenied(ParkingError):
    """Operation outside the current scope."""

    status = 403


class ConflictError(ParkingError):
    """Conflicting data."""

    status = 409


def require(condition: object, message: str) -> None:
    """Reject unmet preconditions."""
    if not condition:
        raise ValidationError(message)


def field(value: str, label: str) -> str:
    """Return a nonblank, bounded text field."""
    require(isinstance(value, str) and value.strip(), f"{label} is required.")
    require(len(value.strip()) <= 250, f"{label} must be 250 characters or fewer.")
    return value.strip()
