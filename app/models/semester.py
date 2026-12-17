"""Semester domain model."""

from csv import Error, reader
from dataclasses import dataclass
from dataclasses import field as factory
from datetime import date
from typing import TextIO

from app.services.errors import ValidationError, field, require

from .enums import (
    Role,
)


@dataclass(slots=True, repr=False)
class Semester:
    """Semester with read-only public attributes."""

    _start: date
    _end: date
    _eligibility_names: dict[str, str] = factory(default_factory=dict)
    _eligibility_roles: dict[str, Role] = factory(default_factory=dict)

    @property
    def start(self) -> date:
        """Return the start."""
        return self._start

    @property
    def end(self) -> date:
        """Return the end."""
        return self._end

    @property
    def eligibility_names(self) -> dict[str, str]:
        """Return the eligibility names."""
        return self._eligibility_names.copy()

    @property
    def eligibility_roles(self) -> dict[str, Role]:
        """Return the eligibility roles."""
        return self._eligibility_roles.copy()

    def __post_init__(self) -> None:
        """A semester spans at least two calendar dates."""
        require(self.end > self.start, "End date must be after the start date.")

    def contains(self, date: date) -> bool:
        """Include both teaching dates."""
        return self.start <= date <= self.end

    def is_eligible(self, id: str) -> bool:
        """Check the semester roster."""
        return id in self.eligibility_names

    def replace_list(self, csv: TextIO) -> bool:
        """Validate all rows before replacing either map."""
        rows = reader(csv, strict=True)
        try:
            header = [v.strip().lower() for v in next(rows, [])]
            cols = ["university_id", "name", "role"]
            require(
                all(header.count(c) == 1 for c in cols),
                "CSV needs university_id, name and role columns.",
            )
            names, roles = {}, {}
            for n, row in enumerate(rows, 2):
                require(
                    len(row) == len(header), f"Row {n} has a missing or extra value."
                )
                uid, name, role = [
                    field(row[header.index(c)], f"Row {n} {c}") for c in cols
                ]
                require(uid not in names, f"Row {n} has duplicate ID {uid}.")
                require(
                    role.lower() in Role._value2member_map_,
                    f"Row {n} has an invalid role.",
                )
                names[uid] = name
                roles[uid] = Role(role.lower())
            require(names, "The eligibility file contains no entries.")
        except Error:
            raise ValidationError("Malformed CSV file.") from None
        self._eligibility_names = names
        self._eligibility_roles = roles
        return True
