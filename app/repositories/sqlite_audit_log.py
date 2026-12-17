"""SQLite storage for Audit entry records."""

from app.models.audit_entry import AuditEntry

from .sqlite_base import SQLiteRepository


class SQLiteAuditEntry(SQLiteRepository[AuditEntry]):
    """Map AuditEntry by its database key."""

    table = "audit_log"
    keys = ("audit_id",)
    model = AuditEntry
