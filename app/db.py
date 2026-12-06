"""SQLite setup: audit log + alerts (all demo data)."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "aeroassist.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL DEFAULT (datetime('now')),
            actor TEXT,
            action TEXT,
            details TEXT
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL DEFAULT (datetime('now')),
            crew_id TEXT,
            alert_type TEXT,
            status TEXT,
            acknowledged_by TEXT,
            acknowledged_at TEXT
        );
        """
    )
    cols = {r[1] for r in conn.execute("PRAGMA table_info(alerts)")}
    for c in ("flight_name", "flight_id", "details"):
        if c not in cols:
            conn.execute(f"ALTER TABLE alerts ADD COLUMN {c} TEXT")
    conn.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT)")
    conn.commit()
    conn.close()


def audit(actor: str, action: str, details: str = "") -> None:
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (actor, action, details) VALUES (?, ?, ?)",
                 (actor, action, details))
    conn.commit()
    conn.close()
