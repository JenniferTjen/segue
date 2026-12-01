from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

scope = "user-read-playback-state user-modify-playback-state playlist-read-private playlist-read-collaborative"
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(scope=scope))

me = sp.current_user()
print("Logged in as:", me["display_name"])


# 1. Search, pick a device, play
def play_test_song():
    results = sp.search(q="bohemian rhapsody", type="track", limit=1)
    tracks = results["tracks"]["items"]
    if not tracks:
        print("No results found.")
        return

    track_uri = tracks[0]["uri"]
    devices = sp.devices()["devices"]
    if not devices:
        print("No devices found. Open Spotify on a device and try again.")
        return

    # Prefer the device that's already active, otherwise take the first one
    device = next((d for d in devices if d["is_active"]), devices[0])

    try:
        sp.start_playback(device_id=device["id"], uris=[track_uri])
        print(f"Playing {track_uri} on {device['name']}")
    except spotipy.SpotifyException as e:
        print("Playback failed:", e.msg)


# 2. Read one playlist I own (or collaborate on)
def read_own_playlist():
    playlists = sp.current_user_playlists(limit=50)["items"]
    own = [p for p in playlists if p["owner"]["id"] == me["id"] or p["collaborative"]]
    if not own:
        print("No playlists you own or collaborate on.")
        return

    playlist = own[0]
    print(f"\nReading playlist: {playlist['name']}")

    try:
        page = sp.playlist_items(playlist["id"], limit=10)
    except spotipy.SpotifyException as e:
        print("Could not read playlist:", e.msg)
        return

    for entry in page["items"]:
        # The /items endpoint may name the field "item"; older responses used "track"
        track = entry.get("item") or entry.get("track")
        if not track:
            continue  # local file or unavailable song
        artists = ", ".join(a["name"] for a in track.get("artists", []))
        print(f"- {track['name']} by {artists} ({track['uri']})")


play_test_song()
read_own_playlist()
