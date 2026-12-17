"""Application configuration and campus policy."""

import os
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPUS = "Africa/Cairo"
SESSION_TIME = timedelta(minutes=15)
LOCK_TIME = timedelta(minutes=15)
FAILURES = 5
MAX_VEHICLES = 2
MAX_OPEN = 3
ADVANCE = timedelta(days=14)
PASS_LENGTH = timedelta(hours=8)
SUSPEND_AT = 3
SUSPEND_FOR = timedelta(days=7)
MAX_FILE = 5 * 1024**2
PAGE_SIZE = 25
FINE_AMOUNTS = {"outside": 100, "invalid": 200, "blocking": 300}


class Config:
    """Override the demo gate key and storage directory for a private installation."""

    DATA = Path(os.getenv("PARKING_DATA", ROOT / "data"))
    GATE_API_KEY = os.getenv("GATE_API_KEY") or "campus-demo-2026"
    MAX_CONTENT_LENGTH = 8 * 1024**2
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = SESSION_TIME
    SECRET_KEY = os.getenv("SECRET_KEY")


class TestConfig(Config):
    """Isolated tests inject a directory and clock."""

    TESTING = True
    SECRET_KEY = "isolated-test-only"
