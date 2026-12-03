from app.config import get_settings
from app.routers.spotify import premium_from


def test_premium_unknown_when_plan_missing():
    assert premium_from(None) is None
    assert premium_from("premium") is True
    assert premium_from("free") is False


def test_scopes_include_user_read_private():
    assert "user-read-private" in get_settings().spotify_scopes.split()
