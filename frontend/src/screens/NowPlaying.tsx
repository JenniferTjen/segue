import { useState } from "react";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { ActivityPill, IconButton } from "../components/ui";
import type { Occasion, SwitchResult } from "../types";

/** B3. Now playing. Shows the head of the queue; Spotify drives the real playback. */
export function NowPlaying({
  occasion,
  result,
  onSwitch,
  onSettings,
}: {
  occasion: Occasion;
  result: SwitchResult;
  onSwitch: () => void;
  onSettings: () => void;
}) {
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [rated, setRated] = useState<Record<string, 1 | -1>>({});
  const [note, setNote] = useState<string | null>(null);
  const [why, setWhy] = useState(false);

  const track = result.queue[index];
  if (!track) return null;

  async function control(fn: () => Promise<void>, after?: () => void) {
    try {
      await fn();
      after?.();
      setNote(null);
    } catch (e) {
      setNote(e instanceof Error ? e.message : "Spotify could not do that.");
    }
  }

  async function rate(value: 1 | -1) {
    setRated((r) => ({ ...r, [track.uri]: value }));
    try {
      await api.rate(occasion.id, track.title, track.artist, value, track.source);
    } catch {
      setNote("Could not save your rating.");
    }
  }

  const next = () => control(api.next, () => { setIndex((i) => Math.min(i + 1, result.queue.length - 1)); setWhy(false); });
  const prev = () => control(api.previous, () => { setIndex((i) => Math.max(i - 1, 0)); setWhy(false); });
  const toggle = () => control(playing ? api.pause : api.resume, () => setPlaying((p) => !p));
  const upNext = result.queue[index + 1];

  return (
    <main className="screen">
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <ActivityPill title={occasion.name} icon={occasion.icon} onSwitch={onSwitch} />
        <IconButton icon="sliders" label="Settings" size={64} onClick={onSettings} />
      </header>

      {track.album_art_url && (
        // Album art is shown unaltered (Spotify rule).
        <img
          src={track.album_art_url}
          alt={`Album art for ${track.title}`}
          style={{ width: "100%", aspectRatio: "1", objectFit: "cover", borderRadius: "var(--radius-lg)" }}
        />
      )}

      <section style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "var(--space-md)" }}>
        <div>
          <div className="subheading">{track.title}</div>
          <div className="label" style={{ color: "var(--secondary)" }}>{track.artist}</div>
          {upNext && <div className="caption" style={{ marginTop: 4 }}>Up next: {upNext.title}</div>}
        </div>
        <div style={{ display: "flex", gap: "var(--space-sm)" }}>
          <IconButton icon="thumbs-down" label="Thumbs down" style="quiet" size={40}
            aria-pressed={rated[track.uri] === -1} onClick={() => rate(-1)} />
          <IconButton icon="thumbs-up" label="Thumbs up" style="quiet" size={40}
            aria-pressed={rated[track.uri] === 1} onClick={() => rate(1)} />
        </div>
      </section>

      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: "var(--space-2xl)" }}>
        <IconButton icon="skip-previous" label="Previous" style="quiet" size={52} onClick={prev} />
        <IconButton icon={playing ? "pause" : "play"} label={playing ? "Pause" : "Play"} size={72} onClick={toggle} />
        <IconButton icon="skip-next" label="Next" style="quiet" size={52} onClick={next} />
      </div>

      {note && <div className="message" role="alert">{note}</div>}

      <footer style={{ display: "flex", flexDirection: "column", gap: "var(--space-sm)", marginTop: "auto" }}>
        {track.source === "gemini" && track.reason && (
          <>
            <button type="button" className="caption"
              style={{ background: "none", border: 0, padding: 0, textAlign: "left", textDecoration: "underline" }}
              onClick={() => setWhy((w) => !w)}>
              Why this song?
            </button>
            {why && <div className="message">{track.reason}</div>}
          </>
        )}
        {/* TODO: add the official Spotify logo asset from Spotify's brand guidelines next to this link. */}
        {track.spotify_url && (
          <a href={track.spotify_url} target="_blank" rel="noreferrer" className="label"
            style={{ display: "inline-flex", alignItems: "center", gap: 6, color: "var(--ink)" }}>
            Listen on Spotify <Icon name="external" size={16} />
          </a>
        )}
        <span className="caption">Playing on {result.playing_on ?? "your device"}.</span>
      </footer>
    </main>
  );
}
