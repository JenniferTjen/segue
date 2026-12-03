import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from "react";
import { Icon } from "./Icon";
import "./components.css";

/* ---------- Icon Button: Ink (global or main actions) or Quiet (secondary) ---------- */
type IconButtonProps = Omit<ButtonHTMLAttributes<HTMLButtonElement>, "style"> & {
  icon: string;
  label: string; // accessible name
  style?: "ink" | "quiet";
  size?: 40 | 52 | 64 | 72;
};

export function IconButton({ icon, label, style = "ink", size = 52, ...rest }: IconButtonProps) {
  return (
    <button
      type="button"
      className="icon-btn"
      data-style={style}
      aria-label={label}
      style={{ width: size, height: size }}
      {...rest}
    >
      <Icon name={icon} size={size >= 64 ? 28 : 24} />
    </button>
  );
}

/* ---------- Button ---------- */
export function Button({
  variant = "primary",
  ...rest
}: Omit<ButtonHTMLAttributes<HTMLButtonElement>, "style"> & { variant?: "primary" | "secondary" }) {
  return <button type="button" className="btn" data-style={variant} {...rest} />;
}

/* ---------- Chip ---------- */
export function Chip({ selected, children, ...rest }: ButtonHTMLAttributes<HTMLButtonElement> & { selected: boolean }) {
  return (
    <button type="button" className="chip" aria-pressed={selected} {...rest}>
      {children}
    </button>
  );
}

/* ---------- Field: the label stays visible above the box ---------- */
export function Field({ label, id, ...rest }: InputHTMLAttributes<HTMLInputElement> & { label: string; id: string }) {
  return (
    <label className="field" htmlFor={id}>
      <span className="label">{label}</span>
      <input id={id} {...rest} />
    </label>
  );
}

/* ---------- Search Bar ---------- */
export function SearchBar(props: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <div className="search">
      <Icon name="search" size={22} />
      <input type="search" aria-label="Search occasions" {...props} />
    </div>
  );
}

/* ---------- Occasion Tile: 175 x 120, quarter-circle bite (radius 56) top right ---------- */
export function OccasionTile({
  label,
  caption,
  icon,
  onClick,
  disabled,
}: {
  label: string;
  caption: string;
  icon: string;
  onClick: () => void;
  disabled?: boolean;
}) {
  // Same outline as the Figma tile, drawn as a path so the fill and the 1px line follow the bite.
  const d = "M16 0H119A56 56 0 0 0 175 56V104a16 16 0 0 1-16 16H16A16 16 0 0 1 0 104V16A16 16 0 0 1 16 0Z";
  return (
    <button type="button" className="tile" onClick={onClick} disabled={disabled}>
      <svg className="tile-shape" viewBox="0 0 175 120" preserveAspectRatio="none" aria-hidden="true">
        <path d={d} fill="var(--card)" stroke="var(--line)" strokeWidth="1" vectorEffect="non-scaling-stroke" />
      </svg>
      <span className="tile-icon">
        <Icon name={icon} size={26} />
      </span>
      <span className="tile-text">
        <span className="heading-3">{label}</span>
        <span className="caption">{caption}</span>
      </span>
    </button>
  );
}

/* ---------- Activity Pill: current activity, and the switch control ---------- */
export function ActivityPill({
  title,
  icon,
  onSwitch,
}: {
  title: string;
  icon: string;
  onSwitch?: () => void;
}) {
  const content: ReactNode = (
    <>
      <Icon name={icon} size={28} />
      <span className="heading">{title}</span>
      {onSwitch && <Icon name="swap" size={24} />}
    </>
  );
  return onSwitch ? (
    <button type="button" className="pill" onClick={onSwitch} aria-label={`${title}. Switch activity`}>
      {content}
    </button>
  ) : (
    <div className="pill">{content}</div>
  );
}

/* ---------- Toast with an action (Undo) ---------- */
export function Toast({ message, actionLabel, onAction }: { message: string; actionLabel?: string; onAction?: () => void }) {
  return (
    <div className="toast" role="status">
      <span>{message}</span>
      {actionLabel && onAction && (
        <button type="button" onClick={onAction}>
          {actionLabel}
        </button>
      )}
    </div>
  );
}
