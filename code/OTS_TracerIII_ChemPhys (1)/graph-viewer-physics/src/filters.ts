import { CANONICAL_EDGE_TYPES, edgeTypeCounts, maxEdgesForType } from "./edgeTypes";
import type { IR } from "./types";

const STORAGE_KEY = "tracer_graph_viewer_filters_v2";

export type NodeKindFilter = {
  equation: boolean;
  parameter: boolean;
  // ── Constraint graph node kinds (from constraint_graph_ir.json) ──────────
  edge_case: boolean;
  threshold: boolean;
  overlay: boolean;
  branch_condition: boolean;
  term_distinction: boolean;   // never_stated
  cross_procedure: boolean;    // never_stated
  standard_rule: boolean;      // regulatory scaffold
  regulatory_body: boolean;    // regulatory scaffold
  jurisdiction: boolean;       // regulatory scaffold
};

export type GraphFilterState = {
  edgeTypes: Record<string, boolean>;
  nodeKinds: NodeKindFilter;
};

const DEFAULT_ON: ReadonlySet<string> = new Set(["FEEDS_INTO", "SHARED_INPUT"]);

/**
 * Load persisted filter state or build a default (FEEDS_INTO + SHARED_INPUT on;
 * both node kinds on). Missing edge types from the IR are back-filled as off.
 */
export function loadFilterState(ir: IR): GraphFilterState {
  const counts = edgeTypeCounts(ir);
  const allTypes = new Set<string>([
    ...CANONICAL_EDGE_TYPES,
    ...counts.keys(),
  ]);

  let stored: Partial<GraphFilterState> | null = null;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) stored = JSON.parse(raw) as Partial<GraphFilterState>;
  } catch {
    /* corrupt or missing — fall through to defaults */
  }

  const edgeTypes: Record<string, boolean> = {};
  for (const t of allTypes) {
    edgeTypes[t] = stored?.edgeTypes?.[t] ?? DEFAULT_ON.has(t);
  }

  const nodeKinds: NodeKindFilter = {
    equation:         stored?.nodeKinds?.equation ?? true,
    parameter:        stored?.nodeKinds?.parameter ?? true,
    // Constraint kinds default OFF (large counts); regulatory scaffold defaults ON (small, important)
    edge_case:        stored?.nodeKinds?.edge_case ?? false,
    threshold:        stored?.nodeKinds?.threshold ?? false,
    overlay:          stored?.nodeKinds?.overlay ?? false,
    branch_condition: stored?.nodeKinds?.branch_condition ?? false,
    term_distinction: stored?.nodeKinds?.term_distinction ?? false,
    cross_procedure:  stored?.nodeKinds?.cross_procedure ?? false,
    standard_rule:    stored?.nodeKinds?.standard_rule ?? true,
    regulatory_body:  stored?.nodeKinds?.regulatory_body ?? true,
    jurisdiction:     stored?.nodeKinds?.jurisdiction ?? true,
  };

  return { edgeTypes, nodeKinds };
}

export function saveFilterState(state: GraphFilterState): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    /* quota exceeded or private browsing — silently drop */
  }
}

/** Set of edge type strings whose checkbox is checked. */
export function selectedEdgeTypes(state: GraphFilterState): Set<string> {
  const s = new Set<string>();
  for (const [k, v] of Object.entries(state.edgeTypes)) {
    if (v) s.add(k);
  }
  return s;
}

/**
 * Scale per-type sampling cap when multiple types are overlaid so the
 * simulation stays responsive.
 */
export function cappedMaxForType(
  edgeType: string,
  totalRaw: number,
  selectedTypeCount: number,
): number {
  const base = maxEdgesForType(edgeType, totalRaw);
  if (selectedTypeCount <= 1) return base;
  const scale = Math.max(1, Math.floor(12 / selectedTypeCount));
  return Math.max(50, Math.min(base, Math.floor((base * scale) / 4)));
}

// ── UI mount helpers ────────────────────────────────────────────────────────

