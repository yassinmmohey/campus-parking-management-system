"""Parameterized SQL and typed dataclass mapping."""

import json
from dataclasses import fields
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from sqlite3 import Connection, IntegrityError
from types import UnionType
from typing import Any, ClassVar, Generic, get_args, get_origin, get_type_hints

from app.services.errors import ConflictError, NotFound

from .base import T

OPS = {"eq": "=", "ne": "!=", "ge": ">=", "le": "<=", "gt": ">", "lt": "<"}


def encode(value: Any) -> Any:
    """Preserve ISO date ordering and exact currency."""
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, tuple):
        return json.dumps(value)
    if isinstance(value, Decimal):
        return str(value)
    return value


def decode(kind: Any, value: Any) -> Any:
    """Restore typed values via constructors."""
    if value is None:
        return None
    if get_origin(kind) is UnionType:
        kind = get_args(kind)[0]
    if kind in (date, datetime):
        return kind.fromisoformat(value)
    if get_origin(kind) is tuple:
        return tuple(get_args(kind)[0](v) for v in json.loads(value))
    if kind in (Decimal, bool) or issubclass(kind, Enum):
        return kind(value)
    return value


class SQLiteRepository(Generic[T]):
    """Only mapped column names and fixed operators can enter SQL text."""

    table: str
    model: type
    keys: tuple[str, ...]
    aliases: ClassVar[dict[str, str]] = {}
    omit: tuple[str, ...] = ()

    def __init_subclass__(cls) -> None:
        """Cache mappings per concrete store."""
        hints = get_type_hints(cls.model)
        cls.columns = {
            cls.aliases.get(f.name[1:], f.name[1:]): (f.name[1:], hints[f.name])
            for f in fields(cls.model)
            if f.name[1:] not in cls.omit
        }

    def __init__(self, db: Connection) -> None:
        """Use the current unit of work."""
        self.db = db

    def _query(self, filters: dict) -> tuple[str, list]:
        """Compile a bound predicate over mapped fields only."""
        parts, values = [], []
        for key, value in filters.items():
            name, _, op = key.partition("__")
            if name not in self.columns:
                raise KeyError(name)
            parts.append(f"{name} {OPS[op or 'eq']} ?")
            values.append(encode(value))
        return (" WHERE " + " AND ".join(parts) if parts else ""), values

    def all(self, *, limit: int = -1, offset: int = 0, **filters: Any) -> list[T]:
        """Reconstitute a page or all matching records."""
        where, values = self._query(filters)
        rows = self.db.execute(
            f"SELECT * FROM {self.table}{where} ORDER BY rowid DESC LIMIT ? OFFSET ?",
            [*values, limit, offset],
        )
        return [
            self.model(
                *(decode(kind, row[key]) for key, (_, kind) in self.columns.items())
            )
            for row in rows
        ]

    def get(self, **filters: Any) -> T:
        """Require one existing object."""
        entity = self.find(**filters)
        if entity is None:
            raise NotFound(f"Unknown {self.table.replace('_', ' ')} ID.")
        return entity

    def find(self, **filters: Any) -> T | None:
        """Fetch one row by mapped filters."""
        return next(iter(self.all(limit=1, **filters)), None)

    def count(self, **filters: Any) -> int:
        """Count without loading objects."""
        where, values = self._query(filters)
        return self.db.execute(
            f"SELECT COUNT(*) FROM {self.table}{where}", values
        ).fetchone()[0]

    def _values(self, entity: T) -> dict:
        """Read persisted values via domain getters."""
        return {
            col: encode(getattr(entity, name))
            for col, (name, _) in self.columns.items()
        }

    def add(self, entity: T) -> None:
        """Insert using the declared column mapping."""
        data = self._values(entity)
        placeholders = ",".join("?" for _ in data)
        try:
            self.db.execute(
                f"INSERT INTO {self.table} ({','.join(data)}) VALUES ({placeholders})",
                list(data.values()),
            )
        except IntegrityError as exc:
            raise ConflictError(
                f"Duplicate or invalid {self.table.replace('_', ' ')} record."
            ) from exc

    def save(self, entity: T) -> None:
        """Update by immutable primary key."""
        data = self._values(entity)
        where, params = self._query({k: data.pop(k) for k in self.keys})
        setters = ",".join(f"{k}=?" for k in data)
        self.db.execute(
            f"UPDATE {self.table} SET {setters}{where}", [*data.values(), *params]
        )
