export type Occasion = {
  id: number;
  name: string;
  icon: string;
  favourite_artists: string[];
  genres: string[];
  mood: string | null;
  playlist_ids: string[];
  quick_card_done: boolean;
  position: number;
  last_played_at: string | null;
};

export type Track = {
  uri: string;
  title: string;
  artist: string;
  album_art_url: string | null;
  spotify_url: string | null;
  source: "gemini" | "playlist";
  reason: string | null;
};

export type SwitchResult = {
  occasion_id: number;
  started: boolean;
  playing_on: string | null;
  queue: Track[];
  undo_seconds: number;
  previous_occasion_id: number | null;
};

export type SpotifyStatus =
  | { connected: false }
  | { connected: true; display_name: string | null; product: string | null; premium: boolean | null };

/** Error codes the API sends. Each maps to a designed state in Figma. */
export type ErrorCode =
  | "spotify_not_connected"
  | "spotify_not_configured"
  | "no_device" // D1
  | "premium_needed" // E5
  | "set_build_failed" // D2
  | "playback_failed"
  | "not_found"
  | "network"
  | "error";
