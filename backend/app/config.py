"""App settings, read from environment variables (and a local .env file).

Nothing here prints or logs secrets.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR.parent / ".env")
load_dotenv(BACKEND_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    db_path: str
    frontend_origin: str
    recent_days: int
    undo_seconds: int
    gemini_api_key: str | None
    gemini_model: str
    spotify_scopes: str


def get_settings() -> Settings:
    return Settings(
        db_path=os.getenv("SEGUE_DB", str(BACKEND_DIR / "segue.db")),
        frontend_origin=os.getenv("SEGUE_FRONTEND_ORIGIN", "http://127.0.0.1:5173"),
        # "Recent" window for the skip-recently-played filter. Suggested start: 7 days.
        recent_days=int(os.getenv("SEGUE_RECENT_DAYS", "7")),
        # How long the Undo toast stays up. Still to decide; 8 is a starting point.
        undo_seconds=int(os.getenv("SEGUE_UNDO_SECONDS", "8")),
        gemini_api_key=os.getenv("GEMINI_API_KEY") or None,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        spotify_scopes=(
            "user-read-playback-state user-modify-playback-state "
            "playlist-read-private playlist-read-collaborative "
            "user-read-private"  # needed to see the account plan (premium or free)
        ),
    )
