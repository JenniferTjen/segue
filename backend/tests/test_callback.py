def test_callback_served_on_both_paths(client):
    # No code given, so both should answer 422 (route exists, parameter missing), not 404.
    assert client.get("/callback").status_code == 422
    assert client.get("/spotify/callback").status_code == 422
