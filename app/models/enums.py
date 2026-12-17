"""Persisted values and public decision vocabulary."""

from enum import StrEnum


class Role(StrEnum):
    """Allowed Role values."""

    STUDENT = "student"
    EMPLOYEE = "employee"
    ADMINISTRATOR = "administrator"
    OFFICER = "officer"


class PermitType(StrEnum):
    """Allowed PermitType values."""

    STUDENT = "student"
    EMPLOYEE = "employee"


class RegistrationStatus(StrEnum):
    """Allowed RegistrationStatus values."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RequestStatus(StrEnum):
    """Allowed RequestStatus values."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class PermitStatus(StrEnum):
    """Allowed PermitStatus values."""

    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"


class SpaceStatus(StrEnum):
    """Allowed SpaceStatus values."""

    FREE = "free"
    OCCUPIED = "occupied"
    RESTRICTED = "restricted"
    CLOSED = "closed"


class Direction(StrEnum):
    """Allowed Direction values."""

    ENTRY = "entry"
    EXIT = "exit"


class ViolationStatus(StrEnum):
    """Allowed ViolationStatus values."""

    UNPAID = "unpaid"
    PAID = "paid"
    CANCELLED = "cancelled"


class Category(StrEnum):
    """Allowed Category values."""

    OUTSIDE = "outside"
    INVALID = "invalid"
    BLOCKING = "blocking"


class DenyReason(StrEnum):
    """Allowed DenyReason values."""

    GATE = "unregistered gate ID"
    MATCH = "ID and plate do not match"
    REVOKED = "revoked"
    PENDING = "pending or rejected"
    TIME = "not started or expired"
    SUSPENDED = "suspended"
    FULL = "no free space"
