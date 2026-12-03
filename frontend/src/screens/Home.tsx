import { useMemo, useState } from "react";
import { LogoTile } from "../components/LogoMark";
import { IconButton, OccasionTile, SearchBar } from "../components/ui";
import type { Occasion } from "../types";

function playedLabel(iso: string | null): string {
  if (!iso) return "Not played yet";
  const mins = Math.floor((Date.now() - new Date(iso).getTime()) / 60000);
  if (mins < 60) return "Played just now";
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `Played ${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days === 1) return "Played yesterday";
  if (days < 7) return `Played ${days} days ago`;
  return days < 14 ? "Played last week" : `Played ${Math.floor(days / 7)} weeks ago`;
}

/** B1. Home */
export function Home({
  occasions,
  busyId,
  error,
  onPick,
  onEdit,
  onSettings,
}: {
  occasions: Occasion[];
  busyId: number | null;
  error: string | null;
  onPick: (o: Occasion) => void;
  onEdit: () => void;
  onSettings: () => void;
}) {
  const [query, setQuery] = useState("");
  const shown = useMemo(
    () => occasions.filter((o) => o.name.toLowerCase().includes(query.trim().toLowerCase())),
    [occasions, query],
  );

  return (
    <main className="screen">
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <LogoTile size={52} />
        <IconButton icon="sliders" label="Settings" style="quiet" size={52} onClick={onSettings} />
      </header>

      <h1 className="display">
        What are you <em>doing</em>?
      </h1>

      <SearchBar placeholder="Search occasions" value={query} onChange={(e) => setQuery(e.target.value)} />

      {error && (
        <div className="message" role="alert">
          {error}
        </div>
      )}

      <section
        aria-label="Occasions"
        style={{ display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: "var(--space-md)" }}
      >
        {shown.map((o) => (
          <OccasionTile
            key={o.id}
            label={o.name}
            caption={busyId === o.id ? "Building your set…" : playedLabel(o.last_played_at)}
            icon={o.icon}
            disabled={busyId !== null}
            onClick={() => onPick(o)}
          />
        ))}
      </section>
      {shown.length === 0 && <p className="caption">No occasions match &ldquo;{query}&rdquo;.</p>}

      <p className="caption" style={{ margin: 0 }}>
        Calendar is off. Turn it on in Settings.
      </p>

      <div style={{ position: "sticky", bottom: "var(--space-xl)", alignSelf: "flex-end", marginTop: "auto" }}>
        <IconButton icon="pencil" label="Edit your occasions" size={64} onClick={onEdit} />
      </div>
    </main>
  );
}
