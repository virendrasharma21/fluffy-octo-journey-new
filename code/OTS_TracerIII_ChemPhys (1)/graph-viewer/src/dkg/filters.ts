// DKG filter panel — 12 controls per dkg-viewer-ui.md §5.
import type { AnyNode, Edge, EdgeType, Snapshot, VariableNode } from "./snapshot";

export type MetricName =
  | "pagerank"
  | "katz"
  | "betweenness"
  | "eigenvector"
  | "harmonic"
  | "k_core"
  | "d_c_score"
  | "decomposition_depth"
  | "appears_in_count"
  | "confusable_count";

export type ProvenanceHealthFilter = "all" | "verified" | "inconsistent" | "unpopulated";

export type DkgFilterState = {
  domains: Set<string>;
  subDomains: Set<string>;
  difficultyTiers: Set<number>;
  nodeTypes: Set<string>;
  variableTypes: Set<"atomic" | "composite" | "intermediate">;
  modelMemberships: Set<string>;
  modelClusters: Set<string>;
  topNMetric: MetricName | null;
  topN: number;
  showConfusableEdges: boolean;
  showDecompositionEdges: boolean;
  showFeedsIntoEdges: boolean;
  provenanceHealth: ProvenanceHealthFilter;
};

export function defaultFilterState(): DkgFilterState {
  return {
    domains: new Set(),
    subDomains: new Set(),
    difficultyTiers: new Set(),
    nodeTypes: new Set(),
    variableTypes: new Set(),
    modelMemberships: new Set(),
    modelClusters: new Set(),
    topNMetric: null,
    topN: 50,
    showConfusableEdges: true,
    showDecompositionEdges: true,
    showFeedsIntoEdges: true,
    provenanceHealth: "all",
  };
}

// ---------------------------------------------------------------------------
// URL hash serialization
// ---------------------------------------------------------------------------

export function serializeFilterState(state: DkgFilterState): string {
  const obj: Record<string, unknown> = {
    d: [...state.domains],
    sd: [...state.subDomains],
    dt: [...state.difficultyTiers],
    nt: [...state.nodeTypes],
    vt: [...state.variableTypes],
    mm: [...state.modelMemberships],
    mc: [...state.modelClusters],
    tm: state.topNMetric,
    tn: state.topN,
    ce: state.showConfusableEdges,
    de: state.showDecompositionEdges,
    fe: state.showFeedsIntoEdges,
    ph: state.provenanceHealth,
  };
  return encodeURIComponent(JSON.stringify(obj));
}

export function deserializeFilterState(hash: string): DkgFilterState {
  const state = defaultFilterState();
  if (!hash) return state;
  try {
    const obj = JSON.parse(decodeURIComponent(hash)) as Record<string, unknown>;
    if (Array.isArray(obj.d)) state.domains = new Set(obj.d as string[]);
    if (Array.isArray(obj.sd)) state.subDomains = new Set(obj.sd as string[]);
    if (Array.isArray(obj.dt)) state.difficultyTiers = new Set(obj.dt as number[]);
    if (Array.isArray(obj.nt)) state.nodeTypes = new Set(obj.nt as string[]);
    if (Array.isArray(obj.vt))
      state.variableTypes = new Set(obj.vt as ("atomic" | "composite" | "intermediate")[]);
    if (Array.isArray(obj.mm)) state.modelMemberships = new Set(obj.mm as string[]);
    if (Array.isArray(obj.mc)) state.modelClusters = new Set(obj.mc as string[]);
    if (typeof obj.tm === "string") state.topNMetric = obj.tm as MetricName;
    if (typeof obj.tn === "number") state.topN = obj.tn;
    if (typeof obj.ce === "boolean") state.showConfusableEdges = obj.ce;
    if (typeof obj.de === "boolean") state.showDecompositionEdges = obj.de;
    if (typeof obj.fe === "boolean") state.showFeedsIntoEdges = obj.fe;
    if (typeof obj.ph === "string") state.provenanceHealth = obj.ph as ProvenanceHealthFilter;
  } catch {
    /* ignore */
  }
  return state;
}

// ---------------------------------------------------------------------------
// Filter application
// ---------------------------------------------------------------------------

export type FilterResult = {
  visibleNodeIds: Set<string>;
  visibleEdgeIds: Set<string>;
};

