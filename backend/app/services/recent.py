"""Skip songs Segue played recently. Pure functions, easy to test."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Iterable


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def recent_uris(conn: sqlite3.Connection, days: int, now: datetime | None = None) -> set[str]:
    cutoff = iso((now or utcnow()) - timedelta(days=days))
    rows = conn.execute("SELECT DISTINCT track_uri FROM plays WHERE played_at >= ?", (cutoff,))
    return {r["track_uri"] for r in rows}


def record_plays(conn: sqlite3.Connection, occasion_id: int, uris: Iterable[str],
                 now: datetime | None = None) -> None:
    stamp = iso(now or utcnow())
    conn.executemany(
        "INSERT INTO plays (occasion_id, track_uri, played_at) VALUES (?, ?, ?)",
        [(occasion_id, u, stamp) for u in uris],
    )
    conn.execute("UPDATE occasions SET last_played_at = ? WHERE id = ?", (stamp, occasion_id))


def drop_recent(uris: Iterable[str], recent: set[str]) -> list[str]:
    return [u for u in uris if u not in recent]
