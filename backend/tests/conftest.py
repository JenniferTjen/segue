import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

_tmp = tempfile.mkdtemp(prefix="segue-test-")
os.environ["SEGUE_DB"] = os.path.join(_tmp, "test.db")

from fastapi.testclient import TestClient  # noqa: E402

from app import db  # noqa: E402
from app.deps import get_provider, get_spotify  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Pick, Track  # noqa: E402


class FakeSpotify:
    def __init__(self):
        self.played: list[list[str]] = []
        self.catalog = {
            ("Song A", "Artist A"): "spotify:track:a",
            ("Song B", "Artist B"): "spotify:track:b",
            ("Song C", "Artist C"): "spotify:track:c",
        }
        self.playlist = [
            Track(uri="spotify:track:p1", title="P1", artist="Playlist Artist", source="playlist"),
            Track(uri="spotify:track:p2", title="P2", artist="Playlist Artist", source="playlist"),
        ]
        self.device = "Test Speaker"

    def is_connected(self): return True
    def devices(self): return [{"id": "d1", "name": self.device, "is_active": True}]

    def search_track(self, title, artist):
        uri = self.catalog.get((title, artist))
        return Track(uri=uri, title=title, artist=artist, source="gemini") if uri else None

    def playlist_tracks(self, playlist_id, limit=50): return list(self.playlist)

    def play(self, uris):
        self.played.append(uris)
        return self.device


class FakeProvider:
    def __init__(self):
        self.payloads: list[dict] = []

    def get_picks(self, payload):
        self.payloads.append(payload)
        picks = [Pick(title="Song A", artist="Artist A", reason="a"),
                 Pick(title="Missing", artist="Nobody", reason="no match"),
                 Pick(title="Song B", artist="Artist B", reason="b")]
        return picks, [Pick(title="Song C", artist="Artist C", reason="c")]


@pytest.fixture()
def fake_spotify():
    return FakeSpotify()


@pytest.fixture()
def fake_provider():
    return FakeProvider()


@pytest.fixture()
def client(fake_spotify, fake_provider):
    path = os.environ["SEGUE_DB"]
    if os.path.exists(path):
        os.remove(path)
    db.init_db()
    app.dependency_overrides[get_spotify] = lambda: fake_spotify
    app.dependency_overrides[get_provider] = lambda: fake_provider
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
