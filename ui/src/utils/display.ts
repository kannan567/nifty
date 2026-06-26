import type { MoveLabel } from "../types";

const MOVE_LABELS: Record<MoveLabel, string> = {
  STRONG_UP: "Strong Up",
  MILD_UP: "Mild Up",
  FLAT: "Sideways",
  MILD_DOWN: "Mild Down",
  STRONG_DOWN: "Strong Down",
};

export function formatPct(value: number | null | undefined): string {
  if (value === null || value === undefined) return "—";
  const sign = value > 0 ? "+" : "";
  return `${sign}${value.toFixed(2)}%`;
}

export function formatNumber(value: number | null | undefined, digits = 2): string {
  if (value === null || value === undefined) return "—";
  return value.toLocaleString("en-IN", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function biasColor(bias: "BULLISH" | "BEARISH" | "NEUTRAL"): string {
  if (bias === "BULLISH") return "var(--bull)";
  if (bias === "BEARISH") return "var(--bear)";
  return "var(--neutral)";
}

export function moveLabelColor(label: MoveLabel): string {
  if (label === "STRONG_UP" || label === "MILD_UP") return "var(--bull)";
  if (label === "STRONG_DOWN" || label === "MILD_DOWN") return "var(--bear)";
  return "var(--neutral)";
}

export function formatMoveLabel(label: MoveLabel): string {
  return MOVE_LABELS[label];
}

export function scoreBarWidth(score: number): string {
  const pct = Math.min(100, Math.abs(score) * 100);
  return `${pct}%`;
}

export function categoryScoreColor(score: number): string {
  if (score > 0.15) return "var(--bull)";
  if (score < -0.15) return "var(--bear)";
  return "var(--neutral)";
}
