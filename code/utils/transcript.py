from pathlib import Path
from datetime import datetime
import os


_LOG_FILE = Path.home() / "hackerrank_orchestrate" / "log.txt"


def log_turn(role: str, content: str):
    if os.environ.get("TRANSCRIPT_LOGGING", "true").lower() == "false":
        return

    _LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.utcnow().isoformat()

    entry = (
        "=" * 80
        + "\n"
        + f"{timestamp} [{role}]\n"
        + "\n"
        + f"{content}\n"
        + "\n"
        + "=" * 80
        + "\n"
    )

    with open(_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)
