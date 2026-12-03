from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class OccasionIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    icon: str = "asterisk"
    favourite_artists: list[str] = Field(default_factory=list)
    genres: list[str] = Field(default_factory=list)
    mood: Optional[str] = None
    playlist_ids: list[str] = Field(default_factory=list)


class OccasionPatch(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=60)
    icon: Optional[str] = None
    favourite_artists: Optional[list[str]] = None
    genres: Optional[list[str]] = None
    mood: Optional[str] = None
    playlist_ids: Optional[list[str]] = None
    quick_card_done: Optional[bool] = None


class Occasion(OccasionIn):
    id: int
    quick_card_done: bool = False
    position: int = 0
    last_played_at: Optional[str] = None


class ReorderIn(BaseModel):
    ids: list[int]


class RatingIn(BaseModel):
    occasion_id: int
    title: str
    artist: str
    rating: Literal[-1, 1]
    # "gemini" ratings may go back to Gemini. "playlist" ratings never leave the app.
    source: Literal["gemini", "playlist"]


class Pick(BaseModel):
    """One suggested song from Gemini (its own title and artist, not Spotify's)."""

    title: str
    artist: str
    reason: str = ""


class Track(BaseModel):
    uri: str
    title: str
    artist: str
    album_art_url: Optional[str] = None
    spotify_url: Optional[str] = None
    source: Literal["gemini", "playlist"]
    reason: Optional[str] = None


class SwitchIn(BaseModel):
    occasion_id: int


class SwitchOut(BaseModel):
    occasion_id: int
    started: bool
    playing_on: Optional[str] = None
    queue: list[Track] = Field(default_factory=list)
    undo_seconds: int
    previous_occasion_id: Optional[int] = None
