"""Campus wall times are persisted without a UTC offset."""

from datetime import date, datetime

from app.services.errors import ValidationError


def moment(value: str) -> datetime:
    """Parse a local date and time, rejecting dates alone and offsets."""
    try:
        if not isinstance(value, str) or len(value) < 16 or value[10] not in " T":
            raise ValueError
        result = datetime.fromisoformat(value)
        if result.tzinfo:
            raise ValueError
        return result
    except ValueError:
        raise ValidationError(
            "Enter a Cairo date and time (YYYY-MM-DD HH:MM)."
        ) from None


def day(value: str) -> date:
    """Parse a calendar date."""
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        raise ValidationError("Enter a date (YYYY-MM-DD).") from None
