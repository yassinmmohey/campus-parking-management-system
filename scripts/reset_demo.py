"""Replace a marked demo installation after explicit confirmation."""

import shutil
from pathlib import Path

from seed_demo import seed

from app.config import Config


def reset() -> None:
    """Keep a backup outside the active data folder."""
    root = Path(Config.DATA)
    if not (root / ".demo").exists():
        raise SystemExit("Only a marked demo can be reset.")
    if input("Stop the server first. Type RESET to replace demo data: ") != "RESET":
        return
    backup = shutil.make_archive(str(root.parent / "demo-backup"), "zip", root)
    for name in ("parking.db", "parking.db-shm", "parking.db-wal", ".secret", ".demo"):
        (root / name).unlink(missing_ok=True)
    if (root / "uploads").exists():
        shutil.rmtree(root / "uploads")
    seed()
    print("Previous demo saved locally at", backup)


if __name__ == "__main__":
    reset()
