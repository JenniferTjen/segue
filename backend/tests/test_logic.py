from datetime import timedelta

from app import db
from app.models import Pick, Track
from app.services import gemini, mix, recent


def t(uri, source="gemini"):
    return Track(uri=uri, title=uri, artist="x", source=source)


def test_mix_alternates_and_dedupes():
    out = mix.mix_tracks([t("p1", "playlist"), t("p2", "playlist"), t("dup", "playlist")],
                         [t("g1"), t("dup"), t("g2")])
    assert [x.uri for x in out] == ["g1", "p1", "dup", "p2", "g2"]


def test_mix_one_side_empty():
    out = mix.mix_tracks([], [t("g1"), t("g2")])
    assert [x.uri for x in out] == ["g1", "g2"]


def test_recent_filter_window(client):  # `client` sets up a fresh database
    with db.open_conn() as conn:
        conn.execute("DELETE FROM plays")
        occ = conn.execute("SELECT id FROM occasions LIMIT 1").fetchone()["id"]
        now = recent.utcnow()
        recent.record_plays(conn, occ, ["old"], now=now - timedelta(days=10))
        recent.record_plays(conn, occ, ["fresh"], now=now - timedelta(days=2))
        uris = recent.recent_uris(conn, days=7, now=now)
    assert uris == {"fresh"}
    assert recent.drop_recent(["old", "fresh", "new"], uris) == ["old", "new"]


def test_payload_only_has_allowed_fields():
    payload = gemini.build_payload(
        "Studying", ["Bonobo"], ["lo-fi"], "Focus",
        calendar_events=[{"title": "Exam", "start": "2026-12-09T09:00", "end": "2026-12-09T11:00",
                          "attendees": ["secret@example.com"], "description": "notes"}],
        gemini_ratings=[{"title": "T", "artist": "A", "rating": 1, "source": "playlist", "uri": "spotify:x"}],
    )
    assert set(payload) == {"occasion", "favourite_artists", "genres", "mood",
                            "calendar_events", "liked_picks", "avoid"}
    assert set(payload["calendar_events"][0]) == {"title", "start", "end"}
    assert "spotify" not in str(payload).lower()


def test_parse_picks_handles_fences_and_junk():
    text = '```json\n{"picks":[{"title":"A","artist":"B","reason":"r"},{"title":"x"}],"spare":[]}\n```'
    picks, spare = gemini.parse_picks(text)
    assert picks == [Pick(title="A", artist="B", reason="r")] and spare == []


def test_parse_picks_bad_json():
    import pytest
    from app.errors import SetBuildFailed
    with pytest.raises(SetBuildFailed):
        gemini.parse_picks("not json")
