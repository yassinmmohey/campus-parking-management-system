"""Domain invariants independent of HTTP or storage."""

from datetime import datetime, timedelta

import pytest

from app.models.enums import Category, PermitType
from app.models.permit import Permit
from app.models.visitor_pass import VisitorPass
from app.services.errors import ValidationError
from app.services.fine_rules import FineCalculator
from app.utils.identity import validate_password
from app.utils.plate import normalize


def test_credential_substitution() -> None:
    """Both credentials share the same half-open window."""
    start = datetime(2026, 12, 18, 10)
    end = start + timedelta(hours=8)
    p = Permit("P1", "a", start, end, PermitType.STUDENT, "S100", "R")
    v = VisitorPass(None, "a", start, None, "Guest", "123", "Talk", "E200", "Q")
    assert not v.is_valid_at(start)
    v.approve()
    for credential in (p, v):
        assert credential.is_valid_at(start) and not credential.is_valid_at(end)
    p.revoke("Error")
    with pytest.raises(ValidationError):
        p.revoke("Again")
    with pytest.raises(AttributeError):
        p.plate = "B"


@pytest.mark.parametrize("raw", ["abc-1234", "ABC 1234", "ABC1234"])
def test_plate(raw: str) -> None:
    """Plate separators do not affect uniqueness."""
    assert normalize(raw) == "ABC1234"


@pytest.mark.parametrize("password", ["abcdefgh", "abc123", "12345678"])
def test_password(password: str) -> None:
    """Each part of the password policy is mandatory."""
    with pytest.raises(ValidationError):
        validate_password(password)
    validate_password("abcDE123")


@pytest.mark.parametrize("mask", range(1, 8))
def test_categories(mask: int) -> None:
    """Cover all seven nonempty category selections."""
    selected = tuple(c for i, c in enumerate(Category) if mask & (1 << i))
    assert FineCalculator().calculate(selected) == 100 * mask.bit_length()
