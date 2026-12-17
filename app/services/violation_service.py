"""UC22, UC24 and UC25 enforcement."""

from datetime import datetime

from app.config import SUSPEND_AT, SUSPEND_FOR
from app.models.enums import Category
from app.models.suspension import Suspension
from app.models.violation import Violation
from app.services.audit_service import Service
from app.services.errors import ValidationError, field, require
from app.utils.identity import identifier
from app.utils.plate import normalize

from .fine_rules import FineCalculator


class SuspensionPolicy(Service):
    """Count active violations by semester and stable subject."""

    def recount(self, actor: str, item: Violation) -> Suspension | None:
        """An early-ended suspension still occupies its unique semester slot."""
        scope = {"subject_key": item.subject_key, "semester": item.semester}
        count = self.r.violation.count(**scope, status__ne="cancelled")
        current = self.r.suspension.find(**scope)
        now = self.clock.now()
        if count >= SUSPEND_AT and not current:
            result = Suspension(item.subject_key, now, now + SUSPEND_FOR, item.semester)
            self.r.suspension.add(result)
            self.audit(
                actor, "suspension", item.subject_key, "started", item.violation_id
            )
            return result
        if count < SUSPEND_AT and current and current.is_active_at(now):
            current.end_now(now)
            self.r.suspension.save(current)
            self.audit(
                actor, "suspension", item.subject_key, "ended early", item.violation_id
            )
        return None


class ViolationService(SuspensionPolicy):
    """Apply the highest single fine and re-evaluate suspension eligibility."""

    def record(
        self,
        actor: str,
        plate: str,
        incident: datetime,
        location: str,
        categories: list[str],
    ) -> tuple[Violation, Suspension | None]:
        """Attribute at record time and group by incident semester."""
        plate = normalize(plate)
        location = field(location, "Location")
        require(incident <= self.clock.now(), "Incident time cannot be in the future.")
        term = self.semester(incident.date())
        try:
            choices = tuple(dict.fromkeys(Category(c) for c in categories))
        except ValueError:
            raise ValidationError("Choose a listed category.") from None
        amount = FineCalculator().calculate(choices)
        item = Violation(
            identifier("F"),
            plate,
            incident,
            location,
            choices,
            amount,
            self.subjects(plate)[-1],
            term.start,
        )
        self.r.violation.add(item)
        self.audit(
            actor, "violation", item.violation_id, "recorded", f"{plate} · EGP {amount}"
        )
        return item, self.recount(actor, item)

    def cancel(self, actor: str, key: str, reason: str) -> None:
        """Remove a mistaken unpaid incident from the active count."""
        item = self.r.violation.get(violation_id=key)
        item.cancel(reason)
        self.r.violation.save(item)
        self.audit(actor, "violation", key, "cancelled", reason)
        self.recount(actor, item)

    def report(self, *, owner: str | None = None, plate: str | None = None) -> dict:
        """Separate driver totals from plate-specific visitor reports."""
        if plate is not None:
            plate = normalize(plate)
            rows = self.r.violation.all(plate=plate)
            subjects = self.subjects(plate)
        else:
            subjects = ["owner:" + field(owner, "Owner")]
            rows = self.r.violation.all(subject_key=subjects[0])
        suspensions = [
            s for k in subjects for s in self.r.suspension.all(subject_key=k)
        ]
        total = sum(v.amount for v in rows if v.status == "unpaid")
        return {
            "rows": rows,
            "total": total,
            "suspensions": suspensions,
            "plate": plate,
        }
