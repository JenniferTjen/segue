"""Mix playlist songs with Gemini picks. All of this happens in app code, never in Gemini."""
from __future__ import annotations

from ..models import Track


def mix_tracks(playlist_tracks: list[Track], gemini_tracks: list[Track],
               playlist_every: int = 1, gemini_every: int = 1, limit: int = 20) -> list[Track]:
    """Alternate playlist songs and Gemini picks (default one and one), drop duplicates.

    If one side runs out, the rest of the other side fills in.
    """
    seen: set[str] = set()
    out: list[Track] = []
    p, g = list(playlist_tracks), list(gemini_tracks)

    def take(src: list[Track], n: int) -> None:
        taken = 0
        while src and taken < n and len(out) < limit:
            t = src.pop(0)
            if t.uri in seen:
                continue
            seen.add(t.uri)
            out.append(t)
            taken += 1

    while (p or g) and len(out) < limit:
        before = len(out)
        take(g, gemini_every)  # lead with a fresh pick
        take(p, playlist_every)
        if len(out) == before:
            break
    return out
