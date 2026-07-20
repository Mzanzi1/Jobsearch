import sqlite3
from datetime import datetime


class JobDatabase:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init()

    def _init(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS seen_jobs (
                    job_id      TEXT PRIMARY KEY,
                    title       TEXT,
                    company     TEXT,
                    url         TEXT,
                    date_found  TEXT
                )
            """)
            conn.commit()

    def is_duplicate(self, job_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT 1 FROM seen_jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
            return row is not None

    def mark_seen(self, job_id: str, title: str, company: str, url: str):
        with sqlite3.connect(self.db_path) as conn:
            try:
                conn.execute(
                    "INSERT INTO seen_jobs (job_id, title, company, url, date_found) VALUES (?, ?, ?, ?, ?)",
                    (job_id, title, company, url, datetime.now().isoformat()),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                pass  # already recorded

    def count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute("SELECT COUNT(*) FROM seen_jobs").fetchone()[0]
