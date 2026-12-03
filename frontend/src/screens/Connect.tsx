import { useState } from "react";
import { api } from "../api";
import { LogoMark } from "../components/LogoMark";
import { Button } from "../components/ui";

/** A1. Connect Spotify */
export function Connect({ message }: { message?: string }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function connect() {
    setBusy(true);
    setError(null);
    try {
      const { url } = await api.spotifyLoginUrl();
      window.location.href = url;
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not start Spotify sign in.");
      setBusy(false);
    }
  }

  return (
    <main className="screen" style={{ justifyContent: "center", alignItems: "center", textAlign: "center" }}>
      <LogoMark size={96} />
      <h1 className="display">
        Music for what you&apos;re <em>doing</em>
      </h1>
      <p style={{ margin: 0, color: "var(--secondary)" }}>
        Tap an activity and Segue plays songs that fit, in your own Spotify.
      </p>
      {(message || error) && (
        <div className="message" role="alert">
          <span>{message || error}</span>
        </div>
      )}
      <Button onClick={connect} disabled={busy}>
        {busy ? "Opening Spotify…" : "Connect Spotify"}
      </Button>
      <span className="caption">Spotify Premium is needed to play music from Segue.</span>
    </main>
  );
}
