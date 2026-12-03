import { useState } from "react";
import { Button, Chip, Field } from "../components/ui";
import type { Occasion } from "../types";

const MOODS = ["Chill", "Focus", "Hype", "Mellow"];

const split = (s: string) =>
  s
    .split(",")
    .map((x) => x.trim())
    .filter(Boolean);

/** A3. First time quick card: optional, with "Start fresh". */
export function QuickCard({
  occasion,
  onSave,
  onSkip,
}: {
  occasion: Occasion;
  onSave: (patch: Partial<Occasion>) => void;
  onSkip: () => void;
}) {
  const [artists, setArtists] = useState("");
  const [genres, setGenres] = useState("");
  const [mood, setMood] = useState<string | null>(null);

  return (
    <main className="screen">
      <h1 className="heading">
        Make <em>{occasion.name}</em> yours
      </h1>
      <p style={{ margin: 0, color: "var(--secondary)" }}>All optional. Segue learns as you listen.</p>

      <Field
        id="artists"
        label="Favourite artists"
        placeholder="Type any you like, separated by commas"
        value={artists}
        onChange={(e) => setArtists(e.target.value)}
      />
      <Field
        id="genres"
        label="Genres"
        placeholder="For example lo-fi or jazz"
        value={genres}
        onChange={(e) => setGenres(e.target.value)}
      />

      <div className="field">
        <span className="label">Mood</span>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "var(--space-sm)" }}>
          {MOODS.map((m) => (
            <Chip key={m} selected={mood === m} onClick={() => setMood(mood === m ? null : m)}>
              {m}
            </Chip>
          ))}
        </div>
      </div>

      <div className="actions">
        <Button variant="secondary" onClick={onSkip}>
          Start fresh
        </Button>
        <Button
          onClick={() =>
            onSave({ favourite_artists: split(artists), genres: split(genres), mood, quick_card_done: true })
          }
        >
          Save and play
        </Button>
      </div>
    </main>
  );
}
