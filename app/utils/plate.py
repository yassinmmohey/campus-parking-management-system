"""One canonical representation across all modules."""

import re

from app.services.errors import field, require


def normalize(plate: str) -> str:
    """Remove separators and require an ASCII alphanumeric plate."""
    value = re.sub(r"[\s-]", "", field(plate, "Plate")).upper()
    require(re.fullmatch("[A-Z0-9]+", value), "Use letters and digits in the plate.")
    return value
