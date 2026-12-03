"""Thin wrapper around spotipy. All Spotify calls go through here.

Spotify rules we follow in code: playlist songs come from `/playlists/{id}/items`
(spotipy's `playlist_items`), we read them fresh each time and do not cache, and
album art URLs are passed through unaltered.
"""
from __future__ import annotations

import logging
from typing import Optional, Protocol

import spotipy
from spotipy.cache_handler import CacheFileHandler
from spotipy.oauth2 import SpotifyOAuth

from ..config import BACKEND_DIR, get_settings
from ..errors import NoDevice, NotConnected, PlaybackFailed, PremiumNeeded
from ..models import Track


class SpotifyLike(Protocol):
    def is_connected(self) -> bool: ...
    def devices(self) -> list[dict]: ...
    def search_track(self, title: str, artist: str) -> Optional[Track]: ...
    def playlist_tracks(self, playlist_id: str, limit: int = 50) -> list[Track]: ...
    def play(self, uris: list[str]) -> str: ...


def choose_device(devices: list[dict]) -> dict:
    """The active device, otherwise the first one listed."""
    if not devices:
        raise NoDevice()
    return next((d for d in devices if d.get("is_active")), devices[0])


def to_track(item: dict, source: str, reason: str | None = None) -> Optional[Track]:
    """Turn a Spotify track dict into a Track. Returns None for local or missing songs."""
    if not item or not item.get("uri") or item.get("is_local"):
        return None
    images = (item.get("album") or {}).get("images") or []
    return Track(
        uri=item["uri"],
        title=item.get("name", ""),
        artist=", ".join(a["name"] for a in item.get("artists", [])),
        album_art_url=images[0]["url"] if images else None,  # unaltered
        spotify_url=(item.get("external_urls") or {}).get("spotify"),
        source=source,  # type: ignore[arg-type]
        reason=reason,
    )


class SpotifyService:
    def __init__(self) -> None:
        s = get_settings()
        self._oauth = SpotifyOAuth(
            scope=s.spotify_scopes,
            cache_handler=CacheFileHandler(cache_path=str(BACKEND_DIR.parent / ".cache")),
            open_browser=False,
        )
        # Not a secret: lets you compare it with the Redirect URIs in the Spotify dashboard.
        logging.getLogger("uvicorn.error").info("Spotify redirect URI sent by Segue: %s", self._oauth.redirect_uri)

    # ----- auth -----
    def auth_url(self) -> str:
        return self._oauth.get_authorize_url()

    def handle_callback(self, code: str) -> None:
        self._oauth.get_access_token(code, as_dict=False, check_cache=False)

    def _client(self) -> spotipy.Spotify:
        token = self._oauth.validate_token(self._oauth.cache_handler.get_cached_token())
        if not token:
            raise NotConnected()
        return spotipy.Spotify(auth=token["access_token"])

    def is_connected(self) -> bool:
        try:
            self._client()
            return True
        except NotConnected:
            return False

    def me(self) -> dict:
        user = self._client().current_user()
        return {"display_name": user.get("display_name"), "product": user.get("product")}

    # ----- data -----
    def devices(self) -> list[dict]:
        return self._client().devices().get("devices", [])

    def search_track(self, title: str, artist: str) -> Optional[Track]:
        res = self._client().search(q=f"track:{title} artist:{artist}", type="track", limit=1)
        items = res.get("tracks", {}).get("items", [])
        return to_track(items[0], "gemini") if items else None

    def playlist_tracks(self, playlist_id: str, limit: int = 50) -> list[Track]:
        try:
            page = self._client().playlist_items(playlist_id, limit=limit)
        except spotipy.SpotifyException:
            return []  # unreadable playlist: skip it, don't crash
        tracks: list[Track] = []
        for entry in page.get("items", []):
            # The /items endpoint may name the field "item"; older responses used "track".
            t = to_track(entry.get("item") or entry.get("track") or {}, "playlist")
            if t:
                tracks.append(t)
        return tracks

    def my_playlists(self) -> list[dict]:
        """Playlists the user owns or collaborates on (the only ones whose items we can read)."""
        sp = self._client()
        me = sp.current_user()["id"]
        items = sp.current_user_playlists(limit=50).get("items", [])
        return [
            {"id": p["id"], "name": p["name"]}
            for p in items
            if p["owner"]["id"] == me or p.get("collaborative")
        ]

    # ----- playback -----
    def play(self, uris: list[str]) -> str:
        sp = self._client()
        device = choose_device(self.devices())
        try:
            sp.start_playback(device_id=device["id"], uris=uris)
        except spotipy.SpotifyException as exc:
            if exc.http_status == 403 and "premium" in str(exc.msg).lower():
                raise PremiumNeeded() from exc
            if exc.http_status == 404:
                raise NoDevice() from exc
            raise PlaybackFailed() from exc
        return device.get("name", "your device")

    def pause(self) -> None:
        self._client().pause_playback()

    def resume(self) -> None:
        self._client().start_playback()

    def next(self) -> None:
        self._client().next_track()

    def previous(self) -> None:
        self._client().previous_track()