export function applyFilters(snap: Snapshot, state: DkgFilterState): FilterResult {
  const allNodes = collectAllNodes(snap);
  const visibleNodeIds = new Set<string>();

  for (const n of allNodes) {
    if (!nodePassesFilters(n, state)) continue;
    visibleNodeIds.add(n.node_id);
  }

  // Top-N by metric
  if (state.topNMetric) {
    const metric = state.topNMetric;
    const scores: [string, number][] = [];
    for (const id of visibleNodeIds) {
      const score = getMetricFor(snap, id, metric);
      if (score !== null) scores.push([id, score]);
    }
    scores.sort((a, b) => b[1] - a[1]);
    const top = new Set(scores.slice(0, state.topN).map((x) => x[0]));
    visibleNodeIds.clear();
    for (const id of top) visibleNodeIds.add(id);
  }

  const visibleEdgeIds = new Set<string>();
  for (const e of snap.edges ?? []) {
    if (!visibleNodeIds.has(e.from) || !visibleNodeIds.has(e.to)) continue;
    if (!edgePassesFilters(e, state)) continue;
    visibleEdgeIds.add(e.edge_id);
  }
  return { visibleNodeIds, visibleEdgeIds };
}

function collectAllNodes(snap: Snapshot): AnyNode[] {
  const out: AnyNode[] = [];
  for (const n of snap.variables ?? []) out.push(n);
  for (const n of snap.equations ?? []) out.push(n);
  for (const n of snap.models ?? []) out.push(n);
  for (const n of snap.model_clusters ?? []) out.push(n);
  for (const n of snap.domains ?? []) out.push(n);
  for (const n of snap.conventions ?? []) out.push(n);
  for (const n of snap.document_schemas ?? []) out.push(n);
  for (const n of snap.regulatory_rules ?? []) out.push(n);
  for (const n of snap.regulatory_bodies ?? []) out.push(n);
  for (const n of snap.jurisdictions ?? []) out.push(n);
  return out;
}

function nodePassesFilters(node: AnyNode, state: DkgFilterState): boolean {
  if (state.nodeTypes.size > 0 && !state.nodeTypes.has(node.node_type)) return false;

  const domains = (node as { domain?: string[] }).domain ?? [];
  if (state.domains.size > 0 && !domains.some((d) => state.domains.has(d))) return false;

  const sd = (node as { sub_domain?: string | null }).sub_domain;
  if (state.subDomains.size > 0 && (!sd || !state.subDomains.has(sd))) return false;

  const tier = (node as { difficulty_tier?: number | null }).difficulty_tier;
  if (state.difficultyTiers.size > 0 && (tier == null || !state.difficultyTiers.has(tier)))
    return false;

  if (node.node_type === "var") {
    const v = node as VariableNode;
    if (state.variableTypes.size > 0 && !state.variableTypes.has(v.variable_type)) return false;
  }

  if (state.modelMemberships.size > 0) {
    const m = (node as { model_memberships?: { model_id: string }[] }).model_memberships ?? [];
    if (!m.some((mm) => state.modelMemberships.has(mm.model_id))) return false;
  }

  if (state.modelClusters.size > 0) {
    if (node.node_type === "mod") {
      const clusters = (node as { member_of_clusters?: string[] }).member_of_clusters ?? [];
      if (!clusters.some((c) => state.modelClusters.has(c))) return false;
    } else if (node.node_type !== "modcluster") {
      return false;
    } else if (!state.modelClusters.has(node.node_id)) {
      return false;
    }
  }

  if (state.provenanceHealth !== "all") {
    const prov = (node as { provenance?: { status?: string } | null }).provenance ?? null;
    const status = prov?.status ?? "unpopulated";
    if (state.provenanceHealth === "verified" && status !== "verified") return false;
    if (state.provenanceHealth === "inconsistent" && status !== "inconsistent") return false;
    if (state.provenanceHealth === "unpopulated" && status !== "unpopulated") return false;
  }
  return true;
}

function edgePassesFilters(edge: Edge, state: DkgFilterState): boolean {
  const t: EdgeType = edge.edge_type;
  if (!state.showConfusableEdges && t === "CONFUSABLE_WITH") return false;
  if (!state.showDecompositionEdges && t === "DECOMPOSES_INTO") return false;
  if (!state.showFeedsIntoEdges && t === "FEEDS_INTO") return false;
  return true;
}

