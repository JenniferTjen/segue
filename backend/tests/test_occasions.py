def test_seeded_defaults(client):
    names = [o["name"] for o in client.get("/occasions").json()]
    assert names[:4] == ["Studying", "Gym", "Cooking", "Chores"]


def test_create_update_delete(client):
    res = client.post("/occasions", json={"name": "  Commute ", "genres": ["jazz"], "mood": "Mellow"})
    assert res.status_code == 201
    occ = res.json()
    assert occ["name"] == "Commute" and occ["genres"] == ["jazz"]

    patched = client.patch(f"/occasions/{occ['id']}",
                           json={"favourite_artists": ["Nina Simone"], "quick_card_done": True}).json()
    assert patched["favourite_artists"] == ["Nina Simone"] and patched["quick_card_done"] is True
    assert patched["genres"] == ["jazz"]  # untouched fields stay

    assert client.delete(f"/occasions/{occ['id']}").status_code == 204
    assert client.get(f"/occasions/{occ['id']}").status_code == 404


def test_reorder(client):
    ids = [o["id"] for o in client.get("/occasions").json()]
    flipped = list(reversed(ids))
    res = client.put("/occasions/order", json={"ids": flipped}).json()
    assert [o["id"] for o in res] == flipped


def test_empty_name_rejected(client):
    assert client.post("/occasions", json={"name": ""}).status_code == 422
