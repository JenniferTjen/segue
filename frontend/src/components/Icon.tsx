import type { ReactNode } from "react";

/** Hand-drawn line icons: 24px grid, 1.2 stroke, round caps and joins, colour from currentColor. */
const PATHS: Record<string, ReactNode> = {
  book: (
    <>
      <path d="M5 4.5h10.5a2.5 2.5 0 0 1 2.5 2.5v12.5H7.5A2.5 2.5 0 0 1 5 17V4.5Z" />
      <path d="M5 17a2.5 2.5 0 0 1 2.5-2.5H18" />
      <path d="M20.2 3.4l.5 1.2 1.2.5-1.2.5-.5 1.2-.5-1.2-1.2-.5 1.2-.5.5-1.2Z" />
    </>
  ),
  dumbbell: (
    <>
      <path d="M7 8v8M17 8v8M4.5 10v4M19.5 10v4M7 12h10" />
      <path d="M20.5 4.6l.4 1 1 .4-1 .4-.4 1-.4-1-1-.4 1-.4.4-1Z" />
    </>
  ),
  pot: (
    <>
      <path d="M5 11h14v5.5a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V11Z" />
      <path d="M3 11h18M9 8.5c-.8-1-.8-2 0-3M13 8.5c-.8-1-.8-2 0-3M17 8.5c-.8-1-.8-2 0-3" />
    </>
  ),
  bubbles: (
    <>
      <circle cx="9" cy="14.5" r="4.5" />
      <circle cx="16.5" cy="8" r="3" />
      <circle cx="17.5" cy="16.5" r="1.8" />
      <path d="M7.4 13.2a2 2 0 0 1 1.6-1" />
    </>
  ),
  sliders: (
    <>
      <path d="M4 8h9M17 8h3M4 16h3M11 16h9" />
      <circle cx="15" cy="8" r="2" />
      <circle cx="9" cy="16" r="2" />
    </>
  ),
  plus: <path d="M12 5v14M5 12h14" />,
  pencil: (
    <>
      <path d="M4.5 19.5l1-4L16.8 4.2a1.8 1.8 0 0 1 2.5 0l.5.5a1.8 1.8 0 0 1 0 2.5L8.5 18.5l-4 1Z" />
      <path d="M14.5 6.5l3 3" />
    </>
  ),
  close: <path d="M6 6l12 12M18 6L6 18" />,
  swap: (
    <>
      <path d="M5 9h13M15 5.5L18.5 9 15 12.5" />
      <path d="M19 15H6M9 11.5L5.5 15 9 18.5" />
    </>
  ),
  search: (
    <>
      <circle cx="11" cy="11" r="6.5" />
      <path d="M16 16l4.5 4.5" />
    </>
  ),
  "thumbs-up": (
    <>
      <path d="M7 10.5v9H4.5a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1H7Z" />
      <path d="M7 10.5l3.5-6a2 2 0 0 1 2 2.5l-.7 3h5.7a2 2 0 0 1 2 2.4l-1 5a2 2 0 0 1-2 1.6H7" />
    </>
  ),
  "thumbs-down": (
    <>
      <path d="M7 13.5v-9H4.5a1 1 0 0 0-1 1v7a1 1 0 0 0 1 1H7Z" />
      <path d="M7 13.5l3.5 6a2 2 0 0 0 2-2.5l-.7-3h5.7a2 2 0 0 0 2-2.4l-1-5a2 2 0 0 0-2-1.6H7" />
    </>
  ),
  "skip-previous": (
    <>
      <path d="M6 5v14" />
      <path d="M18 6.2v11.6a.8.8 0 0 1-1.2.7l-8.4-5.8a.8.8 0 0 1 0-1.3l8.4-5.8a.8.8 0 0 1 1.2.6Z" />
    </>
  ),
  "skip-next": (
    <>
      <path d="M18 5v14" />
      <path d="M6 6.2v11.6a.8.8 0 0 0 1.2.7l8.4-5.8a.8.8 0 0 0 0-1.3L7.2 5.6A.8.8 0 0 0 6 6.2Z" />
    </>
  ),
  play: <path d="M8 5.6v12.8a.8.8 0 0 0 1.2.7l10-6.4a.8.8 0 0 0 0-1.4l-10-6.4A.8.8 0 0 0 8 5.6Z" />,
  pause: <path d="M8.5 5v14M15.5 5v14" />,
  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,
  asterisk: <path d="M12 4.5v15M5.5 8.2l13 7.6M18.5 8.2l-13 7.6" />,
  calendar: (
    <>
      <rect x="3.5" y="5" width="17" height="15.5" rx="3" />
      <path d="M3.5 10h17M8 3v4M16 3v4M12 13v4M10.3 14l3.4 2M13.7 14l-3.4 2" />
    </>
  ),
  "chevron-down": <path d="M7 9.5l5 5 5-5" />,
  "chevron-up": <path d="M7 14.5l5-5 5 5" />,
  external: (
    <>
      <path d="M14 5h5v5M19 5l-8 8" />
      <path d="M17 14v3.5a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 5 17.5v-9A1.5 1.5 0 0 1 6.5 7H10" />
    </>
  ),
};

export type IconName = keyof typeof PATHS;

/** Fallback for custom occasions: unknown names become the asterisk. */
export function iconOrDefault(name: string): IconName {
  return name in PATHS ? name : "asterisk";
}

export function Icon({ name, size = 24 }: { name: string; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.2}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {PATHS[iconOrDefault(name)]}
    </svg>
  );
}