function getMetricFor(snap: Snapshot, nodeId: string, metric: MetricName): number | null {
  const a = snap.analytics;
  if (!a) return null;
  switch (metric) {
    case "pagerank":
      return a.pagerank?.[nodeId] ?? null;
    case "katz":
      return a.katz?.[nodeId] ?? null;
    case "betweenness":
      return a.betweenness?.[nodeId] ?? null;
    case "eigenvector":
      return a.eigenvector?.[nodeId] ?? null;
    case "harmonic":
      return a.harmonic?.[nodeId] ?? null;
    case "k_core":
      return a.k_core?.[nodeId] ?? null;
    case "d_c_score": {
      const eq = snap.equations?.find((e) => e.node_id === nodeId);
      return eq?.d_c_score ?? null;
    }
    case "decomposition_depth": {
      const v = snap.variables?.find((x) => x.node_id === nodeId);
      return v?.decomposition_depth ?? null;
    }
    case "appears_in_count": {
      const v = snap.variables?.find((x) => x.node_id === nodeId);
      return v?.appears_in_count ?? null;
    }
    case "confusable_count": {
      const v = snap.variables?.find((x) => x.node_id === nodeId);
      return v?.confusable_count ?? null;
    }
  }
  return null;
}

// ---------------------------------------------------------------------------
// Mount filter DOM
// ---------------------------------------------------------------------------

export function mountFilterPanel(
  container: HTMLElement,
  snap: Snapshot,
  state: DkgFilterState,
  onChange: () => void,
): void {
  container.innerHTML = "";
  container.classList.add("dkg-filters");

  const domains = collectUnique(snap, (n) => (n as { domain?: string[] }).domain ?? []);
  const subDomains = collectUnique(snap, (n) => {
    const sd = (n as { sub_domain?: string | null }).sub_domain;
    return sd ? [sd] : [];
  });
  const nodeTypes = collectUnique(snap, (n) => [n.node_type]);
  const modelMemberships = collectUnique(
    snap,
    (n) => ((n as { model_memberships?: { model_id: string }[] }).model_memberships ?? []).map((m) => m.model_id),
  );
  const modelClusters = (snap.model_clusters ?? []).map((c) => c.node_id);

  container.appendChild(
    makeMultiSelect("Domain", domains, state.domains, (s) => {
      state.domains = s;
      onChange();
    }),
  );
  container.appendChild(
    makeMultiSelect("Sub-domain", subDomains, state.subDomains, (s) => {
      state.subDomains = s;
      onChange();
    }),
  );
  container.appendChild(
    makeCheckboxGroup(
      "Difficulty tier",
      [1, 2, 3, 4, 5].map((n) => ({ label: String(n), value: n })),
      state.difficultyTiers,
      (s) => {
        state.difficultyTiers = s as Set<number>;
        onChange();
      },
    ),
  );
  container.appendChild(
    makeCheckboxGroup(
      "Node type",
      nodeTypes.map((v) => ({ label: v, value: v })),
      state.nodeTypes,
      (s) => {
        state.nodeTypes = s as Set<string>;
        onChange();
      },
    ),
  );
  container.appendChild(
    makeCheckboxGroup(
      "Variable type",
      [
        { label: "atomic", value: "atomic" },
        { label: "composite", value: "composite" },
        { label: "intermediate", value: "intermediate" },
      ],
      state.variableTypes,
      (s) => {
        state.variableTypes = s as Set<"atomic" | "composite" | "intermediate">;
        onChange();
      },
    ),
  );
  container.appendChild(
    makeMultiSelect("Model membership", modelMemberships, state.modelMemberships, (s) => {
      state.modelMemberships = s;
      onChange();
    }),
  );
  container.appendChild(
    makeMultiSelect("Model cluster", modelClusters, state.modelClusters, (s) => {
      state.modelClusters = s;
      onChange();
    }),
  );

  container.appendChild(makeTopNControl(state, onChange));

  container.appendChild(
    makeToggle("Show CONFUSABLE_WITH edges", state.showConfusableEdges, (v) => {
      state.showConfusableEdges = v;
      onChange();
    }),
  );
  container.appendChild(
    makeToggle("Show DECOMPOSES_INTO edges", state.showDecompositionEdges, (v) => {
      state.showDecompositionEdges = v;
      onChange();
    }),
  );
  container.appendChild(
    makeToggle("Show FEEDS_INTO edges", state.showFeedsIntoEdges, (v) => {
      state.showFeedsIntoEdges = v;
      onChange();
    }),
  );

  container.appendChild(
    makeSelect(
      "Provenance health",
      [
        { label: "All", value: "all" },
        { label: "Verified only", value: "verified" },
        { label: "Inconsistent only", value: "inconsistent" },
        { label: "Unpopulated only", value: "unpopulated" },
      ],
      state.provenanceHealth,
      (v) => {
        state.provenanceHealth = v as ProvenanceHealthFilter;
        onChange();
      },
    ),
  );
}

function collectUnique(snap: Snapshot, getter: (n: AnyNode) => string[]): string[] {
  const set = new Set<string>();
  for (const n of collectAllNodes(snap)) for (const v of getter(n)) if (v) set.add(v);
  return [...set].sort();
}

