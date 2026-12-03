"""Spotify login, status, devices and playlists the user can link."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse

from ..config import get_settings
from ..deps import get_spotify
from ..errors import AppError
from ..services.spotify_service import SpotifyService

router = APIRouter(prefix="/spotify", tags=["spotify"])


@router.get("/login")
def login(spotify: SpotifyService = Depends(get_spotify)):
    return {"url": spotify.auth_url()}


@router.get("/callback")
def callback(code: str = Query(...), spotify: SpotifyService = Depends(get_spotify)):
    """Spotify sends the browser here. The redirect URI must use http://127.0.0.1."""
    try:
        spotify.handle_callback(code)
    except Exception as exc:  # E4. Spotify sign in failed
        raise AppError("Spotify sign in did not work. Try again.") from exc
    return RedirectResponse(get_settings().frontend_origin)


def premium_from(product: str | None) -> bool | None:
    """True or False when Spotify tells us the plan, None when it did not (missing scope)."""
    if product is None:
        return None
    return product == "premium"


@router.get("/status")
def status(spotify: SpotifyService = Depends(get_spotify)):
    if not spotify.is_connected():
        return {"connected": False}
    me = spotify.me()
    return {"connected": True, **me, "premium": premium_from(me.get("product"))}


@router.get("/devices")
def devices(spotify: SpotifyService = Depends(get_spotify)):
    return [{"id": d["id"], "name": d["name"], "active": d.get("is_active", False)}
            for d in spotify.devices()]


@router.get("/playlists")
def playlists(spotify: SpotifyService = Depends(get_spotify)):
    """Only playlists the user owns or collaborates on can be read."""
    return spotify.my_playlists()
