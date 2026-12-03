"""Shared FastAPI dependencies. Tests override these with fakes."""
from __future__ import annotations

from functools import lru_cache

from spotipy.oauth2 import SpotifyOauthError

from .config import Settings, get_settings
from .errors import NotConfigured
from .services.gemini import GeminiClient, OfflineProvider, PickProvider
from .services.spotify_service import SpotifyService


@lru_cache
def _spotify() -> SpotifyService:
    return SpotifyService()


def get_spotify() -> SpotifyService:
    try:
        return _spotify()
    except SpotifyOauthError as exc:  # missing client id, secret or redirect URI
        raise NotConfigured() from exc


def get_app_settings() -> Settings:
    return get_settings()


def get_provider() -> PickProvider:
    s = get_settings()
    if s.gemini_api_key:
        return GeminiClient(s.gemini_api_key, s.gemini_model)
    return OfflineProvider()
