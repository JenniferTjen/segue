"""Switching, playback controls and thumbs."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from ..config import Settings
from ..db import get_conn
from ..deps import get_app_settings, get_provider, get_spotify
from ..errors import NotFound
from ..models import RatingIn, SwitchIn, SwitchOut
from ..services.gemini import PickProvider
from ..services.set_builder import switch_to
from ..services.spotify_service import SpotifyService

router = APIRouter(tags=["play"])


@router.post("/switch", response_model=SwitchOut)
def switch(body: SwitchIn,
           conn: sqlite3.Connection = Depends(get_conn),
           settings: Settings = Depends(get_app_settings),
           spotify: SpotifyService = Depends(get_spotify),
           provider: PickProvider = Depends(get_provider)):
    """Tap an occasion: build its set and start it. Current music keeps playing until the new set is ready.

    Undo = call this again with `previous_occasion_id` from the response.
    """
    return switch_to(conn, settings, spotify, provider, body.occasion_id)


@router.post("/player/pause", status_code=204)
def pause(spotify: SpotifyService = Depends(get_spotify)):
    spotify.pause()


@router.post("/player/resume", status_code=204)
def resume(spotify: SpotifyService = Depends(get_spotify)):
    spotify.resume()


@router.post("/player/next", status_code=204)
def next_track(spotify: SpotifyService = Depends(get_spotify)):
    spotify.next()


@router.post("/player/previous", status_code=204)
def previous(spotify: SpotifyService = Depends(get_spotify)):
    spotify.previous()


@router.post("/ratings", status_code=201)
def rate(body: RatingIn, conn: sqlite3.Connection = Depends(get_conn)):
    """Thumbs up or down. Only `source = gemini` ratings are ever sent back to Gemini."""
    if not conn.execute("SELECT 1 FROM occasions WHERE id = ?", (body.occasion_id,)).fetchone():
        raise NotFound("That occasion does not exist.")
    conn.execute(
        "INSERT INTO ratings (occasion_id, title, artist, rating, source) VALUES (?, ?, ?, ?, ?)",
        (body.occasion_id, body.title, body.artist, body.rating, body.source),
    )
    return {"ok": True}
