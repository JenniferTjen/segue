import { useId, useMemo } from "react";

/**
 * Segue mark: the four-loop line with a quiet S in the line weight (Figma "S-Q3 Pen feel").
 * The path is generated here so it stays in sync with the design maths.
 */
type P = [number, number];

const QUARTER: P[] = [
  [120, 60], [119.5, 57.8], [118, 56], [114.8, 53.5], [110.7, 52.1], [105, 51.5], [97, 52.4],
  [89, 54.8], [80, 59.3], [72.4, 64.9], [65.5, 71.7], [59.8, 79.3], [56.2, 85.8], [54.2, 90.6],
  [52.7, 95.4], [51.9, 100], [51.5, 104.4], [51.6, 107.7], [52.1, 110.7], [53.2, 114.3],
  [55.1, 117.4], [57.5, 119.4],
];

const rot = ([px, py]: P, k: number): P => {
  let x = px - 60;
  let y = py - 60;
  for (let i = 0; i < k; i++) [x, y] = [-y, x];
  return [x + 60, y + 60];
};

function catmullClosed(pts: P[], n: number): P[] {
  const P0 = [pts[pts.length - 1], ...pts, pts[0], pts[1]];
  const out: P[] = [];
  for (let i = 1; i < P0.length - 2; i++) {
    const [p0, p1, p2, p3] = [P0[i - 1], P0[i], P0[i + 1], P0[i + 2]];
    for (let s = 0; s < n; s++) {
      const t = s / n;
      const f = (d: 0 | 1) =>
        0.5 *
        (2 * p1[d] +
          (-p0[d] + p2[d]) * t +
          (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t * t +
          (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t * t * t);
      out.push([f(0), f(1)]);
    }
  }
  return out;
}

const smooth = (v: number[], w: number) =>
  v.map((_, i) => {
    let s = 0;
    for (let j = -w; j <= w; j++) s += v[(i + j + v.length) % v.length];
    return s / (2 * w + 1);
  });

const ss = (t: number) => {
  const x = Math.max(0, Math.min(1, t));
  return x * x * (3 - 2 * x);
};

function buildPath(lo: number, hi: number): string {
  const ctrl: P[] = [];
  for (const k of [2, 3, 0, 1]) QUARTER.forEach((p) => ctrl.push(rot(p, k)));
  const c = catmullClosed(ctrl, 6);
  const n = c.length;
  const tang = c.map((_, i) => {
    const a = c[(i - 1 + n) % n];
    const b = c[(i + 1) % n];
    return Math.atan2(b[1] - a[1], b[0] - a[0]);
  });
  // heavier top and bottom loops and the diagonal spine
  const arms = smooth(
    c.map(([x, y]) => {
      const dx = x - 60;
      const dy = y - 60;
      const r = Math.hypot(dx, dy);
      const arm = ss((Math.abs(dy) - 0.5 * Math.abs(dx)) / 50);
      const quad = dx * dy < 0 ? ss(1 - r / 45) : 0;
      return lo + (hi - lo) * Math.max(arm, quad);
    }),
    6,
  );
  // pen-style contrast along the diagonal
  const nib = smooth(tang.map((th) => lo + (hi - lo) * Math.abs(Math.sin(th + Math.PI / 4))), 4);
  const w = smooth(arms.map((a, i) => 0.5 * a + 0.5 * nib[i]), 3);

  const left: P[] = [];
  const right: P[] = [];
  for (let i = 0; i < n; i++) {
    const nx = -Math.sin(tang[i]);
    const ny = Math.cos(tang[i]);
    const h = w[i] / 2;
    left.push([c[i][0] + nx * h, c[i][1] + ny * h]);
    right.push([c[i][0] - nx * h, c[i][1] - ny * h]);
  }
  right.reverse();
  const sub = (pts: P[]) => "M" + pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join("L") + "Z";
  return sub(left) + sub(right);
}

export function LogoMark({
  size = 48,
  small = false,
  fill = "var(--accent-mark)",
  decorative = false,
  stroke,
  strokeWidth = 0,
  style,
}: {
  size?: number;
  small?: boolean;
  fill?: string;
  decorative?: boolean; // true when another element already labels it (hides it from screen readers)
  stroke?: string;
  strokeWidth?: number; // in mark units (the mark is drawn on a 120 unit grid)
  style?: React.CSSProperties;
}) {
  // Small sizes get a heavier minimum line so the shape holds up (Figma "Size=Small").
  const d = useMemo(() => (small ? buildPath(5.6, 9) : buildPath(3.4, 7.6)), [small]);
  return (
    <svg
      width={size}
      height={size}
      viewBox="-4 -4 128 128"
      {...(decorative ? { "aria-hidden": true } : { role: "img", "aria-label": "Segue" })}
      style={style}
    >
      <path
        d={d}
        fill={fill}
        fillRule="nonzero"
        stroke={stroke}
        strokeWidth={strokeWidth}
        strokeLinejoin="round"
      />
    </svg>
  );
}

// If you export the real Figma "Logo Tile" Variant2 (right-click it, Export, PNG at 3x or more, or SVG)
// and save it as frontend/src/assets/logo-tile.png (or .svg), the app uses that image instead of the
// CSS approximation below. This is the only way to get Figma's glass effect pixel for pixel.
const exported = Object.values(
  import.meta.glob("../assets/logo-tile.{png,svg,webp}", { eager: true, query: "?url", import: "default" }),
)[0] as string | undefined;

/**
 * Logo Tile "Variant2" from Figma: the pink glass logo. A blurred pink copy of the mark glows
 * underneath, and a glass-style mark with a pink shadow sits on top, so the pink shows through
 * it as a soft gradient. No tile background. The box clips its contents, like the Figma frame.
 *
 * Figma's glass effect (refraction, light from 315 degrees, dispersion) has no CSS equivalent,
 * so it is approximated: a translucent fill that is lighter at the top left, and a rim light
 * that fades from bright at the top left to a faint pink at the bottom right.
 * Sizes follow the design: mark 80% of the tile, glow blur 17/120, shadow 8.9/120.
 */
export function LogoTile({ size = 52 }: { size?: number }) {
  const uid = useId().replace(/:/g, "");
  const d = useMemo(() => (size < 64 ? buildPath(5.6, 9) : buildPath(3.4, 7.6)), [size]);
  const markSize = size * 0.8;
  const inset = (size - markSize) / 2;
  const layer: React.CSSProperties = { position: "absolute", left: inset, top: inset };

  if (exported) {
    return <img src={exported} width={size} height={size} alt="Segue" style={{ flex: "none", display: "block" }} />;
  }

  return (
    <div
      role="img"
      aria-label="Segue"
      style={{ position: "relative", width: size, height: size, flex: "none", overflow: "hidden", borderRadius: size * 0.2 }}
    >
      {/* glow: blurred pink copy of the mark */}
      <svg
        width={markSize}
        height={markSize}
        viewBox="-4 -4 128 128"
        aria-hidden="true"
        style={{ ...layer, filter: `blur(${(17 / 120) * size}px)` }}
      >
        <path d={d} fill="var(--accent-mark)" fillRule="nonzero" />
      </svg>
      {/* glass mark */}
      <svg
        width={markSize}
        height={markSize}
        viewBox="-4 -4 128 128"
        aria-hidden="true"
        style={{ ...layer, filter: `drop-shadow(0 0 ${(8.9 / 120) * size}px var(--accent-mark))` }}
      >
        <defs>
          <linearGradient id={`${uid}-fill`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="0.42" />
            <stop offset="0.55" stopColor="#fff" stopOpacity="0.1" />
            <stop offset="1" stopColor="#fff" stopOpacity="0.04" />
          </linearGradient>
          <linearGradient id={`${uid}-rim`} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="1" />
            <stop offset="0.5" stopColor="#fff" stopOpacity="0.45" />
            <stop offset="1" stopColor="#fff" stopOpacity="0.2" />
          </linearGradient>
        </defs>
        <path
          d={d}
          fill={`url(#${uid}-fill)`}
          fillRule="nonzero"
          stroke={`url(#${uid}-rim)`}
          strokeWidth="1.3"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
}
