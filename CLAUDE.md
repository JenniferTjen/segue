# Segue

Context for Claude Code. Last updated Nov 30, 2026.

## What this is

Segue is a personal web app that plays music for what you're doing. It is also a portfolio case study, built in a two-week sprint (Nov 27 to Dec 10, about 40 hours).

Core promise: tap what you're doing, and get fitting music you haven't just heard.

Main question: How might we help people move between activities with music that fits, without making them stop to find it?

## How to work with me

- Guide me and explain your reasoning. I prefer to build independently, so ask before writing a whole feature for me.
- Keep it warm, casual and concise.
- No em dashes in written content.
- Don't commit or push unless I ask.
- Never read, print or commit `.env` or `.cache`.

## Current step

Spike finished Nov 30. Next: write the flow and spec from the Figma wireframes (Nov 30 to Dec 1).

Spike result (`spike.py`), all checks passed:
- Logs in to Spotify, searches for one song and plays it on a real device.
- Device choice: the active device, otherwise the first one listed.
- Reads songs from a playlist I own or collaborate on, through `/playlists/{id}/items`. Spotipy 2.26's `playlist_items` already uses that endpoint.
- Handles no search results, no devices, playback errors and unreadable playlists with a short message instead of a crash.

Setup:
- Repo cloned from https://github.com/JenniferTjen/segue.
- `.gitignore` covers `.env`, `.cache`, `.venv/` and `__pycache__/`.
- `.venv` has `spotipy` 2.26.0 and `python-dotenv`. It runs Python 3.9.6 (the macOS one), so rebuild it on 3.11 or newer before the FastAPI step.
- `.env` holds `SPOTIPY_CLIENT_ID`, `SPOTIPY_CLIENT_SECRET` and `SPOTIPY_REDIRECT_URI=http://127.0.0.1:8888/callback`.
- Scopes: `user-read-playback-state`, `user-modify-playback-state`, `playlist-read-private`, `playlist-read-collaborative`. Spotipy asks for a new login by itself when scopes change, so `.cache` doesn't need deleting.

Planned stack after the spike: Python with FastAPI on the backend, React on the frontend.

## MVP

1. Home screen with one-tap occasion buttons (Studying, Gym, Cooking, Chores, and custom ones).
2. First time an occasion is tapped: optional quick card for favourite artists, genres and mood, or "Start fresh". Editable later under "Your occasions".
3. Gemini gets the occasion, typed preferences and ratings of its own picks. It returns title, artist, reason and spare songs.
4. My app (not Gemini) searches Spotify, plays the matches and skips misses.
5. The app skips songs Segue played recently.
6. Users can link their own playlists to an occasion. The app alternates playlist songs with Gemini picks and removes duplicates.
7. Switching: tap an occasion and it switches right away, with Undo. Current music keeps playing while the new set loads.
8. Now playing: Spotify attribution, thumbs up or down on every song, play/pause/skip, and a small "Why this song?" link (Gemini picks only).
9. Google Calendar is optional and read only.
10. States: loading, no active Spotify device, could not build set, empty calendar, reconnect calendar.

Priority: quick card and thumbs before playlists. Playlists are the first thing to cut if Dec 4 gets tight.

## Hard data rules

- Nothing returned by Spotify goes to Gemini: no search results, playlist names, songs, artists, listening history, track details, or ratings of playlist songs. Spotify's Developer Terms ban putting Spotify Content into an AI model (https://developer.spotify.com/terms). Storing it first does not change this.
- Gemini may receive: event titles and times, preferences typed into Segue, and ratings of its own picks.
- All filtering and mixing happens in app code.
- Save playlist IDs with their occasion and read songs fresh. Do not cache Spotify content beyond immediate use.
- Album art stays unaltered. Spotify content needs the Spotify logo and a link back.

## Platform limits

- Spotify development mode: 5 users, app owner needs Premium.
- Redirect URI must use `http://127.0.0.1`, not `localhost`.
- Playlist items are only available for playlists the user owns or collaborates on. The endpoint is `/playlists/{id}/items` (the old `/tracks` one was removed in 2026), so check that any library call uses it.
- New apps can't use Spotify Recommendations or Audio Features, so Gemini judges mood from its own knowledge.
- Google OAuth in testing mode expires after 7 days.
- Open risk: Spotify Developer Policy III.11 (replicating a core experience) may need written permission. Treat Segue as an unapproved personal prototype.

## Out of scope

Public launch, DJ voice, voice commands, audio mixing or crossfades, transition songs between activities (cut Nov 29), motion or location sensing, iOS app, full design system.

Later idea: connectors for YouTube and Apple Music (terms not checked).

## Still to decide

- How far back counts as "recent" (suggested start: 7 days).
- How long Undo stays on screen.
- How to make the first instant switch less surprising. Suggested wording, not yet approved: "Switch activity" and "Switch music to...".
- Mix of playlist songs and new picks (starting point: alternate one and one).

## Schedule

- Nov 30 to Dec 1: flow, spec and spike
- Dec 2 to 4: tap switching, quick card, thumbs, recent-play filter, optional calendar, then playlists
- Dec 5 to 6: Gemini picks and playback
- Dec 7 to 8: brand the screen (fonts: Oi and Azeret Mono)
- Dec 9: real-day test (do people tap to switch? do picks feel fresh?)
- Dec 10: demo and case study notes

## Design reference

Figma wireframes: https://www.figma.com/design/eQ4DsmXoVOmuZH3pLZGGye/Segue?node-id=106-87

## Case study

I log decisions in a Notion diary called "Segue diary log". When we make a decision or hit a limit while building, remind me to log it.
