"""Gemini picks.

HARD DATA RULE (see CLAUDE.md): nothing returned by Spotify may go to Gemini.
Gemini may receive only:
  - the occasion name
  - preferences typed into Segue (artists, genres, mood)
  - calendar event titles and times
  - ratings of Gemini's own picks (source == "gemini")

`build_payload` is the single place that assembles what Gemini sees, and it takes
plain values, so no Spotify object can slip in by accident.
"""
from __future__ import annotations

import json
import re
from typing import Protocol

import httpx

from ..errors import SetBuildFailed
from ..models import Pick

SYSTEM_PROMPT = (
    "You pick songs for what someone is doing. Reply with JSON only: "
    '{"picks":[{"title":"...","artist":"...","reason":"one short sentence"}],'
    '"spare":[{"title":"...","artist":"...","reason":"..."}]}. '
    "Give 12 picks and 6 spare songs. Vary artists. Avoid songs listed under avoid. "
    "You have no access to the person's Spotify data."
)


def build_payload(
    occasion_name: str,
    favourite_artists: list[str],
    genres: list[str],
    mood: str | None,
    calendar_events: list[dict] | None = None,
    gemini_ratings: list[dict] | None = None,
) -> dict:
    """Assemble the Gemini request body (as plain data).

    `gemini_ratings` must already be limited to Gemini's own picks. Each item needs
    title, artist, rating. Anything else is dropped here.
    """
    liked = [f"{r['title']} - {r['artist']}" for r in (gemini_ratings or []) if r.get("rating") == 1]
    disliked = [f"{r['title']} - {r['artist']}" for r in (gemini_ratings or []) if r.get("rating") == -1]
    events = [
        {"title": str(e.get("title", ""))[:120], "start": e.get("start"), "end": e.get("end")}
        for e in (calendar_events or [])
    ]
    return {
        "occasion": occasion_name,
        "favourite_artists": favourite_artists,
        "genres": genres,
        "mood": mood,
        "calendar_events": events,
        "liked_picks": liked,
        "avoid": disliked,
    }


def parse_picks(text: str) -> tuple[list[Pick], list[Pick]]:
    """Parse Gemini's reply into (picks, spare). Tolerates ```json fences."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise SetBuildFailed("Gemini sent something Segue could not read.") from exc

    def to_picks(items: object) -> list[Pick]:
        out: list[Pick] = []
        for item in items if isinstance(items, list) else []:
            if isinstance(item, dict) and item.get("title") and item.get("artist"):
                out.append(Pick(title=str(item["title"]), artist=str(item["artist"]),
                                reason=str(item.get("reason", ""))))
        return out

    picks, spare = to_picks(data.get("picks")), to_picks(data.get("spare"))
    if not picks and not spare:
        raise SetBuildFailed("Gemini did not send any songs.")
    return picks, spare


class PickProvider(Protocol):
    def get_picks(self, payload: dict) -> tuple[list[Pick], list[Pick]]: ...


class GeminiClient:
    """Calls the Gemini REST API with httpx."""

    def __init__(self, api_key: str, model: str, timeout: float = 25.0):
        self.api_key, self.model, self.timeout = api_key, model, timeout

    def get_picks(self, payload: dict) -> tuple[list[Pick], list[Pick]]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        body = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": json.dumps(payload)}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0},
        }
        try:
            res = httpx.post(url, json=body, headers={"x-goog-api-key": self.api_key}, timeout=self.timeout)
            res.raise_for_status()
            text = res.json()["candidates"][0]["content"]["parts"][0]["text"]
        except (httpx.HTTPError, KeyError, IndexError) as exc:
            raise SetBuildFailed() from exc
        return parse_picks(text)


class OfflineProvider:
    """Used when no GEMINI_API_KEY is set, so the rest of the app can still be tried."""

    def get_picks(self, payload: dict) -> tuple[list[Pick], list[Pick]]:
        artists = payload.get("favourite_artists") or []
        if not artists:
            raise SetBuildFailed("Add a Gemini API key, or favourite artists, to build a set.")
        picks = [Pick(title=a, artist=a, reason="From your favourite artists.") for a in artists]
        return picks, []
