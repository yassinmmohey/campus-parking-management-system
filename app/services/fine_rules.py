"""Fine strategies without database dependencies."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from app.config import FINE_AMOUNTS
from app.models.enums import Category
from app.services.errors import require


class FineRule(ABC):
    """One possible charge."""

    @abstractmethod
    def charge(self, category: Category) -> Decimal:
        """Quote a charge for a category."""


@dataclass(frozen=True)
class FineCategory(FineRule):
    """Fixed tariff."""

    category: Category
    amount: Decimal

    def charge(self, category: Category) -> Decimal:
        """Quote zero for another category."""
        return self.amount if category == self.category else Decimal(0)


class FineCalculator:
    """Select a single highest charge."""

    def __init__(self, rules: tuple[FineRule, ...] = ()) -> None:
        """Use the campus tariff unless overridden."""
        self.rules = rules or tuple(
            FineCategory(Category(k), Decimal(v)) for k, v in FINE_AMOUNTS.items()
        )

    def calculate(self, categories: tuple[Category, ...]) -> Decimal:
        """Do not stack penalties for one incident."""
        require(categories, "Select at least one category.")
        return max(rule.charge(c) for c in categories for rule in self.rules)
