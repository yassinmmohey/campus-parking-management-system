"""UC01 and UC02 authentication."""

from secrets import token_urlsafe

from app.models.account import Account
from app.services.audit_service import Service


class AuthService(Service):
    """Credentials, lockouts and server-side tickets."""

    def login(self, uid: str, password: str) -> tuple[Account | None, str]:
        """Return a ticket or a refusal so failed attempts also commit."""
        user = self.r.account.find(university_id=uid.strip())
        now = self.clock.now()
        if user and user.active:
            success = user.attempt(password, now)
            self.r.account.save(user)
            if success:
                token = token_urlsafe(32)
                self.r.sessions.open(token, user.university_id, now)
                return user, token
            if user.locked_until:
                return None, "Account temporarily locked. Try again in 15 minutes."
        return None, "Invalid university ID or password"

    def resolve(self, token: str, refresh: bool) -> Account | None:
        """Reject deactivated identities on every request."""
        uid = self.r.sessions.resolve(token, self.clock.now(), refresh)
        return self.r.account.find(university_id=uid, active=True) if uid else None

    def change(self, user: Account, password: str) -> None:
        """Replace the signed-in user's password."""
        user.change_password(password)
        self.r.account.save(user)
        self.audit(
            user.university_id, "account", user.university_id, "password changed"
        )
