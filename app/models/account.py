"""Account domain model."""

from dataclasses import dataclass
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from app.config import FAILURES, LOCK_TIME
from app.services.errors import field, require
from app.utils.identity import validate_password

from .enums import Role


@dataclass(slots=True, repr=False)
class Account:
    """Account with read-only public attributes."""

    _university_id: str
    _name: str
    _contact: str
    _role: Role
    _password_hash: str
    _active: bool = True
    _failed_attempts: int = 0
    _locked_until: datetime | None = None
    _temporary_password: bool = True

    @property
    def university_id(self) -> str:
        """Return the university id."""
        return self._university_id

    @property
    def name(self) -> str:
        """Return the name."""
        return self._name

    @property
    def contact(self) -> str:
        """Return the contact."""
        return self._contact

    @property
    def role(self) -> Role:
        """Return the role."""
        return self._role

    @property
    def password_hash(self) -> str:
        """Return the password hash."""
        return self._password_hash

    @property
    def active(self) -> bool:
        """Return the active."""
        return self._active

    @property
    def failed_attempts(self) -> int:
        """Return the failed attempts."""
        return self._failed_attempts

    @property
    def locked_until(self) -> datetime | None:
        """Return the locked until."""
        return self._locked_until

    @property
    def temporary_password(self) -> bool:
        """Return the temporary password."""
        return self._temporary_password

    def authenticate(self, password: str) -> bool:
        """Compare a candidate with the stored adaptive hash."""
        return self.active and check_password_hash(self.password_hash, password)

    def attempt(self, password: str, time: datetime) -> bool:
        """Count consecutive failures without extending an existing lock."""
        if not self.active or (self.locked_until and time < self.locked_until):
            return False
        if self.locked_until:
            self._failed_attempts = 0
            self._locked_until = None
        if self.authenticate(password):
            self._failed_attempts = 0
            return True
        self._failed_attempts += 1
        if self.failed_attempts >= FAILURES:
            self._locked_until = time + LOCK_TIME
        return False

    def change_password(self, password: str) -> bool:
        """Validate and replace a password, clearing the temporary flag."""
        validate_password(password)
        require(not self.authenticate(password), "Choose a different password.")
        self._password_hash = generate_password_hash(password)
        self._temporary_password = False
        return True

    def deactivate(self, reason: str) -> None:
        """Disable access. The caller audits the supplied reason."""
        require(self.active, "Account is already inactive.")
        field(reason, "Deactivation reason")
        self._active = False
