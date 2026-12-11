import type { Status } from "../types";

export const statusNames: Record<Status, string> = {
  ALERT: "Alert",
  WATCH: "Watch",
  ROUTINE: "Routine monitoring",
  INSUFFICIENT_DATA: "Insufficient data",
  MODEL_UNAVAILABLE: "Model unavailable",
};
/** Null stays a dash — never coerced to zero. */
export const pct = (n: number | null | undefined, digits = 0) =>
  n == null ? "—" : `${(n * 100).toFixed(digits)}%`;
export const num = (n: number | null | undefined, digits = 2) =>
  n == null ? "—" : n.toFixed(digits);
export const short = (id: string) => id.split("-").slice(1, 2)[0];
export const human = (s: string) => s.replaceAll("_", " ");
export const labelDate = (s: string) => s.slice(5);
