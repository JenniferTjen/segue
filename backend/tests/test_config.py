from fastapi.testclient import TestClient
from spotipy.oauth2 import SpotifyOauthError

from app import deps
from app.main import app


def test_missing_spotify_keys_gives_a_clear_message(monkeypatch):
    def broken():
        raise SpotifyOauthError("No client id")

    monkeypatch.setattr(deps, "_spotify", broken)
    with TestClient(app) as c:
        for path in ("/spotify/status", "/spotify/login"):
            res = c.get(path)
            assert res.status_code == 503
            assert res.json()["code"] == "spotify_not_configured"
            assert ".env" in res.json()["message"]
