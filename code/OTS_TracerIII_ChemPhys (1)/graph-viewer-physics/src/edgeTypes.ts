import type { IR } from "./types";

/**
 * Constraint-graph edge vocabulary (TRACER KB / docs/slice-algorithms.json).
 * Physics IR emits FEEDS_INTO, SHARED_INPUT, USES_PARAMETER, PROBLEM_GROUP; others appear when the exporter grows.
 */
export const CANONICAL_EDGE_TYPES = [
  // ── Physics IR edges (equation–to–equation) ───────────────────────────────
  "FEEDS_INTO",
  "SHARED_INPUT",
  "USES_PARAMETER",
  "DEPENDENCY",
  "CONSISTENCY",
  "ENABLES",
  "REQUIRES",
  "CONFLICTS",
  "OVERRIDES",
  "TEMPORAL_BEFORE",
  "PROCEDURE_CONTAINS",
  "EQUATION_CONTAINS",
  "BLOCK_IMPLEMENTS",
  // ── Constraint graph / regulatory scaffold edges ──────────────────────────
  "ISSUES",
  "ENFORCES",
  "GOVERNS",
  "APPLIES_IN",
  "OPERATES_IN",
  "DERIVED_FROM",
  "CONFLICTS_WITH",
  "SUPPLEMENTS",
  "SUPERSEDES",
  "COMPLEMENTS",
] as const;

const CANONICAL_SET = new Set<string>(CANONICAL_EDGE_TYPES);

/** Reservoir sample cap: dense SHARED_INPUT needs a lower cap for interactive layout. */
export function maxEdgesForType(edgeType: string, totalRaw: number): number {
  if (totalRaw <= 0) return 4000;
  if (edgeType === "SHARED_INPUT")    return Math.min(1200, totalRaw);
  if (edgeType === "USES_PARAMETER")  return Math.min(2500, totalRaw);
  if (edgeType === "FEEDS_INTO")      return Math.min(4000, totalRaw);
  if (edgeType === "EQUATION_CONTAINS") return Math.min(800, totalRaw);
  if (edgeType === "REQUIRES")        return Math.min(800, totalRaw);
  if (edgeType === "ENABLES")         return Math.min(600, totalRaw);
  if (edgeType === "CONSISTENCY")     return Math.min(2000, totalRaw);
  return Math.min(4000, totalRaw);
}

export function edgeTypeCounts(ir: IR): Map<string, number> {
  const m = new Map<string, number>();
  for (const e of ir.edges) {
    const t = e.edge_type;
    m.set(t, (m.get(t) ?? 0) + 1);
  }
  return m;
}

/** Fills the &lt;select&gt; with all canonical types (counts from IR) plus any extra types found in IR. */
export function populateEdgeTypeSelect(sel: HTMLSelectElement, ir: IR): void {
  const counts = edgeTypeCounts(ir);
  sel.replaceChildren();

  const addOption = (type: string, count: number) => {
    const opt = document.createElement("option");
    opt.value = type;
    opt.textContent = count > 0 ? `${type} (${count})` : `${type} (0)`;
    sel.appendChild(opt);
  };

  for (const t of CANONICAL_EDGE_TYPES) {
    addOption(t, counts.get(t) ?? 0);
  }

  const extras = [...counts.keys()].filter((t) => !CANONICAL_SET.has(t)).sort();
  for (const t of extras) {
    addOption(t, counts.get(t) ?? 0);
  }

  const preferred = "FEEDS_INTO";
  if ([...sel.options].some((o) => o.value === preferred)) {
    sel.value = preferred;
  }
}
