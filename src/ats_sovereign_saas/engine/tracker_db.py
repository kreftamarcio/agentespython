#!/usr/bin/env python3
"""
⚡ Sovereign Application Tracker & CRM Database Engine
Persistent local SQLite repository with WAL mode for concurrency and zero lock contention.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ats_sovereign_saas.models import (
    ApplicationRecord,
    ApplicationStage,
    JobPosting,
)

DB_PATH = Path(__file__).resolve().parent.parent / "career_sniper_tracker.sqlite3"


class TrackerDatabase:
    def __init__(self, db_path: Path | str | None = None):
        self.db_path = Path(db_path) if db_path else DB_PATH
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        # Enable WAL mode and memory cache for ultra-fast I/O
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                url TEXT NOT NULL,
                salary TEXT DEFAULT '',
                currency TEXT DEFAULT 'USD',
                stage TEXT NOT NULL DEFAULT 'DISCOVERED',
                ats_score REAL DEFAULT 0.0,
                notes TEXT DEFAULT '',
                tailored_pdf_path TEXT DEFAULT '',
                cover_letter_path TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                applied_at TEXT,
                interview_date TEXT
            );

            CREATE TABLE IF NOT EXISTS saved_jobs (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT NOT NULL,
                job_type TEXT DEFAULT '',
                salary TEXT DEFAULT '',
                currency TEXT DEFAULT 'USD',
                url TEXT NOT NULL,
                description TEXT NOT NULL,
                ease_score INTEGER DEFAULT 85,
                ease_reason TEXT DEFAULT '',
                tags_json TEXT DEFAULT '[]',
                badge TEXT DEFAULT 'GLOBAL REMOTE',
                ats_match_score REAL DEFAULT NULL,
                scraped_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_apps_stage ON applications(stage);
            CREATE INDEX IF NOT EXISTS idx_apps_company ON applications(company);
            CREATE INDEX IF NOT EXISTS idx_jobs_source ON saved_jobs(source);
            CREATE INDEX IF NOT EXISTS idx_jobs_score ON saved_jobs(ats_match_score);
            """)

    def save_application(self, record: ApplicationRecord) -> int:
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
            INSERT INTO applications (
                job_id, title, company, url, salary, currency, stage,
                ats_score, notes, tailored_pdf_path, cover_letter_path,
                created_at, applied_at, interview_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.job_id,
                record.title,
                record.company,
                record.url,
                record.salary,
                record.currency,
                record.stage.value if isinstance(record.stage, ApplicationStage) else str(record.stage),
                record.ats_score,
                record.notes,
                record.tailored_pdf_path,
                record.cover_letter_path,
                record.created_at.isoformat(),
                record.applied_at.isoformat() if record.applied_at else None,
                record.interview_date,
            ))
            return cur.lastrowid

    def update_application_stage(
        self, app_id: int, stage: ApplicationStage | str, notes: str | None = None
    ) -> bool:
        stage_str = stage.value if isinstance(stage, ApplicationStage) else str(stage)
        now = datetime.now(UTC).isoformat()
        applied_at = now if stage_str == ApplicationStage.APPLIED.value else None

        with self._get_connection() as conn:
            cur = conn.cursor()
            if applied_at:
                cur.execute("""
                UPDATE applications
                SET stage = ?, applied_at = COALESCE(applied_at, ?),
                    notes = CASE WHEN ? IS NOT NULL THEN ? ELSE notes END
                WHERE id = ?
                """, (stage_str, applied_at, notes, notes, app_id))
            else:
                cur.execute("""
                UPDATE applications
                SET stage = ?,
                    notes = CASE WHEN ? IS NOT NULL THEN ? ELSE notes END
                WHERE id = ?
                """, (stage_str, notes, notes, app_id))
            return cur.rowcount > 0

    def list_applications(self, stage: str | None = None) -> list[dict[str, Any]]:
        with self._get_connection() as conn:
            cur = conn.cursor()
            if stage:
                cur.execute("SELECT * FROM applications WHERE stage = ? ORDER BY id DESC", (stage,))
            else:
                cur.execute("SELECT * FROM applications ORDER BY id DESC")
            rows = cur.fetchall()
            return [dict(r) for r in rows]

    def delete_application(self, app_id: int) -> bool:
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM applications WHERE id = ?", (app_id,))
            return cur.rowcount > 0

    def get_summary(self) -> dict[str, Any]:
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM applications")
            total = cur.fetchone()[0]

            cur.execute("SELECT stage, COUNT(*) FROM applications GROUP BY stage")
            by_stage = {r[0]: r[1] for r in cur.fetchall()}

            cur.execute("SELECT AVG(ats_score) FROM applications WHERE ats_score > 0")
            avg_row = cur.fetchone()[0]
            avg_score = round(avg_row, 1) if avg_row else 0.0

            return {
                "total_applications": total,
                "by_stage": by_stage,
                "avg_ats_score": avg_score,
                "interviews_count": by_stage.get("INTERVIEWING", 0),
                "offers_count": by_stage.get("OFFER", 0),
            }

    def cache_jobs(self, jobs: list[JobPosting]):
        with self._get_connection() as conn:
            cur = conn.cursor()
            for j in jobs:
                cur.execute("""
                INSERT OR REPLACE INTO saved_jobs (
                    id, source, title, company, location, job_type, salary, currency,
                    url, description, ease_score, ease_reason, tags_json, badge,
                    ats_match_score, scraped_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    j.id,
                    j.source,
                    j.title,
                    j.company,
                    j.location,
                    j.job_type,
                    j.salary,
                    j.currency.value if hasattr(j.currency, "value") else str(j.currency),
                    j.url,
                    j.description,
                    j.ease_score,
                    j.ease_reason,
                    json.dumps(j.tags, ensure_ascii=False),
                    j.badge,
                    j.ats_match_score,
                    j.scraped_at.isoformat(),
                ))

    def get_cached_jobs(
        self, query: str = "", currency: str = "", limit: int = 100
    ) -> list[dict[str, Any]]:
        with self._get_connection() as conn:
            cur = conn.cursor()
            sql = "SELECT * FROM saved_jobs WHERE 1=1"
            params: list[Any] = []
            if query:
                sql += " AND (title LIKE ? OR company LIKE ? OR description LIKE ?)"
                q_wild = f"%{query}%"
                params.extend([q_wild, q_wild, q_wild])
            if currency:
                sql += " AND currency = ?"
                params.append(currency)
            sql += " ORDER BY ease_score DESC, ats_match_score DESC, scraped_at DESC LIMIT ?"
            params.append(limit)

            cur.execute(sql, params)
            rows = cur.fetchall()
            results = []
            for r in rows:
                d = dict(r)
                d["tags"] = json.loads(d.get("tags_json") or "[]")
                results.append(d)
            return results
