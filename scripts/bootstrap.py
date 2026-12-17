"""Common startup for commands run directly from the scripts folder."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlite3 import Connection

from app.config import Config
from app.database import connect, initialize
from app.repositories import build_stores
from app.services.clock import SystemClock
from app.services.container import Services, build_services


def open_campus() -> tuple[Connection, Services]:
    """Create storage if needed and inject the real clock."""
    path = Config.DATA / "parking.db"
    initialize(path)
    db = connect(path)
    return db, build_services(build_stores(db), SystemClock())
