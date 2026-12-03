"""Tiny SQLite layer. No ORM, so it is easy to read.

Spotify rule: we only store track URIs and timestamps for the "recently played"
filter. We never store song titles, artists, playlist names or listening history
beyond that.
"""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from .config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS occasions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    icon TEXT NOT NULL DEFAULT 'asterisk',
    favourite_artists TEXT NOT NULL DEFAULT '[]',
    genres TEXT NOT NULL DEFAULT '[]',
    mood TEXT,
    playlist_ids TEXT NOT NULL DEFAULT '[]',
    quick_card_done INTEGER NOT NULL DEFAULT 0,
    position INTEGER NOT NULL DEFAULT 0,
    last_played_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS plays (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    occasion_id INTEGER NOT NULL REFERENCES occasions(id) ON DELETE CASCADE,
    track_uri TEXT NOT NULL,
    played_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_plays_time ON plays(played_at);
CREATE TABLE IF NOT EXISTS ratings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    occasion_id INTEGER NOT NULL REFERENCES occasions(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    rating INTEGER NOT NULL CHECK (rating IN (-1, 1)),
    source TEXT NOT NULL CHECK (source IN ('gemini', 'playlist')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

DEFAULT_OCCASIONS = [
    ("Studying", "book"),
    ("Gym", "dumbbell"),
    ("Cooking", "pot"),
    ("Chores", "bubbles"),
    ("Winding down", "asterisk"),
    ("Reading", "book"),
]

JSON_COLUMNS = ("favourite_artists", "genres", "playlist_ids")


def connect(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or get_settings().db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path: str | None = None) -> None:
    conn = connect(path)
    try:
        conn.executescript(SCHEMA)
        count = conn.execute("SELECT COUNT(*) FROM occasions").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO occasions (name, icon, position) VALUES (?, ?, ?)",
                [(n, i, pos) for pos, (n, i) in enumerate(DEFAULT_OCCASIONS)],
            )
        conn.commit()
    finally:
        conn.close()


def get_conn() -> Iterator[sqlite3.Connection]:
    """FastAPI dependency: one connection per request."""
    conn = connect()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


@contextmanager
def open_conn(path: str | None = None) -> Iterator[sqlite3.Connection]:
    conn = connect(path)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def row_to_occasion(row: sqlite3.Row) -> dict:
    data = dict(row)
    for col in JSON_COLUMNS:
        data[col] = json.loads(data[col] or "[]")
    data["quick_card_done"] = bool(data["quick_card_done"])
    return data
