# Segue

Tap what you're doing, get music that fits. Python (FastAPI) backend, React frontend, Spotify for playback, Gemini for picks.

## Run it (quick)

Fill in `SPOTIPY_CLIENT_ID` and `SPOTIPY_CLIENT_SECRET` in `.env`, then in a terminal: `bash dev.sh`. It sets up the venv, installs packages and starts both servers. Open http://127.0.0.1:5173.

## Run it (step by step)

You need Python 3.10 or newer (3.11+ recommended) and Node 20 or newer.

Backend (http://127.0.0.1:8888):

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env        # then fill in your Spotify keys
cd backend && uvicorn app.main:app --reload --host 127.0.0.1 --port 8888
```

Frontend (http://127.0.0.1:5173, proxies `/api` to the backend):

```bash
cd frontend
npm install
npm run dev
```

Spotify: the redirect URI is `http://127.0.0.1:8888/callback`, the same one the spike used. It must be listed under Redirect URIs in the developer dashboard for the app your client ID belongs to (the backend also answers on `/spotify/callback`).

Tests: `cd backend && python -m pytest`. Type check and build: `cd frontend && npm run build`.

## Layout

- `backend/app/routers`: occasions, spotify, play (switch, player controls, ratings), calendar (placeholder)
- `backend/app/services`: `set_builder` (the switch flow), `gemini`, `spotify_service`, `mix`, `recent`
- `frontend/src/styles/tokens.css`: design tokens from Figma
- `frontend/src/components`: Icon, LogoMark, and the UI kit (`ui.tsx`)
- `frontend/src/screens`: Connect (A1), Home (B1), QuickCard (A3), NowPlaying (B3)
- `spike.py`: the original Spotify spike

## Data rule

Nothing returned by Spotify goes to Gemini. `backend/app/services/gemini.py` builds the only payload Gemini sees, and `tests/test_logic.py` and `tests/test_switch.py` check it.
