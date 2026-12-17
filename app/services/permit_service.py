"""UC10 through UC13 permit lifecycle."""

from datetime import datetime

from app.models.enums import PermitType
from app.models.permit import Permit
from app.models.permit_move_request import PermitMoveRequest
from app.models.registration import Registration
from app.services.audit_service import Service
from app.services.errors import PermissionDenied, require
from app.utils.identity import identifier


class PermitService(Service):
    """Issue, expire, revoke and transfer digital permits."""

    def issue(self, reg: Registration, expiry: datetime, actor: str) -> Permit:
        """Create the subtype of permit implied by the driver's role."""
        user = self.r.account.get(university_id=reg.owner)
        require(
            user.active and reg.status == "approved",
            "An active owner and approved registration are required.",
        )
        require(not self.active(reg.owner), "This driver already has an active permit.")
        permit = Permit(
            identifier("P"),
            reg.plate,
            self.clock.now(),
            expiry,
            PermitType(user.role),
            reg.owner,
            reg.registration_id,
        )
        self.r.permit.add(permit)
        self.audit(actor, "permit", permit.credential_id, "issued", reg.plate)
        return permit

    def refresh_statuses(self, now: datetime) -> None:
        """Persist natural expiry once, independently of gate event timestamps."""
        for permit in self.r.permit.all(status="active", expiry__le=now):
            permit.expire(now)
            self.r.permit.save(permit)
            self.audit("system", "permit", permit.credential_id, "expired")

    def active(self, owner: str) -> Permit | None:
        """Return the driver's single live permit."""
        self.refresh_statuses(self.clock.now())
        return self.r.permit.find(owner=owner, status="active")

    def own(self, owner: str, key: str) -> Permit:
        """Reject attempts to read another driver's permit."""
        self.refresh_statuses(self.clock.now())
        item = self.r.permit.get(permit_id=key)
        if item.owner != owner:
            raise PermissionDenied("This permit belongs to another driver.")
        return item

    def revoke(self, actor: str, key: str, reason: str) -> None:
        """Withdraw access immediately."""
        self.refresh_statuses(self.clock.now())
        item = self.r.permit.get(permit_id=key)
        item.revoke(reason)
        self.r.permit.save(item)
        self.audit(actor, "permit", key, "revoked", reason)

    def move(self, owner: str) -> PermitMoveRequest:
        """Select the sole other approved registration server-side."""
        regs = self.r.registration.all(owner=owner, status="approved")
        require(len(regs) == 2, "You need two approved vehicles to move a permit.")
        current = self.active(owner)
        require(current, "An active permit is required.")
        require(
            not self.r.permit_move_request.count(owner=owner, status="pending"),
            "A move is already pending.",
        )
        target = next(r for r in regs if r.plate != current.plate)
        request = PermitMoveRequest(
            identifier("M"),
            target.plate,
            current.credential_id,
            target.registration_id,
            owner,
        )
        self.r.permit_move_request.add(request)
        self.audit(owner, "move", request.request_id, "requested", target.plate)
        return request

    def review(self, actor: str, key: str, approve: bool) -> None:
        """Perform revoke and reissue in the same transaction."""
        move = self.r.permit_move_request.get(request_id=key)
        if approve:
            move.approve()
            source = self.active(move.owner)
            require(
                source and source.credential_id == move.permit_id,
                "Original permit is no longer active. Reject this request.",
            )
            target = self.r.registration.get(
                registration_id=move.registration_id, owner=move.owner
            )
            self.revoke(actor, move.permit_id, "vehicle change")
            self.issue(target, source.expiry, actor)
        else:
            move.reject()
        self.r.permit_move_request.save(move)
        self.audit(actor, "move", key, move.status, move.target_plate)
