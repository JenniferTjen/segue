"""Build a set for an occasion and start it playing.

Flow (the app does the Spotify work, Gemini only supplies picks):
  1. Ask Gemini for picks, using only allowed data.
  2. Search Spotify for each pick, skipping misses.
  3. Read linked playlists fresh.
  4. Drop songs played recently, mix playlist and Gemini songs, drop duplicates.
  5. Start playback.
"""
from __future__ import annotations

import sqlite3

from ..config import Settings
from ..errors import NotFound, SetBuildFailed
from ..models import Pick, SwitchOut, Track
from .gemini import PickProvider, build_payload
from .mix import mix_tracks
from .recent import drop_recent, record_plays, recent_uris
from ..db import row_to_occasion
from .spotify_service import SpotifyLike


def gemini_ratings(conn: sqlite3.Connection, occasion_id: int) -> list[dict]:
    """Ratings of Gemini's own picks only. Playlist ratings never leave the app."""
    rows = conn.execute(
        "SELECT title, artist, rating FROM ratings WHERE occasion_id = ? AND source = 'gemini' "
        "ORDER BY id DESC LIMIT 40",
        (occasion_id,),
    )
    return [dict(r) for r in rows]


def build_set(conn: sqlite3.Connection, settings: Settings, spotify: SpotifyLike,
              provider: PickProvider, occasion_id: int,
              calendar_events: list[dict] | None = None) -> list[Track]:
    row = conn.execute("SELECT * FROM occasions WHERE id = ?", (occasion_id,)).fetchone()
    if not row:
        raise NotFound("That occasion does not exist.")
    occ = row_to_occasion(row)

    recent = recent_uris(conn, settings.recent_days)

    # Gemini picks (allowed data only)
    gemini_tracks: list[Track] = []
    picks: list[Pick] = []
    spare: list[Pick] = []
    try:
        payload = build_payload(occ["name"], occ["favourite_artists"], occ["genres"], occ["mood"],
                                calendar_events, gemini_ratings(conn, occasion_id))
        picks, spare = provider.get_picks(payload)
    except SetBuildFailed:
        if not occ["playlist_ids"]:
            raise  # nothing else to play from

    for pick in picks + spare:
        track = spotify.search_track(pick.title, pick.artist)
        if track is None:
            continue  # skip misses
        track.reason = pick.reason or None
        gemini_tracks.append(track)

    # Linked playlists, read fresh
    playlist_tracks: list[Track] = []
    for pid in occ["playlist_ids"]:
        playlist_tracks.extend(spotify.playlist_tracks(pid))

    allowed = set(drop_recent([t.uri for t in gemini_tracks + playlist_tracks], recent))
    gemini_tracks = [t for t in gemini_tracks if t.uri in allowed]
    playlist_tracks = [t for t in playlist_tracks if t.uri in allowed]

    queue = mix_tracks(playlist_tracks, gemini_tracks)
    if not queue:
        raise SetBuildFailed("Could not find songs you have not heard lately.")
    return queue


def switch_to(conn: sqlite3.Connection, settings: Settings, spotify: SpotifyLike,
              provider: PickProvider, occasion_id: int,
              calendar_events: list[dict] | None = None) -> SwitchOut:
    previous = conn.execute(
        "SELECT occasion_id FROM plays ORDER BY id DESC LIMIT 1"
    ).fetchone()
    queue = build_set(conn, settings, spotify, provider, occasion_id, calendar_events)
    device_name = spotify.play([t.uri for t in queue])  # current music keeps playing until here
    record_plays(conn, occasion_id, [t.uri for t in queue])
    return SwitchOut(
        occasion_id=occasion_id,
        started=True,
        playing_on=device_name,
        queue=queue,
        undo_seconds=settings.undo_seconds,
        previous_occasion_id=previous["occasion_id"] if previous else None,
    )
