// PlayerIdentity presentation adapter. athleteId is the stable key; everything else is presentation.
// Missing fields stay missing — nothing is generated from the ID except a neutral jersey pattern and
// the versioned UI alias.
import aliasMap from "./roster-aliases.v1.json";
import { IDENTITY_OVERRIDES } from "./identity-overrides";
import type { RoleCode } from "../features/lineup/types";

export interface PlayerIdentity {
  athleteId: string;
  /** Short source-ID fragment shown as secondary metadata. */
  sourceShort: string;
  team: string;
  /** Versioned UI alias, e.g. "A01". Not a name, not a shirt number, no ordering meaning. */
  alias: string;
  displayName?: string;
  preferredName?: string;
  photoAsset?: string;
  shirtNumber?: number;
  positions?: RoleCode[];
  provenance: "ui-alias-v1" | "ui-alias-fallback" | string;
  /** The label to show: preferred name > display name > "Player <alias>". */
  label: string;
  kit: Kit;
}
export interface Kit {
  base: string;
  trim: string;
  pattern: "solid" | "hoops" | "stripes" | "sash" | "halves";
}

const ALIASES: Record<string, string> = (aliasMap as { aliases: Record<string, string> }).aliases;
// Neutral kit colours, deliberately distinct from the red/amber/green status palette.
const KIT_BASES = ["#2E4A7D", "#5B3A8C", "#1F6F78", "#3D4A55", "#4B4F9E", "#2F5D50", "#6B4E2E", "#26364A"];
const KIT_TRIMS = ["#F3F8EB", "#C8F05A", "#D9E2EC"];
const PATTERNS: Kit["pattern"][] = ["solid", "hoops", "stripes", "sash", "halves"];

/** FNV-1a 32-bit — deterministic, local, no network. */
export function hash(s: string) {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

const cache = new Map<string, PlayerIdentity>();
export function identityFor(athleteId: string): PlayerIdentity {
  const hit = cache.get(athleteId);
  if (hit) return hit;
  const [team = "", sourceShort = athleteId] = athleteId.split("-");
  const mapped = ALIASES[athleteId];
  const alias = mapped ?? `${team.replace("Team", "").slice(0, 1) || "X"}·${sourceShort.slice(0, 4)}`;
  const o = IDENTITY_OVERRIDES[athleteId];
  const h = hash(athleteId);
  const id: PlayerIdentity = {
    athleteId,
    sourceShort,
    team,
    alias,
    displayName: o?.displayName,
    preferredName: o?.preferredName,
    photoAsset: o?.photoAsset,
    shirtNumber: o?.shirtNumber,
    positions: o?.positions,
    provenance: o ? o.provenance : mapped ? "ui-alias-v1" : "ui-alias-fallback",
    label: o?.preferredName || o?.displayName || `Player ${alias}`,
    kit: {
      base: KIT_BASES[h % KIT_BASES.length],
      trim: KIT_TRIMS[(h >>> 4) % KIT_TRIMS.length],
      pattern: PATTERNS[(h >>> 8) % PATTERNS.length],
    },
  };
  cache.set(athleteId, id);
  return id;
}

/** Search helper: matches source ID, alias, or supplied names. */
export function matchesQuery(athleteId: string, q: string) {
  if (!q) return true;
  const n = q.toLowerCase().trim();
  const p = identityFor(athleteId);
  return [athleteId, p.alias, p.label, p.preferredName ?? "", p.displayName ?? ""].some((v) =>
    v.toLowerCase().includes(n),
  );
}
