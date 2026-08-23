"""
db.py — Lightweight SQLite storage so the same job isn't reported twice.
"""
import sqlite3
import hashlib
from pathlib import Path

DB_PATH = Path(__file__).parent / "jobs.db"


def _job_id(job: dict) -> str:
    raw = f"{job.get('source','')}-{job.get('title','')}-{job.get('company','')}-{job.get('url','')}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            location TEXT,
            source TEXT,
            url TEXT,
            fit_score INTEGER,
            blockers TEXT,
            gaps TEXT,
            first_seen TEXT DEFAULT CURRENT_TIMESTAMP,
            notified INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def is_new(job: dict) -> bool:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute("SELECT 1 FROM jobs WHERE id = ?", (_job_id(job),))
    exists = cur.fetchone() is not None
    conn.close()
    return not exists


def save_job(job: dict):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """INSERT OR IGNORE INTO jobs
           (id, title, company, location, source, url, fit_score, blockers, gaps)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            _job_id(job),
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("source", ""),
            job.get("url", ""),
            job.get("fit_score", 0),
            ",".join(job.get("blockers", [])),
            ",".join(job.get("gaps", [])),
        ),
    )
    conn.commit()
    conn.close()
