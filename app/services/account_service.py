"""UC03 account administration."""

from secrets import token_urlsafe

from werkzeug.security import generate_password_hash

from app.models.account import Account
from app.models.enums import Role
from app.repositories.base import Stores
from app.services.audit_service import Service
from app.services.clock import Clock
from app.services.errors import field, require
from app.utils.identity import validate_password

from .audit_service import AuditService
from .permit_service import PermitService


class AccountService(Service):
    """Manage eligible users and withdraw deactivated users' permits."""

    def __init__(
        self, stores: Stores, clock: Clock, audit: AuditService, permits: PermitService
    ) -> None:
        """Share permit policy with registration review."""
        super().__init__(stores, clock, audit)
        self.permits = permits

    def create(self, actor: str, uid: str, role: str = "", password: str = "") -> str:
        """Return the temporary password once, without logging it."""
        uid = field(uid, "University ID")
        name, default = self.eligible(uid)
        require(
            not self.r.account.find(university_id=uid),
            "This ID already has an account.",
        )
        role = role or default
        require(role in Role._value2member_map_, "Choose a valid role.")
        password = password or "C7!" + token_urlsafe(10)
        validate_password(password)
        self.r.account.add(
            Account(uid, name, "", Role(role), generate_password_hash(password))
        )
        self.audit(actor, "account", uid, "created", role)
        return password

    def deactivate(self, actor: str, uid: str, reason: str) -> None:
        """Preserve the last administrator and revoke any live permit."""
        user = self.r.account.get(university_id=uid)
        require(
            user.role != "administrator"
            or self.r.account.count(role="administrator", active=True) > 1,
            "Keep at least one active administrator.",
        )
        user.deactivate(reason)
        self.r.account.save(user)
        current = self.permits.active(uid)
        if current:
            self.permits.revoke(actor, current.credential_id, "account deactivated")
        self.audit(actor, "account", uid, "deactivated", reason)
