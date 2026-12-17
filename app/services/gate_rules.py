"""UC19 first-failure policy."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from app.models.access_credential import AccessCredential
from app.models.enums import DenyReason


@dataclass(frozen=True)
class Check:
    """Read-only facts evaluated in contract order."""

    registered: bool
    plate: str
    credential: AccessCredential | None
    time: datetime
    suspended: bool
    free: bool


class GateRule(ABC):
    """One independent entry condition."""

    @abstractmethod
    def evaluate(self, ctx: Check) -> str:
        """Return a refusal or an empty string to continue."""


class RegisteredGate(GateRule):
    """Apply the gate condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return DenyReason.GATE if not ctx.registered else ""


class PlateMatch(GateRule):
    """Apply the match condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return (
            DenyReason.MATCH
            if not ctx.credential or ctx.credential.plate != ctx.plate
            else ""
        )


class NotRevoked(GateRule):
    """Apply the revoked condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return DenyReason.REVOKED if ctx.credential.status == "revoked" else ""


class Approved(GateRule):
    """Apply the pending condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return (
            DenyReason.PENDING
            if ctx.credential.status in ("pending", "rejected")
            else ""
        )


class ValidWindow(GateRule):
    """Apply the time condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return DenyReason.TIME if not ctx.credential.is_valid_at(ctx.time) else ""


class NotSuspended(GateRule):
    """Apply the suspended condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return DenyReason.SUSPENDED if ctx.suspended else ""


class Capacity(GateRule):
    """Apply the full condition."""

    def evaluate(self, ctx: Check) -> str:
        """Return this condition's refusal on failure."""
        return DenyReason.FULL if not ctx.free else ""


class GateRuleChain:
    """Return exactly the first failed check."""

    def __init__(self, rules: tuple[GateRule, ...] | None = None) -> None:
        """Inject alternative policies without modifying the rules."""
        self.rules = rules or (
            RegisteredGate(),
            PlateMatch(),
            NotRevoked(),
            Approved(),
            ValidWindow(),
            NotSuspended(),
            Capacity(),
        )

    def evaluate(self, ctx: Check) -> str:
        """Short-circuit in FR10 priority order."""
        for rule in self.rules:
            if reason := rule.evaluate(ctx):
                return reason
        return ""
