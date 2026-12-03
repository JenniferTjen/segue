import type { ErrorCode, Occasion, SpotifyStatus, SwitchResult } from "./types";

export class ApiError extends Error {
  code: ErrorCode;
  constructor(code: ErrorCode, message: string) {
    super(message);
    this.code = code;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`/api${path}`, {
      headers: { "Content-Type": "application/json" },
      ...init,
    });
  } catch {
    throw new ApiError("network", "Segue could not reach the server. Is the backend running?");
  }
  if (!res.ok) {
    let body: { code?: ErrorCode; message?: string } = {};
    try {
      body = await res.json();
    } catch {
      /* not JSON */
    }
    // A bare 500/502 means the backend crashed or is not running (the dev proxy answers 500).
    const fallback =
      res.status >= 500
        ? `The Segue server had a problem (${res.status}). Check the backend terminal for the error.`
        : "Something went wrong.";
    throw new ApiError(body.code ?? "error", body.message ?? fallback);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  spotifyStatus: () => request<SpotifyStatus>("/spotify/status"),
  spotifyLoginUrl: () => request<{ url: string }>("/spotify/login"),
  occasions: () => request<Occasion[]>("/occasions"),
  updateOccasion: (id: number, patch: Partial<Occasion>) =>
    request<Occasion>(`/occasions/${id}`, { method: "PATCH", body: JSON.stringify(patch) }),
  createOccasion: (body: Partial<Occasion> & { name: string }) =>
    request<Occasion>("/occasions", { method: "POST", body: JSON.stringify(body) }),
  switchTo: (occasion_id: number) =>
    request<SwitchResult>("/switch", { method: "POST", body: JSON.stringify({ occasion_id }) }),
  rate: (occasion_id: number, title: string, artist: string, rating: 1 | -1, source: "gemini" | "playlist") =>
    request<{ ok: boolean }>("/ratings", {
      method: "POST",
      body: JSON.stringify({ occasion_id, title, artist, rating, source }),
    }),
  pause: () => request<void>("/player/pause", { method: "POST" }),
  resume: () => request<void>("/player/resume", { method: "POST" }),
  next: () => request<void>("/player/next", { method: "POST" }),
  previous: () => request<void>("/player/previous", { method: "POST" }),
};
