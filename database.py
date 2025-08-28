# database.py
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("alerts.db")

def _get_conn():
    return sqlite3.connect(DB_PATH)

def init_db():
    with _get_conn() as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            event_type TEXT NOT NULL,           -- e.g., FIRE, SOUND, FALL
            image_path TEXT,                    -- snapshot file name (optional)
            confidence REAL,                    -- 0..1 if available
            source TEXT                         -- e.g., 'vision', 'audio'
        )
        """)
        conn.commit()

def insert_alert(event_type: str, image_path: str | None, confidence: float | None, source: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _get_conn() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO alerts (timestamp, event_type, image_path, confidence, source) VALUES (?, ?, ?, ?, ?)",
            (ts, event_type, image_path, confidence if confidence is not None else None, source)
        )
        conn.commit()

def get_recent_alerts(limit: int = 20):
    with _get_conn() as conn:
        c = conn.cursor()
        c.execute("""
        SELECT timestamp, event_type, image_path, confidence, source
        FROM alerts
        ORDER BY id DESC
        LIMIT ?
        """, (limit,))
        rows = c.fetchall()
    alerts = []
    for r in rows:
        alerts.append({
            "timestamp": r[0],
            "event_type": r[1],
            "image_path": r[2],
            "confidence": r[3],
            "source": r[4],
        })
    return alerts

# initialize on import
init_db()
