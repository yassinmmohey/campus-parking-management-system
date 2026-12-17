"""Composition of use cases over abstract stores."""

from dataclasses import dataclass

from app.repositories.base import Stores

from .account_service import AccountService
from .audit_service import AuditService
from .auth_service import AuthService
from .clock import Clock
from .gate_rules import GateRuleChain
from .gate_service import GateService
from .payment_service import PaymentService
from .permit_service import PermitService
from .registration_service import RegistrationService
from .setup_service import SetupService
from .space_service import SpaceService
from .violation_service import ViolationService
from .visitor_pass_service import VisitorPassService


@dataclass
class Services:
    """Services sharing one transaction and clock."""

    r: Stores
    clock: Clock
    audit: AuditService
    auth: AuthService
    accounts: AccountService
    setup: SetupService
    registration: RegistrationService
    permits: PermitService
    passes: VisitorPassService
    spaces: SpaceService
    gate: GateService
    violations: ViolationService
    payments: PaymentService


def build_services(stores: Stores, clock: Clock) -> Services:
    """Wire dependencies once per use case."""
    audit = AuditService(stores, clock)
    deps = stores, clock, audit
    permits = PermitService(*deps)
    return Services(
        *deps,
        auth=AuthService(*deps),
        accounts=AccountService(*deps, permits),
        setup=SetupService(*deps),
        registration=RegistrationService(*deps, permits),
        permits=permits,
        passes=VisitorPassService(*deps),
        spaces=SpaceService(*deps),
        gate=GateService(*deps, GateRuleChain()),
        violations=ViolationService(*deps),
        payments=PaymentService(*deps),
    )