function sectionEl(title: string): HTMLElement {
  const sec = document.createElement("div");
  sec.className = "dkg-filter-section";
  const h = document.createElement("label");
  h.className = "dkg-filter-label";
  h.textContent = title;
  sec.appendChild(h);
  return sec;
}

function makeMultiSelect(
  title: string,
  options: string[],
  selected: Set<string>,
  onChange: (s: Set<string>) => void,
): HTMLElement {
  const sec = sectionEl(title);
  const scroll = document.createElement("div");
  scroll.className = "dkg-filter-scroll";
  for (const opt of options) {
    const row = document.createElement("label");
    row.className = "dkg-filter-row";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = selected.has(opt);
    cb.addEventListener("change", () => {
      if (cb.checked) selected.add(opt);
      else selected.delete(opt);
      onChange(selected);
    });
    row.appendChild(cb);
    const span = document.createElement("span");
    span.textContent = opt;
    row.appendChild(span);
    scroll.appendChild(row);
  }
  if (options.length === 0) {
    const empty = document.createElement("span");
    empty.className = "dkg-filter-empty";
    empty.textContent = "(none)";
    scroll.appendChild(empty);
  }
  sec.appendChild(scroll);
  return sec;
}

function makeCheckboxGroup<T extends string | number>(
  title: string,
  options: { label: string; value: T }[],
  selected: Set<T>,
  onChange: (s: Set<T>) => void,
): HTMLElement {
  const sec = sectionEl(title);
  const row = document.createElement("div");
  row.className = "dkg-filter-chiprow";
  for (const opt of options) {
    const lbl = document.createElement("label");
    lbl.className = "dkg-filter-chip";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = selected.has(opt.value);
    cb.addEventListener("change", () => {
      if (cb.checked) selected.add(opt.value);
      else selected.delete(opt.value);
      onChange(selected);
    });
    lbl.appendChild(cb);
    const span = document.createElement("span");
    span.textContent = opt.label;
    lbl.appendChild(span);
    row.appendChild(lbl);
  }
  sec.appendChild(row);
  return sec;
}

function makeToggle(
  title: string,
  initial: boolean,
  onChange: (v: boolean) => void,
): HTMLElement {
  const sec = document.createElement("label");
  sec.className = "dkg-filter-toggle";
  const cb = document.createElement("input");
  cb.type = "checkbox";
  cb.checked = initial;
  cb.addEventListener("change", () => onChange(cb.checked));
  sec.appendChild(cb);
  const span = document.createElement("span");
  span.textContent = title;
  sec.appendChild(span);
  return sec;
}

function makeSelect(
  title: string,
  options: { label: string; value: string }[],
  initial: string,
  onChange: (v: string) => void,
): HTMLElement {
  const sec = sectionEl(title);
  const sel = document.createElement("select");
  sel.className = "dkg-filter-select";
  for (const opt of options) {
    const o = document.createElement("option");
    o.value = opt.value;
    o.textContent = opt.label;
    if (opt.value === initial) o.selected = true;
    sel.appendChild(o);
  }
  sel.addEventListener("change", () => onChange(sel.value));
  sec.appendChild(sel);
  return sec;
}

function makeTopNControl(state: DkgFilterState, onChange: () => void): HTMLElement {
  const sec = sectionEl("Top N by metric");
  const row = document.createElement("div");
  row.className = "dkg-filter-row";
  const sel = document.createElement("select");
  sel.className = "dkg-filter-select";
  const none = document.createElement("option");
  none.value = "";
  none.textContent = "— off —";
  sel.appendChild(none);
  const metrics: MetricName[] = [
    "pagerank",
    "katz",
    "betweenness",
    "eigenvector",
    "harmonic",
    "k_core",
    "d_c_score",
    "decomposition_depth",
    "appears_in_count",
    "confusable_count",
  ];
  for (const m of metrics) {
    const o = document.createElement("option");
    o.value = m;
    o.textContent = m;
    if (state.topNMetric === m) o.selected = true;
    sel.appendChild(o);
  }
  sel.addEventListener("change", () => {
    state.topNMetric = sel.value === "" ? null : (sel.value as MetricName);
    onChange();
  });
  const nInput = document.createElement("input");
  nInput.type = "number";
  nInput.min = "1";
  nInput.max = "1000";
  nInput.value = String(state.topN);
  nInput.className = "dkg-filter-num";
  nInput.addEventListener("change", () => {
    const n = Number(nInput.value);
    if (!Number.isNaN(n) && n > 0) {
      state.topN = n;
      onChange();
    }
  });
  row.appendChild(sel);
  row.appendChild(nInput);
  sec.appendChild(row);
  return sec;
}
