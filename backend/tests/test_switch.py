from app import db
from app.errors import NoDevice


def test_switch_builds_mixes_and_plays(client, fake_spotify, fake_provider):
    gym = next(o for o in client.get("/occasions").json() if o["name"] == "Gym")
    client.patch(f"/occasions/{gym['id']}", json={"playlist_ids": ["pl1"], "genres": ["hip hop"]})

    res = client.post("/switch", json={"occasion_id": gym["id"]})
    assert res.status_code == 200
    body = res.json()

    uris = [t["uri"] for t in body["queue"]]
    # Gemini pick, playlist song, Gemini pick, playlist song, spare. Miss is skipped.
    assert uris == ["spotify:track:a", "spotify:track:p1", "spotify:track:b",
                    "spotify:track:p2", "spotify:track:c"]
    assert body["playing_on"] == "Test Speaker"
    assert fake_spotify.played == [uris]
    assert body["queue"][0]["reason"] == "a"

    # Gemini received preferences only, no Spotify data
    assert fake_provider.payloads[0]["occasion"] == "Gym"
    assert "spotify" not in str(fake_provider.payloads[0]).lower()


def test_second_switch_skips_recent_and_reports_previous(client, fake_spotify):
    occs = client.get("/occasions").json()
    first, second = occs[0]["id"], occs[1]["id"]
    client.post("/switch", json={"occasion_id": first})
    res = client.post("/switch", json={"occasion_id": second})
    # Everything from the first set was just played, so nothing new is left.
    assert res.status_code == 502 and res.json()["code"] == "set_build_failed"


def test_switch_unknown_occasion(client):
    res = client.post("/switch", json={"occasion_id": 9999})
    assert res.status_code == 404


def test_no_device_message(client, fake_spotify):
    def boom(uris):
        raise NoDevice()
    fake_spotify.play = boom
    first = client.get("/occasions").json()[0]["id"]
    res = client.post("/switch", json={"occasion_id": first})
    assert res.status_code == 409 and res.json()["code"] == "no_device"
    with db.open_conn() as conn:  # a failed play must not be recorded as played
        assert conn.execute("SELECT COUNT(*) FROM plays").fetchone()[0] == 0


def test_ratings_only_gemini_reach_next_payload(client, fake_provider):
    occ = client.get("/occasions").json()[0]["id"]
    client.post("/ratings", json={"occasion_id": occ, "title": "Mine", "artist": "Me",
                                  "rating": 1, "source": "playlist"})
    client.post("/ratings", json={"occasion_id": occ, "title": "Pick", "artist": "G",
                                  "rating": -1, "source": "gemini"})
    client.post("/switch", json={"occasion_id": occ})
    payload = fake_provider.payloads[-1]
    assert payload["avoid"] == ["Pick - G"]
    assert payload["liked_picks"] == []
