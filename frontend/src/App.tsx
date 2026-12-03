import { useCallback, useEffect, useRef, useState } from "react";
import { api, ApiError } from "./api";
import { Toast } from "./components/ui";
import { Connect } from "./screens/Connect";
import { Home } from "./screens/Home";
import { NowPlaying } from "./screens/NowPlaying";
import { QuickCard } from "./screens/QuickCard";
import type { Occasion, SwitchResult } from "./types";

type Screen =
  | { name: "loading" }
  | { name: "connect"; message?: string }
  | { name: "home" }
  | { name: "quick"; occasion: Occasion }
  | { name: "playing"; occasion: Occasion; result: SwitchResult };

export default function App() {
  const [screen, setScreen] = useState<Screen>({ name: "loading" });
  const [occasions, setOccasions] = useState<Occasion[]>([]);
  const [busyId, setBusyId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [toast, setToast] = useState<{ message: string; undoTo: number | null } | null>(null);
  const toastTimer = useRef<number | undefined>(undefined);

  const refresh = useCallback(async () => {
    setOccasions(await api.occasions());
  }, []);

  // Start: are we signed in to Spotify?
  useEffect(() => {
    (async () => {
      try {
        const status = await api.spotifyStatus();
        if (!status.connected) return setScreen({ name: "connect" });
        await refresh();
        setScreen({ name: "home" });
      } catch (e) {
        setScreen({ name: "connect", message: e instanceof Error ? e.message : undefined });
      }
    })();
  }, [refresh]);

  const showToast = useCallback((message: string, undoTo: number | null, seconds: number) => {
    window.clearTimeout(toastTimer.current);
    setToast({ message, undoTo });
    toastTimer.current = window.setTimeout(() => setToast(null), seconds * 1000);
  }, []);

  /** Tap an occasion: current music keeps playing until the new set is ready. */
  const doSwitch = useCallback(
    async (occasion: Occasion, isUndo = false) => {
      setBusyId(occasion.id);
      setError(null);
      try {
        const result = await api.switchTo(occasion.id);
        await refresh();
        setScreen({ name: "playing", occasion, result });
        if (!isUndo && result.previous_occasion_id && result.previous_occasion_id !== occasion.id) {
          showToast(`Switched to ${occasion.name}.`, result.previous_occasion_id, result.undo_seconds);
        } else {
          setToast(null);
        }
      } catch (e) {
        if (e instanceof ApiError && e.code === "spotify_not_connected") {
          return setScreen({ name: "connect", message: e.message });
        }
        setError(e instanceof Error ? e.message : "Something went wrong.");
        setScreen({ name: "home" });
      } finally {
        setBusyId(null);
      }
    },
    [refresh, showToast],
  );

  function pick(o: Occasion) {
    // First time an occasion is tapped: optional quick card, with "Start fresh".
    if (!o.quick_card_done) setScreen({ name: "quick", occasion: o });
    else void doSwitch(o);
  }

  async function saveQuick(o: Occasion, patch: Partial<Occasion>) {
    try {
      const updated = await api.updateOccasion(o.id, patch);
      await doSwitch(updated);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not save.");
      setScreen({ name: "home" });
    }
  }

  const soon = () => setError("This screen is next on the build list.");

  return (
    <div className="app">
      {screen.name === "loading" && <main className="screen" aria-busy="true" />}
      {screen.name === "connect" && <Connect message={screen.message} />}
      {screen.name === "home" && (
        <Home occasions={occasions} busyId={busyId} error={error} onPick={pick} onEdit={soon} onSettings={soon} />
      )}
      {screen.name === "quick" && (
        <QuickCard
          occasion={screen.occasion}
          onSave={(patch) => void saveQuick(screen.occasion, patch)}
          onSkip={() => void saveQuick(screen.occasion, { quick_card_done: true })}
        />
      )}
      {screen.name === "playing" && (
        <NowPlaying
          occasion={screen.occasion}
          result={screen.result}
          onSwitch={() => setScreen({ name: "home" })}
          onSettings={soon}
        />
      )}
      {toast && (
        <Toast
          message={toast.message}
          actionLabel={toast.undoTo ? "Undo" : undefined}
          onAction={() => {
            const prev = occasions.find((o) => o.id === toast.undoTo);
            setToast(null);
            if (prev) void doSwitch(prev, true);
          }}
        />
      )}
    </div>
  );
}
