"""IT onboarding for an empty installation without demo data."""

from getpass import getpass

from bootstrap import open_campus
from werkzeug.security import generate_password_hash

from app.database import transaction
from app.models.account import Account
from app.models.enums import Role
from app.services.errors import ParkingError, field
from app.utils.identity import validate_password


def onboard() -> None:
    """Never expose a password in shell history."""
    db, s = open_campus()
    try:
        with transaction(db):
            if s.r.account.count(role="administrator"):
                raise SystemExit("An administrator already exists.")
            uid = field(input("University ID: "), "ID")
            name = field(input("Full name: "), "Name")
            password = getpass("Temporary password: ")
            validate_password(password)
            s.r.account.add(
                Account(
                    uid, name, "", Role.ADMINISTRATOR, generate_password_hash(password)
                )
            )
            s.audit.write("IT", "account", uid, "created", "first administrator")
        print("Administrator created. Change the password at first sign-in.")
    except ParkingError as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        db.close()


if __name__ == "__main__":
    onboard()