/** Render one checkbox per edge type (with count badge) into `container`. */
export function mountEdgeTypeFilters(
  container: HTMLElement,
  ir: IR,
  state: GraphFilterState,
  onChange: (s: GraphFilterState) => void,
): void {
  container.innerHTML = "";
  const counts = edgeTypeCounts(ir);
  const allTypes: string[] = [
    ...CANONICAL_EDGE_TYPES,
    ...[...counts.keys()]
      .filter((t) => !(CANONICAL_EDGE_TYPES as readonly string[]).includes(t))
      .sort(),
  ];

  for (const t of allTypes) {
    const count = counts.get(t) ?? 0;
    const row = document.createElement("label");
    row.className = "checkbox-row";

    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = !!state.edgeTypes[t];
    cb.addEventListener("change", () => {
      state.edgeTypes[t] = cb.checked;
      saveFilterState(state);
      onChange(state);
    });

    const span = document.createElement("span");
    span.textContent = `${t} (${count})`;

    row.appendChild(cb);
    row.appendChild(span);
    container.appendChild(row);
  }
}

/** Render node-kind checkboxes into `container`, grouped by category. */
export function mountNodeKindFilters(
  container: HTMLElement,
  state: GraphFilterState,
  onChange: (s: GraphFilterState) => void,
): void {
  container.innerHTML = "";

  type Entry = [keyof NodeKindFilter, string];
  const sections: [string, Entry[]][] = [
    [
      "Physics IR",
      [
        ["equation",  "Equations (3,127)"],
        ["parameter", "Parameters"],
      ],
    ],
    [
      "Constraint nodes",
      [
        ["edge_case",        "Edge cases (3,426)"],
        ["threshold",        "Thresholds (2,179)"],
        ["overlay",          "Overlays (1,236)"],
        ["branch_condition", "Branches (185)"],
        ["term_distinction", "Term distinctions (231) ◌"],
        ["cross_procedure",  "Cross-procedure (169) ◌"],
      ],
    ],
    [
      "Regulatory scaffold",
      [
        ["standard_rule",   "Standard rules (15) ★"],
        ["regulatory_body", "Regulatory bodies (14) ★"],
        ["jurisdiction",    "Jurisdictions (3) ★"],
      ],
    ],
  ];

  for (const [sectionLabel, pairs] of sections) {
    const hdr = document.createElement("p");
    hdr.className = "filter-section-hdr";
    hdr.textContent = sectionLabel;
    container.appendChild(hdr);

    for (const [key, label] of pairs) {
      const row = document.createElement("label");
      row.className = "checkbox-row";

      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = state.nodeKinds[key];
      cb.addEventListener("change", () => {
        state.nodeKinds[key] = cb.checked;
        saveFilterState(state);
        onChange(state);
      });

      const span = document.createElement("span");
      span.textContent = label;

      row.appendChild(cb);
      row.appendChild(span);
      container.appendChild(row);
    }
  }
}

/** Render preset buttons: "Edges: all", "Edges: clear", "Preset: feeds". */
export function mountFilterPresetBar(
  host: HTMLElement,
  ir: IR,
  state: GraphFilterState,
  remountEdges: () => void,
  onChange: (s: GraphFilterState) => void,
): void {
  host.innerHTML = "";
  host.className = "filter-actions";

  const presets: [string, () => void][] = [
    [
      "Edges: all",
      () => {
        for (const k of Object.keys(state.edgeTypes)) state.edgeTypes[k] = true;
      },
    ],
    [
      "Edges: clear",
      () => {
        for (const k of Object.keys(state.edgeTypes)) state.edgeTypes[k] = false;
      },
    ],
    [
      "Preset: feeds",
      () => {
        for (const k of Object.keys(state.edgeTypes))
          state.edgeTypes[k] = DEFAULT_ON.has(k);
      },
    ],
  ];

  for (const [label, apply] of presets) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn-sec btn-tiny";
    btn.textContent = label;
    btn.addEventListener("click", () => {
      apply();
      saveFilterState(state);
      remountEdges();
      onChange(state);
    });
    host.appendChild(btn);
  }
}
