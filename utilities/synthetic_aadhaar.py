"""Allocate synthetic test identifiers without changing the JSON template."""
import sqlite3
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from secrets import randbelow


# Verhoeff multiplication and permutation tables.
_D = ("0123456789", "1234067895", "2340178956", "3401289567", "4012395678",
      "5987604321", "6598710432", "7659821043", "8765932104", "9876543210")
_P = ("0123456789", "1576283094", "5803796142", "8916043527",
      "9453126870", "4286573901", "2793806415", "7046913258")


def _check_digit(body):
    state = 0
    for index, digit in enumerate(reversed(body), 1):
        state = int(_D[state][int(_P[index % 8][int(digit)])])
    return "0432156789"[state]


def fresh_aadhaar():
    """Reserve each candidate once per workspace, including concurrent workers."""
    path = Path(__file__).resolve().parents[1] / "logs" / "synthetic_ids.sqlite3"
    path.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS reserved (digest TEXT PRIMARY KEY)")
        for _ in range(100):
            # Keep the synthetic prefix and exclude the original JSON examples.
            body = f"999999{10000 + randbelow(90000)}"
            candidate = body + _check_digit(body)
            digest = sha256(candidate.encode()).hexdigest()
            if db.execute("INSERT OR IGNORE INTO reserved VALUES (?)", (digest,)).rowcount:
                return candidate
    raise RuntimeError("Unable to reserve a fresh synthetic identifier")

