import { forceCenter, forceCollide, forceLink, forceManyBody, forceSimulation } from "d3-force";
import { select, type Selection } from "d3-selection";

import { formatStackedCombinedReport } from "./combine";
import {
  loadFilterState,
  selectedEdgeTypes,
  mountEdgeTypeFilters,
  mountNodeKindFilters,
  mountFilterPresetBar,
  cappedMaxForType,
  type GraphFilterState,
} from "./filters";
import { algorithmLabels, scoresFor, topNByScore, type HighlightAlgorithmId } from "./highlight";
import type {
  Analyzed,
  ConstraintGraphIR,
  ConstraintNodeIR,
  EquationIR,
  ImplicitConstraintItem,
  IR,
  VariableBindingIR,
  VariableGraphIR,
  VariableNodeIR,
} from "./types";

type SimNodeKind =
  | "equation"
  | "parameter"
  | "variable_canonical"
  | "edge_case"
  | "threshold"
  | "overlay"
  | "branch_condition"
  | "term_distinction"
  | "cross_procedure"
  | "standard_rule"
  | "regulatory_body"
  | "jurisdiction";

/** Per-node-kind visual properties. */
const CONSTRAINT_NODE_COLORS: Partial<Record<SimNodeKind, string>> = {
  variable_canonical: "#d946ef", // fuchsia — canonical variable (Python export)
  edge_case:        "#f97316",  // orange
  threshold:        "#fbbf24",  // amber
  overlay:          "#a78bfa",  // purple
  branch_condition: "#4ade80",  // green
  term_distinction: "#60a5fa",  // light-blue (never_stated)
  cross_procedure:  "#22d3ee",  // cyan (never_stated)
  standard_rule:    "#6366f1",  // indigo
  regulatory_body:  "#f43f5e",  // rose
  jurisdiction:     "#10b981",  // emerald
};

const CONSTRAINT_NODE_RADII: Partial<Record<SimNodeKind, number>> = {
  variable_canonical: 3.4,
  edge_case:        2.5,
  threshold:        2.8,
  overlay:          2.5,
  branch_condition: 2.8,
  term_distinction: 2.5,
  cross_procedure:  2.8,
  standard_rule:    7.0,
  regulatory_body:  7.5,
  jurisdiction:     6.0,
};

type SimNode = {
  id: string;
  kind: SimNodeKind;
  func_name: string;
  domain: string;
  param_key?: string;
  equation_id?: string;
  x?: number;
  y?: number;
  vx?: number;
  vy?: number;
  fx?: number | null;
  fy?: number | null;
  pr: number;
  /** Raw constraint node payload, present for all non-equation/parameter nodes. */
  constraintNode?: ConstraintNodeIR;
  /** Canonical variable payload (`tracer_kb_variable_graph.json`). */
  variablePayload?: VariableNodeIR;
};

function parameterNodes(ir: IR): VariableBindingIR[] {
  return ir.parameter_nodes ?? ir.variables ?? [];
}

function parameterById(ir: IR): Map<string, VariableBindingIR> {
  const m = new Map<string, VariableBindingIR>();
  for (const p of parameterNodes(ir)) m.set(p.id, p);
  return m;
}

function highlightKey(n: SimNode, idMap: Map<string, EquationIR>): string {
  if (n.kind === "equation") return n.func_name;
  if (n.kind === "variable_canonical") return "";
  const eq = n.equation_id ? idMap.get(n.equation_id) : undefined;
  return eq?.func_name ?? "";
}

function nodeLabel(d: SimNode): string {
  if (d.kind === "variable_canonical") {
    const s = d.func_name || d.id.replace(/^var:/, "");
    return s.length > 28 ? `${s.slice(0, 26)}…` : s;
  }
  if (d.kind === "parameter") {
    const k = d.param_key ?? "";
    if (k.length > 24) return `${k.slice(0, 22)}…`;
    return k || (d.id.split("::param:").pop() ?? d.id);
  }
  // High-count constraint nodes: suppress labels (too many to be legible)
  if (
    d.kind === "edge_case" ||
    d.kind === "threshold" ||
    d.kind === "overlay" ||
    d.kind === "branch_condition" ||
    d.kind === "term_distinction" ||
    d.kind === "cross_procedure"
  ) {
    return "";
  }
  // Regulatory scaffold: show full name
  if (d.kind === "standard_rule") {
    const n = d.constraintNode;
    const name = n?.rule_identifier ?? n?.rule_name ?? d.func_name;
    return name.length > 20 ? `${name.slice(0, 18)}…` : name;
  }
  if (d.kind === "regulatory_body") {
    const n = d.constraintNode;
    return n?.name ?? d.func_name;
  }
  if (d.kind === "jurisdiction") {
    const n = d.constraintNode;
    return n?.name ?? n?.geographic_scope ?? d.func_name;
  }
  return d.func_name;
}

type LinkGeom = {
  d: string;
  gx1: number;
  gy1: number;
  gx2: number;
  gy2: number;
};

type SimLink = { source: SimNode; target: SimNode; _geom?: LinkGeom };

let copyPy = "";
let copyJl = "";

/**
 * Strip the auto-generated Julia docstring preamble ("\"\"\"…\"\"\"") from the
 * display string.  The preamble is metadata, not runnable code; leaving it
 * visible is confusing.  We keep it in `copyJl` so that copied code still
 * carries the docstring.
 *
 * Matches anything up to (and including) the first `\nfunction ` token.
 */
function juliaDisplayCode(raw: string): string {
  if (!raw) return "";
  // All emitted julia_references follow the pattern  """…"""\nfunction …\n
  // so we just drop everything before the `function` keyword.
  const idx = raw.indexOf("\nfunction ");
  return idx !== -1 ? raw.slice(idx + 1) : raw;
}
let lastSelectedFuncName: string | null = null;

async function loadJSON<T>(url: string): Promise<T> {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.json() as Promise<T>;
}

function byId(ir: IR): Map<string, EquationIR> {
  const m = new Map<string, EquationIR>();
  for (const e of ir.equations) m.set(e.id, e);
  return m;
}

/** Maps CG node_type string → SimNodeKind for non-PROCEDURE_STEP nodes. */
const CG_TYPE_TO_KIND: Partial<Record<string, SimNodeKind>> = {
  EDGE_CASE:        "edge_case",
  THRESHOLD:        "threshold",
  OVERLAY:          "overlay",
  BRANCH_CONDITION: "branch_condition",
  TERM_DISTINCTION: "term_distinction",
  CROSS_PROCEDURE:  "cross_procedure",
  STANDARD_RULE:    "standard_rule",
  REGULATORY_BODY:  "regulatory_body",
  JURISDICTION:     "jurisdiction",
};

function buildGraphMulti(
  ir: IR,
  analyzed: Analyzed | null,
  activeEdgeTypes: Set<string>,
  nodeKinds: import("./filters").NodeKindFilter,
  cg: ConstraintGraphIR | null,
): { nodes: SimNode[]; links: SimLink[]; sampledCount: number; cgNodesAdded: number } {
  const pr = analyzed?.pagerank ?? {};
  const pnodes = parameterNodes(ir);
  const pById = new Map(pnodes.map((p) => [p.id, p]));
  const nodes = new Map<string, SimNode>();

  if (nodeKinds.equation) {
    for (const e of ir.equations) {
      nodes.set(e.id, {
        id: e.id,
        kind: "equation",
        func_name: e.func_name,
        domain: e.domain || "—",
        pr: pr[e.func_name] ?? 0,
      });
    }
  }

  const allSampled: typeof ir.edges = [];
  const typeCount = activeEdgeTypes.size;
  for (const edgeType of activeEdgeTypes) {
    const raw = ir.edges.filter((x) => x.edge_type === edgeType);
    const totalRaw = raw.length;
    const cap = cappedMaxForType(edgeType, totalRaw, typeCount);
    const sampled = totalRaw > cap ? reservoirSample(raw, cap) : raw;
    allSampled.push(...sampled);
  }

  if (nodeKinds.parameter && activeEdgeTypes.has("USES_PARAMETER")) {
    for (const e of allSampled) {
      if (e.edge_type === "USES_PARAMETER" && !nodes.has(e.to)) {
        const p = pById.get(e.to);
        if (p) {
          nodes.set(p.id, {
            id: p.id,
            kind: "parameter",
            func_name: "",
            domain: "parameter",
            pr: 0,
            param_key: p.param_key,
            equation_id: p.equation_id,
          });
        }
      }
    }
  }

  const links: SimLink[] = [];
  for (const e of allSampled) {
    const a = nodes.get(e.from);
    const b = nodes.get(e.to);
    if (a && b) links.push({ source: a, target: b });
  }

  // ── Inject constraint graph nodes + edges ─────────────────────────────────
  let cgNodesAdded = 0;

  if (cg) {
    // Build: func_name → IR equation ID  (for resolving CG PROCEDURE_STEP → IR node)
    const funcToIrId = new Map<string, string>(ir.equations.map((e) => [e.func_name, e.id]));

    // Build: CG node ID → resolved node ID used in `nodes` map
    const cgIdResolved = new Map<string, string>();
    for (const n of cg.nodes) {
      if (n.node_type === "PROCEDURE_STEP" && n.func_name) {
        const irId = funcToIrId.get(n.func_name);
        if (irId) cgIdResolved.set(n.id, irId);
      }
    }

    // Inject enabled non-PROCEDURE_STEP constraint nodes
    const NK = nodeKinds as Record<string, boolean>;
    for (const n of cg.nodes) {
      if (n.node_type === "PROCEDURE_STEP") continue;
      const kind = CG_TYPE_TO_KIND[n.node_type];
      if (!kind || !NK[kind]) continue;

      // Derive a human-readable label from whichever field is populated
      const label =
        n.rule_name ?? n.name ?? n.param_key ?? n.func_name ?? n.node_type;

      nodes.set(n.id, {
        id: n.id,
        kind,
        func_name: label,
        domain: n.domain ?? n.node_type.toLowerCase(),
        pr: 0,
        constraintNode: n,
      });
      cgIdResolved.set(n.id, n.id);
      cgNodesAdded++;
    }

    // Add CG edges where at least one endpoint is a non-equation constraint node
    // (PROCEDURE_STEP↔PROCEDURE_STEP edges already come from IR allSampled)
    for (const e of cg.edges) {
      if (!activeEdgeTypes.has(e.edge_type)) continue;
      const fromId = cgIdResolved.get(e.from);
      const toId   = cgIdResolved.get(e.to);
      if (!fromId || !toId) continue;
      const a = nodes.get(fromId);
      const b = nodes.get(toId);
      if (!a || !b) continue;
      // Skip pure procedure↔procedure links — those come from IR
      if (a.kind === "equation" && b.kind === "equation") continue;
      links.push({ source: a, target: b });
    }
  }

  return { nodes: [...nodes.values()], links, sampledCount: allSampled.length, cgNodesAdded };
}

const SHARED_INPUT_CAP_VARIABLE_VIEW = 480;

/** Canonical variable nodes + equation nodes from `tracer_kb_variable_graph.json` (Python). */
function buildGraphVariableMode(
  ir: IR,
  vg: VariableGraphIR,
  analyzed: Analyzed | null,
): { nodes: SimNode[]; links: SimLink[]; sampledCount: number; cgNodesAdded: number } {
  const pr = analyzed?.pagerank ?? {};
  const nodes = new Map<string, SimNode>();

  for (const e of ir.equations) {
    nodes.set(e.id, {
      id: e.id,
      kind: "equation",
      func_name: e.func_name,
      domain: e.domain || "—",
      pr: pr[e.func_name] ?? 0,
    });
  }

  for (const v of vg.variables) {
    const label = (v.canonical_name ?? "").trim() || v.id.replace(/^var:/, "");
    nodes.set(v.id, {
      id: v.id,
      kind: "variable_canonical",
      func_name: label,
      domain: v.variable_type === "composite" ? "composite var" : "atomic var",
      pr: 0,
      variablePayload: v,
    });
  }

  let siRaw = vg.edges.filter((e) => e.edge_type === "SHARED_INPUT");
  if (siRaw.length > SHARED_INPUT_CAP_VARIABLE_VIEW) {
    siRaw = reservoirSample(siRaw, SHARED_INPUT_CAP_VARIABLE_VIEW);
  }
  const other = vg.edges.filter((e) => e.edge_type !== "SHARED_INPUT");
  const allEdges = [...other, ...siRaw];

  const links: SimLink[] = [];
  for (const ed of allEdges) {
    const t = ed.edge_type;
    if (t === "EQUATION_INPUTS_VARIABLE" || t === "EQUATION_OUTPUTS_VARIABLE") {
      const eqId = ed.equation_id as string | undefined;
      const vid = ed.variable_id as string | undefined;
      if (!eqId || !vid) continue;
      const from = nodes.get(eqId);
      const to = nodes.get(vid);
      if (from && to) links.push({ source: from, target: to });
    } else if (t === "FEEDS_INTO") {
      const a = nodes.get(ed.from_equation_id as string);
      const b = nodes.get(ed.to_equation_id as string);
      if (a && b) links.push({ source: a, target: b });
    } else if (t === "SHARED_INPUT") {
      const a = nodes.get(ed.equation_id_a as string);
      const b = nodes.get(ed.equation_id_b as string);
      if (a && b) links.push({ source: a, target: b });
    }
  }

  return { nodes: [...nodes.values()], links, sampledCount: allEdges.length, cgNodesAdded: 0 };
}

function reservoirSample<T>(arr: T[], k: number): T[] {
  const out: T[] = [];
  for (let i = 0; i < arr.length; i++) {
    if (i < k) {
      out.push(arr[i]);
    } else {
      const j = Math.floor(Math.random() * (i + 1));
      if (j < k) out[j] = arr[i];
    }
  }
  return out;
}

function prColor(t: number, min: number, max: number): string {
  if (max <= min) return "#5eb0ff";
  const u = (t - min) / (max - min);
  const h = 215 - u * 75;
  const s = 70 + u * 20;
  const l = 42 + u * 22;
  return `hsl(${h} ${s}% ${l}%)`;
}

/** Curved link with slight inset from node centers; gradient axis matches chord (redshift: red=out, blue=in). */
function linkGeometry(d: SimLink): LinkGeom {
  const sx0 = d.source.x ?? 0;
  const sy0 = d.source.y ?? 0;
  const tx0 = d.target.x ?? 0;
  const ty0 = d.target.y ?? 0;
  const dx0 = tx0 - sx0;
  const dy0 = ty0 - sy0;
  const len0 = Math.hypot(dx0, dy0) || 1;
  const ux = dx0 / len0;
  const uy = dy0 / len0;
  const sm = d.source.kind === "parameter" || d.source.kind === "variable_canonical";
  const tm = d.target.kind === "parameter" || d.target.kind === "variable_canonical";
  const insetS = sm ? 4.2 : 5.8;
  const insetT = tm ? 4.8 : 6.5;
  const sx = sx0 + ux * insetS;
  const sy = sy0 + uy * insetS;
  const tx = tx0 - ux * insetT;
  const ty = ty0 - uy * insetT;
  const mx = (sx + tx) / 2;
  const my = (sy + ty) / 2;
  const dx = tx - sx;
  const dy = ty - sy;
  const len = Math.hypot(dx, dy) || 1;
  const nx = (-dy / len) * 5;
  const ny = (dx / len) * 5;
  return {
    d: `M${sx},${sy} Q${mx + nx},${my + ny} ${tx},${ty}`,
    gx1: sx,
    gy1: sy,
    gx2: tx,
    gy2: ty,
  };
}

function esc(s: string): string {
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

function fillDetail(eq: EquationIR, analyzed: Analyzed | null, ir: IR): void {
  lastSelectedFuncName = eq.func_name;
  document.getElementById("dTitle")!.textContent = eq.human_name;
  document.getElementById("dMeta")!.textContent = [eq.domain, eq.sub_domain].filter(Boolean).join(" · ");
  document.getElementById("dFunc")!.textContent = eq.func_name;
  document.getElementById("dFormula")!.textContent = eq.formula || "—";
  document.getElementById("dReturn")!.textContent = eq.return_description || "—";
  document.getElementById("dDesc")!.textContent = eq.description || "—";
  document.getElementById("dParams")!.innerHTML =
    eq.params.length === 0
      ? "—"
      : eq.params
          .map((p) => {
            const def = (p.definition ?? "").trim() || (p.desc ?? "").trim();
            const extraDoc =
              p.desc?.trim() &&
              p.definition?.trim() &&
              p.desc.trim() !== p.definition.trim()
                ? `<div class="param-doc-src">${esc(p.desc)}</div>`
                : "";
            const main = def ? `<div class="param-def">${esc(def)}</div>` : "";
            return `<div class="param-block"><strong>${esc(p.name)}</strong>${main}${extraDoc}</div>`;
          })
          .join("");
  const binds = parameterNodes(ir).filter((v) => v.equation_id === eq.id);
  document.getElementById("dVarBind")!.innerHTML = binds.length
    ? binds
        .map(
          (v) =>
            `<div><span class="nb">${esc(v.param_key)}</span> · <code class="var-id">${esc(v.id)}</code></div><div class="param-def">${esc(v.definition)}</div>`,
        )
        .join("")
    : "—";
  document.getElementById("dYasx")!.textContent = eq.y_as_x?.length ? eq.y_as_x.join(", ") : "—";
  document.getElementById("dLine")!.textContent = String(eq.start_line);

  const stepsOl = document.getElementById("dSteps")!;
  stepsOl.innerHTML = "";
  const steps = eq.computation_steps ?? [];
  if (steps.length === 0) {
    const li = document.createElement("li");
    li.textContent = "No extracted steps (empty or comment-only body).";
    stepsOl.appendChild(li);
  } else {
    for (const s of steps) {
      const li = document.createElement("li");
      li.textContent = s;
      stepsOl.appendChild(li);
    }
  }

  copyPy = eq.implementation_python ?? "";
  copyJl = eq.julia_reference ?? "";
  document.getElementById("dPy")!.textContent = copyPy || "—";
  document.getElementById("dJl")!.textContent = juliaDisplayCode(copyJl) || "—";

  const pr = analyzed?.pagerank?.[eq.func_name];
  document.getElementById("dPR")!.textContent = pr !== undefined ? pr.toExponential(4) : "—";

  const outs = analyzed?.neighbors_feeds_out?.[eq.func_name] ?? [];
  const ins = analyzed?.neighbors_feeds_in?.[eq.func_name] ?? [];
  document.getElementById("dOutN")!.innerHTML = outs.length
    ? outs.map((n) => `<span class="nb">${esc(n)}</span>`).join(" · ")
    : "—";
  document.getElementById("dInN")!.innerHTML = ins.length
    ? ins.map((n) => `<span class="nb">${esc(n)}</span>`).join(" · ")
    : "—";

  renderAnalyzedMetaPanel(eq.func_name, analyzed);
  renderConstraintEdgeLists(eq.func_name, analyzed);
  const en = eq.enrichment;
  renderEnrichmentPanel(en ?? null);
}

function fillParameterDetail(
  vb: VariableBindingIR,
  analyzed: Analyzed | null,
  ir: IR,
  idMap: Map<string, EquationIR>,
): void {
  lastSelectedFuncName = vb.func_name;
  const eq = idMap.get(vb.equation_id);
  document.getElementById("dTitle")!.textContent = vb.param_name || vb.param_key;
  document.getElementById("dMeta")!.textContent = eq
    ? `${[eq.domain, eq.sub_domain].filter(Boolean).join(" · ")} · parameter slot`
    : "Parameter";
  document.getElementById("dFunc")!.textContent = eq?.func_name ?? vb.func_name;
  document.getElementById("dFormula")!.textContent = eq?.formula ?? "—";
  document.getElementById("dReturn")!.textContent = eq?.return_description ?? "—";
  document.getElementById("dDesc")!.textContent = [
    `IR id: ${vb.id}`,
    `Normalized key: ${vb.param_key}`,
    eq?.description ? `Parent summary: ${eq.description}` : "",
  ]
    .filter(Boolean)
    .join("\n");

  const def = (vb.definition ?? "").trim();
  const doc = (vb.doc_desc ?? "").trim();
  document.getElementById("dParams")!.innerHTML =
    def || doc
      ? `<div class="param-block"><strong>${esc(vb.param_name)}</strong><div class="param-def">${esc(
          def || doc,
        )}</div>${
          doc && def && doc !== def ? `<div class="param-doc-src">${esc(doc)}</div>` : ""
        }</div>`
      : "—";

  document.getElementById("dVarBind")!.innerHTML = `<div><code class="var-id">${esc(vb.id)}</code></div>`;

  document.getElementById("dYasx")!.textContent = eq?.y_as_x?.length ? eq.y_as_x.join(", ") : "—";
  document.getElementById("dLine")!.textContent = eq ? String(eq.start_line) : "—";

  const stepsOl = document.getElementById("dSteps")!;
  stepsOl.innerHTML = "";
  const steps = eq?.computation_steps ?? [];
  if (steps.length === 0) {
    const li = document.createElement("li");
    li.textContent = eq
      ? "No extracted steps on parent equation."
      : "Parent equation not found in IR.";
    stepsOl.appendChild(li);
  } else {
    for (const s of steps) {
      const li = document.createElement("li");
      li.textContent = s;
      stepsOl.appendChild(li);
    }
  }

  copyPy = eq?.implementation_python ?? "";
  copyJl = eq?.julia_reference ?? "";
  document.getElementById("dPy")!.textContent = copyPy || "—";
  document.getElementById("dJl")!.textContent = juliaDisplayCode(copyJl) || "—";

  const pr = analyzed?.pagerank?.[vb.func_name];
  document.getElementById("dPR")!.textContent = pr !== undefined ? pr.toExponential(4) : "—";

  const outs = analyzed?.neighbors_feeds_out?.[vb.func_name] ?? [];
  const ins = analyzed?.neighbors_feeds_in?.[vb.func_name] ?? [];
  document.getElementById("dOutN")!.innerHTML = outs.length
    ? outs.map((n) => `<span class="nb">${esc(n)}</span>`).join(" · ")
    : "—";
  document.getElementById("dInN")!.innerHTML = ins.length
    ? ins.map((n) => `<span class="nb">${esc(n)}</span>`).join(" · ")
    : "—";

  renderAnalyzedMetaPanel(vb.func_name, analyzed);
  renderConstraintEdgeLists(vb.func_name, analyzed);
  renderEnrichmentPanel(eq?.enrichment ?? null);
}

function fillVariableDetail(v: VariableNodeIR): void {
  lastSelectedFuncName = null;
  document.getElementById("dTitle")!.textContent = v.canonical_name?.trim() || v.id;
  document.getElementById("dMeta")!.textContent = [
    v.variable_type,
    v.from_variable_candidate ? "variable_candidates" : "param/synthetic",
    v.economic_type ?? "",
    v.source_type ?? "",
  ]
    .filter(Boolean)
    .join(" · ");
  document.getElementById("dFunc")!.textContent = v.id;
  document.getElementById("dFormula")!.textContent = v.precise_description || "—";
  document.getElementById("dReturn")!.textContent = v.source_type || "—";
  document.getElementById("dDesc")!.textContent = [
    v.aliases.length ? `Aliases: ${v.aliases.join(", ")}` : "",
    v.canonical_names.length ? `Canonical names: ${v.canonical_names.join(" · ")}` : "",
  ]
    .filter(Boolean)
    .join("\n\n") || "—";

  const inL = v.input_bindings
    .map((b) => `· ${b.func_name} ← ${b.param_key ?? b.param_name ?? "?"}`)
    .join("\n");
  const outL = v.output_bindings.map((b) => `· ${b.func_name}`).join("\n");
  document.getElementById("dParams")!.innerHTML =
    `<div class="param-block"><strong>Inputs</strong><pre class="prose">${esc(inL || "—")}</pre></div>` +
    `<div class="param-block"><strong>Outputs</strong><pre class="prose">${esc(outL || "—")}</pre></div>`;

  document.getElementById("dVarBind")!.innerHTML = `<code class="var-id">${esc(v.id)}</code>`;
  document.getElementById("dYasx")!.textContent = "—";
  document.getElementById("dLine")!.textContent = "—";

  const stepsOl = document.getElementById("dSteps")!;
  stepsOl.innerHTML = "";
  const seen = new Set<string>();
  for (const b of [...v.input_bindings, ...v.output_bindings]) {
    if (seen.has(b.func_name)) continue;
    seen.add(b.func_name);
    const li = document.createElement("li");
    li.textContent = b.func_name;
    stepsOl.appendChild(li);
  }
  if (stepsOl.children.length === 0) {
    const li = document.createElement("li");
    li.textContent = "No linked equations.";
    stepsOl.appendChild(li);
  }

  copyPy = "";
  copyJl = "";
  document.getElementById("dPy")!.textContent = "—";
  document.getElementById("dJl")!.textContent = "—";
  document.getElementById("dPR")!.textContent = "—";
  document.getElementById("dOutN")!.innerHTML = "—";
  document.getElementById("dInN")!.innerHTML = "—";
  document.getElementById("dAnalyzedMeta")!.innerHTML = "";
  document.getElementById("dConstraintsList")!.textContent = "—";
  document.getElementById("dEdgeCasesList")!.textContent = "—";
  renderEnrichmentPanel(null);
}

/**
 * Populate the detail panel for a non-equation constraint node.
 * Reuses the existing panel layout; tabs that don't apply show "—".
 */
function fillConstraintDetail(node: ConstraintNodeIR): void {
  lastSelectedFuncName = node.func_name ?? null;

  // ── Title / meta ──
  const typeLabel = node.node_type.replace(/_/g, " ").toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase());

  const title =
    node.rule_name ??
    node.rule_identifier ??
    node.name ??
    node.full_name ??
    (node.param_key ? `param: ${node.param_key}` : null) ??
    typeLabel;
  document.getElementById("dTitle")!.textContent = title;

  const metaParts: string[] = [typeLabel];
  if (node.domain) metaParts.push(node.domain);
  if (node.func_name) metaParts.push(`parent: ${node.func_name}`);
  if (node.never_stated) metaParts.push("never-stated");
  document.getElementById("dMeta")!.textContent = metaParts.join(" · ");
  document.getElementById("dFunc")!.textContent = node.func_name ?? "—";

  // ── Main content ──
  // Reuse formula slot for primary constraint text
  const primaryText =
    node.constraint_text ??
    node.condition ??
    node.description ??
    node.tier_5_layperson_summary ??
    "";
  document.getElementById("dFormula")!.textContent = primaryText || "—";

  // Return description → range/threshold/rule metadata
  let secondary = "";
  if (node.min_value !== undefined || node.max_value !== undefined) {
    secondary = `Range: ${node.min_value ?? "−∞"} – ${node.max_value ?? "+∞"}`;
    if (node.range_note) secondary += `\n${node.range_note}`;
  } else if (node.param_name) {
    secondary = `Parameter: ${node.param_name}`;
  } else if (node.rule_kind) {
    secondary = `Rule kind: ${node.rule_kind}`;
  } else if (node.mandate_scope?.length) {
    secondary = `Mandate: ${node.mandate_scope.join(", ")}`;
  } else if (node.geographic_scope) {
    secondary = `Geographic scope: ${node.geographic_scope}`;
  }
  document.getElementById("dReturn")!.textContent = secondary || "—";

  // Description slot → binding / clusters / jurisdiction
  const desc: string[] = [];
  if (node.binding) desc.push(`Binding: ${node.binding}`);
  if (node.jurisdiction) desc.push(`Jurisdiction: ${node.jurisdiction}`);
  if (node.effective_date) desc.push(`Effective: ${node.effective_date}`);
  if (node.jurisdiction_scope?.length) desc.push(`Scope: ${node.jurisdiction_scope.join(", ")}`);
  if (node.applicable_accounting_standard)
    desc.push(`Accounting std: ${node.applicable_accounting_standard}`);
  if (node.clusters?.length) desc.push(`Clusters: ${node.clusters.join(", ")}`);
  document.getElementById("dDesc")!.textContent = desc.join("\n") || "—";

  // Clear slots irrelevant for constraint nodes
  document.getElementById("dParams")!.textContent = "—";
  document.getElementById("dVarBind")!.textContent = "—";
  document.getElementById("dYasx")!.textContent = "—";
  document.getElementById("dLine")!.textContent = `d_c_weight: ${node.d_c_weight ?? "—"}`;

  const stepsOl = document.getElementById("dSteps")!;
  stepsOl.innerHTML = "";
  const li = document.createElement("li");
  li.textContent = `Constraint node: ${node.node_type}. No computation steps.`;
  stepsOl.appendChild(li);

  copyPy = "";
  copyJl = "";
  document.getElementById("dPy")!.textContent = "—";
  document.getElementById("dJl")!.textContent = "—";
  document.getElementById("dPR")!.textContent = `d_c_weight: ${node.d_c_weight ?? "—"}`;
  document.getElementById("dOutN")!.innerHTML = "—";
  document.getElementById("dInN")!.innerHTML = "—";

  // Clear enrichment + constraint lists (not applicable)
  renderEnrichmentPanel(null);
  const constraintListEl = document.getElementById("dConstraintsList");
  if (constraintListEl) constraintListEl.innerHTML = "—";
  const edgeCaseListEl = document.getElementById("dEdgeCasesList");
  if (edgeCaseListEl) edgeCaseListEl.innerHTML = "—";
}

/** Turn one enrichment implicit_constraint object into a single readable line. */
function formatImplicitConstraint(raw: ImplicitConstraintItem | string): string {
  if (typeof raw === "string") return raw.trim();
  const parts: string[] = [];
  if (raw.type) parts.push(`[${raw.type}]`);
  const body = (raw.constraint ?? "").trim();
  if (body) parts.push(body);
  if (raw.binding) parts.push(`(${raw.binding})`);
  if (raw.variables_bound?.length) {
    parts.push(`Variables: ${raw.variables_bound.join(", ")}`);
  }
  const line = parts.join(" ").trim();
  return line || JSON.stringify(raw);
}

/** Lists implicit constraints and edge cases under the Graph tab (v1.5.1 analyzed fields). */
function renderConstraintEdgeLists(funcName: string, analyzed: Analyzed | null): void {
  const cEl = document.getElementById("dConstraintsList");
  const eEl = document.getElementById("dEdgeCasesList");
  if (!cEl || !eEl) return;
  if (!analyzed) {
    cEl.textContent = "—";
    eEl.textContent = "—";
    return;
  }
  const constraints = analyzed.implicit_constraints_by_func?.[funcName];
  const edges = analyzed.edge_case_behavior_by_func?.[funcName];
  if (!constraints?.length) {
    cEl.textContent = "—";
  } else {
    cEl.innerHTML = constraints
      .map((c) => {
        const text = formatImplicitConstraint(c as ImplicitConstraintItem);
        return `<div class="enrich-bullet constraint-line">${esc(text)}</div>`;
      })
      .join("");
  }
  if (!edges?.length) {
    eEl.textContent = "—";
  } else {
    eEl.innerHTML = edges.map((t) => `<div class="enrich-bullet edge-case-line">${esc(t)}</div>`).join("");
  }
}

/** Renders v1.5.0 analyzed metrics: orbit, D_C score, SCC, constraint counts. */
function renderAnalyzedMetaPanel(funcName: string, analyzed: import("./types").Analyzed | null): void {
  const container = document.getElementById("dAnalyzedMeta");
  if (!container) return;
  if (!analyzed) {
    container.innerHTML = "";
    renderConstraintEdgeLists(funcName, null);
    return;
  }

  const orbit = analyzed.orbit_by_func?.[funcName];
  const dc = analyzed.d_c_score?.[funcName];
  const scc = analyzed.scc_id_by_func?.[funcName];
  const isCyclic = analyzed.cyclic_funcs?.includes(funcName) ?? false;
  const ic = analyzed.implicit_constraint_counts?.[funcName];
  const ec = analyzed.edge_case_counts?.[funcName];

  const items: string[] = [];
  if (orbit !== undefined) {
    const label = isCyclic ? `${orbit} (cyclic SCC)` : String(orbit);
    items.push(`<span class="meta-chip orbit">orbit <strong>${esc(label)}</strong></span>`);
  }
  if (dc !== undefined) {
    const bar = "█".repeat(Math.round(dc * 20)).padEnd(20);
    items.push(`<span class="meta-chip dc">D_C <strong>${dc.toFixed(3)}</strong> <span class="tiny-bar">${bar}</span></span>`);
  }
  if (ic !== undefined) items.push(`<span class="meta-chip ic">${ic} constraints</span>`);
  if (ec !== undefined) items.push(`<span class="meta-chip ec">${ec} edge cases</span>`);
  if (isCyclic) items.push(`<span class="meta-chip cyclic">cyclic SCC #${scc ?? "?"}</span>`);

  container.innerHTML = items.join("");
}

/** Renders the four enrichment panel fields with numbered bullet lists. */
function renderEnrichmentPanel(en: import("./types").Enrichment | null): void {
  // Plain prose — show as paragraph.
  const formalEl = document.getElementById("dFormal")!;
  const formal = en?.formal_definition?.trim() || "";
  formalEl.textContent = formal || "—";

  // Use case — plain prose.
  const useEl = document.getElementById("dUse")!;
  const use = en?.use_case?.trim() || "";
  useEl.textContent = use || "—";

  // Common errors — numbered lines formatted as bullets.
  const errEl = document.getElementById("dErr")!;
  const errText = en?.common_errors?.trim() || "";
  if (!errText) {
    errEl.textContent = "—";
  } else {
    errEl.innerHTML = errText
      .split("\n")
      .filter((l) => l.trim())
      .map((l) => `<div class="enrich-bullet">${esc(l.trim())}</div>`)
      .join("");
  }

  // Exception cases — numbered lines formatted as bullets.
  const exEl = document.getElementById("dEx")!;
  const exText = en?.exception_cases?.trim() || "";
  if (!exText) {
    exEl.textContent = "—";
  } else {
    exEl.innerHTML = exText
      .split("\n")
      .filter((l) => l.trim())
      .map((l) => `<div class="enrich-bullet">${esc(l.trim())}</div>`)
      .join("");
  }
}

function wireDetailPanel(): void {
  const backdrop = document.getElementById("detail-backdrop")!;
  const panel = document.getElementById("detail-panel")!;
  const close = document.getElementById("detailClose")!;
  const open = () => {
    panel.classList.remove("hidden");
    backdrop.classList.remove("hidden");
  };
  const shut = () => {
    panel.classList.add("hidden");
    backdrop.classList.add("hidden");
  };
  close.addEventListener("click", shut);
  backdrop.addEventListener("click", shut);

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const name = (btn as HTMLElement).dataset.tab;
      if (!name) return;
      document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${name}`)?.classList.add("active");
    });
  });

  document.querySelectorAll(".btn-copy").forEach((b) => {
    b.addEventListener("click", async () => {
      const kind = (b as HTMLElement).dataset.copy;
      const text = kind === "jl" ? copyJl : copyPy;
      if (!text) return;
      try {
        await navigator.clipboard.writeText(text);
        (b as HTMLButtonElement).textContent = "Copied";
        setTimeout(() => {
          (b as HTMLButtonElement).textContent = "Copy";
        }, 1200);
      } catch {
        /* ignore */
      }
    });
  });

  (window as unknown as { openDetail: () => void; closeDetail: () => void }).openDetail = open;
  (window as unknown as { closeDetail: () => void }).closeDetail = shut;
}

const SEL_STROKE = "#e8c547";
const DEF_STROKE = "#1a2838";

function setSelected(
  circle: Selection<SVGCircleElement, SimNode, SVGGElement, unknown>,
  selectedId: string | null,
): void {
  circle
    .attr("stroke", (d: SimNode) => (d.id === selectedId ? SEL_STROKE : DEF_STROKE))
    .attr("stroke-width", (d: SimNode) => (d.id === selectedId ? 2.2 : 0.7))
    .style("filter", (d: SimNode) => (d.id === selectedId ? "url(#glow)" : null));
}

async function main() {
  wireDetailPanel();
  const svg = select("#viz");
  const statsEl = document.querySelector("#stats")!;
  const highlightAlgoSel = document.getElementById("highlightAlgo") as HTMLSelectElement;
  const highlightN = document.getElementById("highlightN") as HTMLInputElement;
  const highlightNVal = document.getElementById("highlightNVal")!;

  const [ir, analyzed, cg, variableGraph] = await Promise.all([
    loadJSON<IR>("/finance_graph_ir.json"),
    loadJSON<Analyzed>("/finance_graph_analyzed.json").catch(() => null),
    loadJSON<ConstraintGraphIR>("/constraint_graph_ir.json").catch(() => null),
    loadJSON<VariableGraphIR>("/tracer_kb_variable_graph.json").catch(() => null),
  ]);

  let graphMode: "ir" | "variables" = "ir";

  const filterState = loadFilterState(ir);

  for (const { id, label } of algorithmLabels()) {
    const opt = document.createElement("option");
    opt.value = id;
    opt.textContent = label;
    highlightAlgoSel.appendChild(opt);
  }

  let highlightAlgo: HighlightAlgorithmId = "none";
  let highlightTopN = Number(highlightN.value) || 45;

  const idMap = byId(ir);
  const paramsMap = parameterById(ir);
  const headerPad = 68;
  const w = window.innerWidth;
  const h = window.innerHeight - headerPad;

  const gRoot = svg.append("g").attr("class", "root");
  const gEdges = gRoot.append("g").attr("class", "edges");
  const gNodes = gRoot.append("g").attr("class", "nodes");

  let zoom = { k: 1, x: 0, y: 0 };
  const applyTransform = () => {
    gRoot.attr("transform", `translate(${zoom.x},${zoom.y}) scale(${zoom.k})`);
  };
  applyTransform();

  /** Wheel pans in X and Y; Ctrl+wheel (incl. trackpad pinch) zooms toward cursor. */
  const vizEl = svg.node() as SVGSVGElement;
  vizEl.addEventListener(
    "wheel",
    (ev: WheelEvent) => {
      ev.preventDefault();
      const nx = ev.clientX;
      const ny = ev.clientY - headerPad;
      const zoomGesture = ev.ctrlKey;
      if (zoomGesture) {
        const delta = ev.deltaY > 0 ? 0.92 : 1.09;
        const wx = (nx - zoom.x) / zoom.k;
        const wy = (ny - zoom.y) / zoom.k;
        zoom.k = Math.min(4, Math.max(0.12, zoom.k * delta));
        zoom.x = nx - wx * zoom.k;
        zoom.y = ny - wy * zoom.k;
      } else {
        let dx = ev.deltaX;
        let dy = ev.deltaY;
        if (ev.shiftKey && dx === 0 && dy !== 0) {
          dx = dy;
          dy = 0;
        }
        const linePx = 18;
        const scale =
          ev.deltaMode === WheelEvent.DOM_DELTA_LINE
            ? linePx
            : ev.deltaMode === WheelEvent.DOM_DELTA_PAGE
              ? Math.min(h, w) * 0.85
              : 1;
        zoom.x -= dx * scale;
        zoom.y -= dy * scale;
      }
      applyTransform();
    },
    { passive: false },
  );

  let panDrag: { lastX: number; lastY: number } | null = null;
  const onPanMove = (ev: MouseEvent) => {
    if (!panDrag) return;
    zoom.x += ev.clientX - panDrag.lastX;
    zoom.y += ev.clientY - panDrag.lastY;
    panDrag.lastX = ev.clientX;
    panDrag.lastY = ev.clientY;
    applyTransform();
  };
  const onPanUp = (ev: MouseEvent) => {
    if (ev.button !== 1) return;
    panDrag = null;
    document.removeEventListener("mousemove", onPanMove);
    document.removeEventListener("mouseup", onPanUp);
  };
  svg.on("mousedown", (ev: MouseEvent) => {
    if (ev.button !== 1) return;
    ev.preventDefault();
    panDrag = { lastX: ev.clientX, lastY: ev.clientY };
    document.addEventListener("mousemove", onPanMove);
    document.addEventListener("mouseup", onPanUp);
  });

  let dragNode: SimNode | null = null;
  let dragStart: { x: number; y: number } | null = null;
  let didDrag = false;
  let shiftHeld = false;
  let selectedId: string | null = null;
  let secondSelectedId: string | null = null;
  let circleRef: Selection<SVGCircleElement, SimNode, SVGGElement, unknown> | null = null;
  let pathRef: Selection<SVGPathElement, SimLink, SVGGElement, unknown> | null = null;
  let labelRef: Selection<SVGTextElement, SimNode, SVGGElement, unknown> | null = null;
  let simInst: ReturnType<typeof forceSimulation<SimNode>> | null = null;
  let currentNodes: SimNode[] = [];
  let currentLinks: SimLink[] = [];

  const litSet = (): Set<string> | null => {
    const scores = scoresFor(analyzed, highlightAlgo);
    if (!scores || highlightAlgo === "none") return null;
    return topNByScore(scores, highlightTopN);
  };

  const updateHighlightVisuals = () => {
    if (!circleRef || !pathRef || !labelRef) return;
    if (graphMode === "variables") {
      const prVals = circleRef.data() as SimNode[];
      const prs = prVals.map((n) => n.pr);
      const prMin = Math.min(...prs);
      const prMax = Math.max(...prs);
      circleRef
        .attr("opacity", 1)
        .attr("fill", (d: SimNode) => {
          const cc = CONSTRAINT_NODE_COLORS[d.kind];
          if (cc) return cc;
          return d.kind === "parameter" ? "#c9a84a" : prColor(d.pr, prMin, prMax);
        });
      labelRef.attr("opacity", 0.9);
      pathRef.attr("stroke-opacity", 0.55);
      if (selectedId) setSelected(circleRef, selectedId);
      return;
    }
    const lit = litSet();
    const prVals = circleRef.data() as SimNode[];
    const prs = prVals.map((n) => n.pr);
    const prMin = Math.min(...prs);
    const prMax = Math.max(...prs);

    circleRef
      .attr("opacity", (d: SimNode) => {
        // Constraint nodes: keep their base translucency even when not highlighted
        const baseOpacity =
          d.kind === "edge_case" || d.kind === "threshold" || d.kind === "overlay" ||
          d.kind === "branch_condition" || d.kind === "term_distinction" || d.kind === "cross_procedure"
            ? 0.72 : 1;
        if (!lit) return baseOpacity;
        return lit.has(highlightKey(d, idMap)) ? 1 : 0.11;
      })
      .attr("fill", (d: SimNode) => {
        // Constraint nodes keep their categorical color regardless of highlight algorithm
        const cc = CONSTRAINT_NODE_COLORS[d.kind];
        if (cc) return cc;
        return d.kind === "parameter" ? "#c9a84a" : prColor(d.pr, prMin, prMax);
      });

    labelRef.attr("opacity", (d: SimNode) =>
      !lit || lit.has(highlightKey(d, idMap)) ? 0.9 : 0.08,
    );

    pathRef.attr("stroke-opacity", (d: SimLink) => {
      if (!lit) return 0.55;
      const a = lit.has(highlightKey(d.source, idMap));
      const b = lit.has(highlightKey(d.target, idMap));
      if (a && b) return 0.78;
      if (a || b) return 0.26;
      return 0.035;
    });
    if (selectedId) setSelected(circleRef, selectedId);
  };

  highlightAlgoSel.addEventListener("change", () => {
    highlightAlgo = highlightAlgoSel.value as HighlightAlgorithmId;
    updateHighlightVisuals();
  });
  highlightN.addEventListener("input", () => {
    highlightTopN = Number(highlightN.value) || 45;
    highlightNVal.textContent = String(highlightTopN);
    updateHighlightVisuals();
  });
  highlightNVal.textContent = String(highlightTopN);

  const LEGACY_STACK_KEY = "legacy-equation-stacks";

  function loadLegacyStacks(): string[][] {
    try {
      const raw = localStorage.getItem(LEGACY_STACK_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed) && parsed.length > 0) return parsed;
      }
    } catch { /* corrupt or disabled */ }
    return [[], []];
  }

  function saveLegacyStacks(): void {
    try {
      localStorage.setItem(LEGACY_STACK_KEY, JSON.stringify(stacks));
    } catch { /* quota or disabled */ }
  }

  let stacks: string[][] = loadLegacyStacks();

  function syncStackSelects(): void {
    const st = document.getElementById("stackTarget") as HTMLSelectElement;
    st.innerHTML = "";
    stacks.forEach((_, i) => {
      const o = document.createElement("option");
      o.value = String(i);
      o.textContent = `Stack ${i + 1} (${stacks[i].length})`;
      st.appendChild(o);
    });
  }

  function renderStackList(): void {
    const el = document.getElementById("stackList")!;
    el.innerHTML = "";
    stacks.forEach((s, i) => {
      const block = document.createElement("div");
      block.className = "stack-block";
      const t = document.createElement("div");
      t.className = "stack-title";
      t.textContent = `Stack ${i + 1}`;
      const chips = document.createElement("div");
      chips.className = "stack-chips";
      if (s.length === 0) {
        const em = document.createElement("span");
        em.className = "mini-hint";
        em.style.margin = "0";
        em.textContent = "empty";
        chips.appendChild(em);
      } else {
        for (const fn of s) {
          const c = document.createElement("span");
          c.className = "chip";
          c.textContent = fn;
          chips.appendChild(c);
        }
      }
      block.appendChild(t);
      block.appendChild(chips);
      el.appendChild(block);
    });
    syncStackSelects();
    saveLegacyStacks();
  }

  document.getElementById("newStack")!.addEventListener("click", () => {
    stacks.push([]);
    renderStackList();
  });

  document.getElementById("clearStacks")!.addEventListener("click", () => {
    stacks = [[], []];
    renderStackList();
  });

  document.getElementById("addToStackBtn")!.addEventListener("click", () => {
    if (!lastSelectedFuncName) return;
    const idx = Number((document.getElementById("stackTarget") as HTMLSelectElement).value);
    if (!Number.isFinite(idx) || idx < 0 || idx >= stacks.length) return;
    if (!stacks[idx].includes(lastSelectedFuncName)) stacks[idx].push(lastSelectedFuncName);
    renderStackList();
  });

  const mergeModal = document.getElementById("mergeModal")!;
  const mergeCard = mergeModal.querySelector(".modal-card")!;
  const mergeBody = document.getElementById("mergeBody")!;
  const closeMerge = () => mergeModal.classList.add("hidden");

  mergeCard.addEventListener("click", (e) => e.stopPropagation());
  mergeModal.addEventListener("click", closeMerge);

  document.getElementById("mergeStacks")!.addEventListener("click", () => {
    const text = formatStackedCombinedReport(stacks, ir);
    mergeBody.textContent = text;
    mergeModal.classList.remove("hidden");
  });
  document.getElementById("mergeClose")!.addEventListener("click", closeMerge);
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !mergeModal.classList.contains("hidden")) closeMerge();
  });
  document.getElementById("mergeCopy")!.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(mergeBody.textContent ?? "");
    } catch {
      /* ignore */
    }
  });

  renderStackList();

  // ── Multi-select + path-fill (Shift+click) ──────────────────────────────
  function findShortestPathLegacy(fromId: string, toId: string): { nodeIds: string[] } | null {
    const adj = new Map<string, string[]>();
    for (const link of currentLinks) {
      const src = link.source.id;
      const tgt = link.target.id;
      if (!adj.has(src)) adj.set(src, []);
      if (!adj.has(tgt)) adj.set(tgt, []);
      adj.get(src)!.push(tgt);
      adj.get(tgt)!.push(src);
    }
    if (!adj.has(fromId) || !adj.has(toId)) return null;
    const visited = new Set<string>([fromId]);
    const parent = new Map<string, string>();
    const queue: string[] = [fromId];
    while (queue.length > 0) {
      const cur = queue.shift()!;
      if (cur === toId) break;
      for (const nb of adj.get(cur) ?? []) {
        if (visited.has(nb)) continue;
        visited.add(nb);
        parent.set(nb, cur);
        queue.push(nb);
      }
    }
    if (!parent.has(toId)) return null;
    const nodeIds: string[] = [];
    let c = toId;
    while (c !== fromId) { nodeIds.push(c); c = parent.get(c)!; }
    nodeIds.push(fromId);
    nodeIds.reverse();
    return { nodeIds };
  }

  const SECOND_SEL_STROKE = "#22d3ee";
  const PATH_NODE_STROKE = "#fbbf24";

  function applyMultiSelectVisuals(): void {
    if (!circleRef) return;
    circleRef
      .attr("stroke", (d: SimNode) => {
        if (d.id === selectedId) return SEL_STROKE;
        if (d.id === secondSelectedId) return SECOND_SEL_STROKE;
        if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return "#e2e8f0";
        return DEF_STROKE;
      })
      .attr("stroke-width", (d: SimNode) => {
        if (d.id === selectedId || d.id === secondSelectedId) return 2.5;
        if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return 1.4;
        return 0.7;
      })
      .style("filter", (d: SimNode) => (d.id === selectedId ? "url(#glow)" : null));
  }

  function highlightPathLegacy(pathNodeIds: Set<string>): void {
    if (!circleRef) return;
    circleRef
      .attr("stroke", (d: SimNode) => {
        if (d.id === selectedId) return SEL_STROKE;
        if (d.id === secondSelectedId) return SECOND_SEL_STROKE;
        if (pathNodeIds.has(d.id)) return PATH_NODE_STROKE;
        if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return "#e2e8f0";
        return DEF_STROKE;
      })
      .attr("stroke-width", (d: SimNode) => {
        if (d.id === selectedId || d.id === secondSelectedId) return 2.5;
        if (pathNodeIds.has(d.id)) return 2.2;
        if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return 1.4;
        return 0.7;
      });
  }

  function clearMultiSelectLegacy(): void {
    secondSelectedId = null;
    legacyPathPanel.classList.add("hidden");
    if (circleRef && selectedId) setSelected(circleRef, selectedId);
  }

  // Floating path panel (reuses DKG panel concept)
  const legacyPathPanel = document.createElement("div");
  legacyPathPanel.className = "legacy-path-panel hidden";
  legacyPathPanel.innerHTML = `
    <div class="legacy-path-header">
      <span class="legacy-path-title"></span>
      <button type="button" class="legacy-path-close" aria-label="Close">\u00d7</button>
    </div>
    <div class="legacy-path-content"></div>
  `;
  document.body.appendChild(legacyPathPanel);
  legacyPathPanel.querySelector(".legacy-path-close")!.addEventListener("click", clearMultiSelectLegacy);

  function showPathPanelLegacy(fromId: string, toId: string): void {
    const path = findShortestPathLegacy(fromId, toId);
    const titleEl = legacyPathPanel.querySelector(".legacy-path-title") as HTMLElement;
    const contentEl = legacyPathPanel.querySelector(".legacy-path-content") as HTMLElement;
    contentEl.innerHTML = "";

    const fromNode = currentNodes.find((n) => n.id === fromId);
    const toNode = currentNodes.find((n) => n.id === toId);
    const fromLabel = fromNode ? (nodeLabel(fromNode) || fromNode.func_name || fromId) : fromId;
    const toLabel = toNode ? (nodeLabel(toNode) || toNode.func_name || toId) : toId;
    titleEl.textContent = `Path: ${fromLabel} \u2192 ${toLabel}`;

    if (!path || path.nodeIds.length < 2) {
      contentEl.innerHTML = '<div class="legacy-path-empty">No connecting path in visible graph.</div>';
      legacyPathPanel.classList.remove("hidden");
      return;
    }

    highlightPathLegacy(new Set(path.nodeIds));

    const hops = path.nodeIds.length - 1;
    const intermediates = path.nodeIds.length - 2;
    const summary = document.createElement("div");
    summary.className = "legacy-path-summary";
    summary.textContent = `${hops} hop${hops !== 1 ? "s" : ""}, ${intermediates} connecting node${intermediates !== 1 ? "s" : ""}`;
    contentEl.appendChild(summary);

    const list = document.createElement("ol");
    list.className = "legacy-path-list";
    for (let i = 0; i < path.nodeIds.length; i++) {
      const nid = path.nodeIds[i];
      const node = currentNodes.find((n) => n.id === nid);
      const li = document.createElement("li");
      const isEnd = i === 0 || i === path.nodeIds.length - 1;
      li.className = isEnd ? "legacy-path-step endpoint" : "legacy-path-step";
      const lbl = node ? (nodeLabel(node) || node.func_name || nid) : nid;
      li.innerHTML = `<span class="legacy-path-kind">${esc(node?.kind ?? "?")}</span> ${esc(lbl)}`;
      list.appendChild(li);
    }
    contentEl.appendChild(list);

    // Action buttons
    const actions = document.createElement("div");
    actions.className = "legacy-path-actions";

    const addEndpoints = document.createElement("button");
    addEndpoints.type = "button";
    addEndpoints.className = "btn-sec";
    addEndpoints.textContent = "Add endpoints to stack";
    addEndpoints.addEventListener("click", () => {
      const fn1 = currentNodes.find((n) => n.id === fromId)?.func_name;
      const fn2 = currentNodes.find((n) => n.id === toId)?.func_name;
      const idx = Number((document.getElementById("stackTarget") as HTMLSelectElement).value);
      if (fn1 && !stacks[idx].includes(fn1)) stacks[idx].push(fn1);
      if (fn2 && !stacks[idx].includes(fn2)) stacks[idx].push(fn2);
      renderStackList();
      addEndpoints.textContent = "Added";
      addEndpoints.disabled = true;
    });
    actions.appendChild(addEndpoints);

    if (path.nodeIds.length > 2) {
      const addAll = document.createElement("button");
      addAll.type = "button";
      addAll.className = "btn-pri";
      addAll.textContent = "Add path with intermediates";
      addAll.addEventListener("click", () => {
        const idx = Number((document.getElementById("stackTarget") as HTMLSelectElement).value);
        for (const nid of path.nodeIds) {
          const node = currentNodes.find((n) => n.id === nid);
          const fn = node?.func_name;
          if (fn && !stacks[idx].includes(fn)) stacks[idx].push(fn);
        }
        renderStackList();
        addAll.textContent = "Added";
        addAll.disabled = true;
      });
      actions.appendChild(addAll);
    }

    contentEl.appendChild(actions);
    legacyPathPanel.classList.remove("hidden");
  }

  // ── Marquee batch select (Alt+drag on background) ─────────────────────
  let marqueeActive = false;
  let marqueeStartX = 0;
  let marqueeStartY = 0;
  let batchSelectedIds = new Set<string>();
  const marqueeEl = document.createElementNS("http://www.w3.org/2000/svg", "rect");
  marqueeEl.setAttribute("class", "legacy-marquee");
  marqueeEl.style.display = "none";
  vizEl.appendChild(marqueeEl);

  const legacyBatchPanel = document.createElement("div");
  legacyBatchPanel.className = "legacy-batch-panel hidden";
  legacyBatchPanel.innerHTML = `
    <div class="legacy-batch-header">
      <span class="legacy-batch-title"></span>
      <button type="button" class="legacy-path-close" aria-label="Close">\u00d7</button>
    </div>
    <div class="legacy-batch-content"></div>
  `;
  document.body.appendChild(legacyBatchPanel);
  legacyBatchPanel.querySelector(".legacy-path-close")!.addEventListener("click", clearBatchLegacy);

  function clearBatchLegacy(): void {
    batchSelectedIds.clear();
    legacyBatchPanel.classList.add("hidden");
    if (circleRef) {
      circleRef
        .attr("stroke", (d: SimNode) => {
          if (d.id === selectedId) return SEL_STROKE;
          if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return "#e2e8f0";
          return DEF_STROKE;
        })
        .attr("stroke-width", (d: SimNode) => {
          if (d.id === selectedId) return 2.2;
          if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return 1.4;
          return 0.7;
        });
    }
  }

  function showBatchPanelLegacy(ids: Set<string>): void {
    const titleEl = legacyBatchPanel.querySelector(".legacy-batch-title") as HTMLElement;
    const contentEl = legacyBatchPanel.querySelector(".legacy-batch-content") as HTMLElement;
    titleEl.textContent = `${ids.size} nodes selected`;
    contentEl.innerHTML = "";

    const chips = document.createElement("div");
    chips.className = "legacy-batch-chips";
    for (const id of ids) {
      const node = currentNodes.find((n) => n.id === id);
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = node ? (nodeLabel(node) || node.func_name || id) : id;
      chip.title = id;
      chips.appendChild(chip);
    }
    contentEl.appendChild(chips);

    const actions = document.createElement("div");
    actions.className = "legacy-path-actions";
    const addAll = document.createElement("button");
    addAll.type = "button";
    addAll.className = "btn-pri";
    addAll.textContent = `Add all ${ids.size} to stack`;
    addAll.addEventListener("click", () => {
      const idx = Number((document.getElementById("stackTarget") as HTMLSelectElement).value);
      for (const id of ids) {
        const node = currentNodes.find((n) => n.id === id);
        const fn = node?.func_name;
        if (fn && !stacks[idx].includes(fn)) stacks[idx].push(fn);
      }
      renderStackList();
      addAll.textContent = "Added";
      addAll.disabled = true;
    });
    actions.appendChild(addAll);

    const clearBtn = document.createElement("button");
    clearBtn.type = "button";
    clearBtn.className = "btn-sec";
    clearBtn.textContent = "Clear selection";
    clearBtn.addEventListener("click", clearBatchLegacy);
    actions.appendChild(clearBtn);

    contentEl.appendChild(actions);
    legacyBatchPanel.classList.remove("hidden");
  }

  vizEl.addEventListener("mousedown", (ev: MouseEvent) => {
    if (ev.button !== 0 || !ev.altKey) return;
    const target = ev.target as Element;
    if (target.tagName === "circle") return;
    ev.preventDefault();
    ev.stopPropagation();
    marqueeActive = true;
    marqueeStartX = ev.clientX;
    marqueeStartY = ev.clientY;
    const rect = vizEl.getBoundingClientRect();
    const sx = ev.clientX - rect.left;
    const sy = ev.clientY - rect.top;
    marqueeEl.setAttribute("x", String(sx));
    marqueeEl.setAttribute("y", String(sy));
    marqueeEl.setAttribute("width", "0");
    marqueeEl.setAttribute("height", "0");
    marqueeEl.style.display = "block";
  });

  document.addEventListener("mousemove", (ev: MouseEvent) => {
    if (!marqueeActive) return;
    const rect = vizEl.getBoundingClientRect();
    const sx = Math.min(marqueeStartX, ev.clientX) - rect.left;
    const sy = Math.min(marqueeStartY, ev.clientY) - rect.top;
    const w2 = Math.abs(ev.clientX - marqueeStartX);
    const h2 = Math.abs(ev.clientY - marqueeStartY);
    marqueeEl.setAttribute("x", String(sx));
    marqueeEl.setAttribute("y", String(sy));
    marqueeEl.setAttribute("width", String(w2));
    marqueeEl.setAttribute("height", String(h2));
  });

  document.addEventListener("mouseup", (ev: MouseEvent) => {
    if (!marqueeActive) return;
    marqueeActive = false;
    marqueeEl.style.display = "none";
    const rect = vizEl.getBoundingClientRect();
    const endX = ev.clientX;
    const endY = ev.clientY;
    const sx = Math.min(marqueeStartX, endX) - rect.left;
    const sy = Math.min(marqueeStartY, endY) - rect.top;
    const ex = Math.max(marqueeStartX, endX) - rect.left;
    const ey = Math.max(marqueeStartY, endY) - rect.top;

    if (ex - sx > 4 && ey - sy > 4) {
      batchSelectedIds = new Set<string>();
      for (const n of currentNodes) {
        if (n.x == null || n.y == null) continue;
        const screenX = n.x * zoom.k + zoom.x;
        const screenY = n.y * zoom.k + zoom.y + headerPad;
        const svgX = screenX - rect.left;
        const svgY = screenY - rect.top;
        if (svgX >= sx && svgX <= ex && svgY >= sy && svgY <= ey) {
          batchSelectedIds.add(n.id);
        }
      }
      if (batchSelectedIds.size > 0 && circleRef) {
        const BATCH_STROKE = "#fbbf24";
        circleRef
          .attr("stroke", (d: SimNode) => {
            if (batchSelectedIds.has(d.id)) return BATCH_STROKE;
            if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return "#e2e8f0";
            return DEF_STROKE;
          })
          .attr("stroke-width", (d: SimNode) => {
            if (batchSelectedIds.has(d.id)) return 2.2;
            if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") return 1.4;
            return 0.7;
          });
        showBatchPanelLegacy(batchSelectedIds);
      }
    }
  });

  svg.on("mousemove", (ev: MouseEvent) => {
    if (!dragNode || !dragStart) return;
    const dx = ev.clientX - dragStart.x;
    const dy = ev.clientY - dragStart.y;
    if (Math.hypot(dx, dy) > 4) didDrag = true;
    const x = (ev.clientX - zoom.x) / zoom.k;
    const y = (ev.clientY - headerPad - zoom.y) / zoom.k;
    dragNode.fx = x;
    dragNode.fy = y;
  });

  document.addEventListener("mouseup", () => {
    if (dragNode && !didDrag) {
      if (shiftHeld && selectedId && dragNode.id !== selectedId) {
        secondSelectedId = dragNode.id;
        applyMultiSelectVisuals();
        showPathPanelLegacy(selectedId, dragNode.id);
      } else {
        clearMultiSelectLegacy();
        const eq = idMap.get(dragNode.id);
        const vb = dragNode.kind === "parameter" ? paramsMap.get(dragNode.id) : undefined;
        const cn = dragNode.constraintNode;

        const openTab0 = () => {
          document.querySelectorAll(".tab").forEach((b, i) => b.classList.toggle("active", i === 0));
          document.querySelectorAll(".tab-panel").forEach((p, i) => p.classList.toggle("active", i === 0));
          (window as unknown as { openDetail: () => void }).openDetail();
        };

        if (eq) {
          selectedId = dragNode.id;
          if (circleRef) setSelected(circleRef, selectedId);
          fillDetail(eq, analyzed, ir);
          openTab0();
        } else if (vb) {
          selectedId = dragNode.id;
          if (circleRef) setSelected(circleRef, selectedId);
          fillParameterDetail(vb, analyzed, ir, idMap);
          openTab0();
        } else if (cn) {
          selectedId = dragNode.id;
          if (circleRef) setSelected(circleRef, selectedId);
          fillConstraintDetail(cn);
          openTab0();
        } else if (dragNode.kind === "variable_canonical" && dragNode.variablePayload) {
          selectedId = dragNode.id;
          if (circleRef) setSelected(circleRef, selectedId);
          fillVariableDetail(dragNode.variablePayload);
          openTab0();
        }
      }
    }
    if (dragNode) {
      dragNode.fx = null;
      dragNode.fy = null;
    }
    dragNode = null;
    dragStart = null;
    didDrag = false;
    shiftHeld = false;
  });

  const runLayout = () => {
    let nodes: SimNode[];
    let links: SimLink[];
    let sampledCount: number;
    let cgNodesAdded: number;

    if (graphMode === "variables" && variableGraph) {
      const r = buildGraphVariableMode(ir, variableGraph, analyzed);
      nodes = r.nodes;
      links = r.links;
      sampledCount = r.sampledCount;
      cgNodesAdded = r.cgNodesAdded;
      const vm = variableGraph.meta.schema as string | undefined;
      statsEl.textContent = [
        `Variable graph · schema ${vm ?? "?"} · ${variableGraph.variables.length} variable nodes · ${ir.equations.length} equation nodes`,
        `Edges in view: ${sampledCount} (SHARED_INPUT capped at ${SHARED_INPUT_CAP_VARIABLE_VIEW})`,
        "Stack: Go IR + Rust analyzed + Python variable_graph → copy JSON to public/",
        analyzed ? `Analyzed v${analyzed.schema_version} (equation PageRank colors)` : "No analyzed JSON",
      ]
        .filter((s) => s.length > 0)
        .join("\n");
    } else {
      if (graphMode === "variables" && !variableGraph) {
        graphMode = "ir";
        const sel = document.getElementById("graphSource") as HTMLSelectElement | null;
        if (sel) sel.value = "ir";
      }
      const activeTypes = selectedEdgeTypes(filterState);
      const r = buildGraphMulti(ir, analyzed, activeTypes, filterState.nodeKinds, cg);
      nodes = r.nodes;
      links = r.links;
      sampledCount = r.sampledCount;
      cgNodesAdded = r.cgNodesAdded;

      const activeList = [...activeTypes];
      const paramN = ir.stats.parameter_node_count ?? parameterNodes(ir).length;
      const usesN = ir.stats.uses_parameter_edge_count;
      statsEl.textContent = [
        `IR v${ir.schema_version} · ${ir.stats.equation_count} equations · ${paramN} parameter nodes`,
        cg
          ? `CG v${cg.schema_version} · ${cg.nodes.length} constraint nodes · ${cgNodesAdded} shown`
          : "Constraint graph not loaded",
        usesN !== undefined ? `USES_PARAMETER edges in IR: ${usesN}` : "",
        `Active edge types (${activeList.length}): ${activeList.join(", ") || "none"} · showing ${sampledCount} sampled edges`,
        analyzed
          ? `Analyzed v${analyzed.schema_version} · WCC ${analyzed.weakly_connected_components}`
          : "No analyzed JSON",
        analyzed?.algorithm_scores ? "algorithm_scores: ready" : "Re-run Rust analyzer for highlight scores",
      ]
        .filter((s) => s.length > 0)
        .join("\n");
    }

    simInst?.stop();
    simInst = null;
    gEdges.selectAll("*").remove();
    gNodes.selectAll("*").remove();
    currentNodes = nodes;
    currentLinks = links;

    const prVals = nodes.map((n) => n.pr);
    const prMin = Math.min(...prVals);
    const prMax = Math.max(...prVals);

    const gradHost = select("#viz defs g.edge-dir-grads");
    gradHost.selectAll("linearGradient").remove();
    const gradSel = gradHost
      .selectAll<SVGLinearGradientElement, SimLink>("linearGradient")
      .data(links)
      .join((enter) =>
        enter.append("linearGradient").each(function () {
          const g = select(this);
          g.append("stop").attr("offset", "0%").attr("stop-color", "#f25566").attr("stop-opacity", 0.92);
          g.append("stop").attr("offset", "48%").attr("stop-color", "#c06fd8").attr("stop-opacity", 0.88);
          g.append("stop").attr("offset", "100%").attr("stop-color", "#36a8ff").attr("stop-opacity", 0.95);
        }),
      )
      .attr("id", (_, i) => `edge-dir-${i}`)
      .attr("gradientUnits", "userSpaceOnUse");

    const path = gEdges
      .selectAll("path")
      .data(links)
      .join("path")
      .attr("fill", "none")
      .attr("stroke", (_, i) => `url(#edge-dir-${i})`)
      .attr("stroke-linecap", "round")
      .attr("marker-end", "url(#arrow-flow-end)")
      .attr("stroke-opacity", 0.72)
      .attr("stroke-width", 0.62);

    const circle = gNodes
      .selectAll("circle")
      .data(nodes)
      .join("circle")
      .attr("r", (d: SimNode) => {
        const cr = CONSTRAINT_NODE_RADII[d.kind];
        if (cr !== undefined) return cr;
        return d.kind === "parameter" || d.kind === "variable_canonical" ? 3.8 : 5.5;
      })
      .attr("fill", (d: SimNode) => {
        const cc = CONSTRAINT_NODE_COLORS[d.kind];
        if (cc) return cc;
        return d.kind === "parameter" ? "#c9a84a" : prColor(d.pr, prMin, prMax);
      })
      .attr("stroke", (d: SimNode) => {
        // Regulatory scaffold nodes get a brighter stroke so they stand out
        if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") {
          return "#e2e8f0";
        }
        return "#1a2838";
      })
      .attr("stroke-width", (d: SimNode) => {
        if (d.kind === "standard_rule" || d.kind === "regulatory_body" || d.kind === "jurisdiction") {
          return 1.4;
        }
        return 0.7;
      })
      .attr("opacity", (d: SimNode) => {
        // High-count constraint nodes slightly translucent at rest to reduce visual noise
        if (
          d.kind === "edge_case" ||
          d.kind === "threshold" ||
          d.kind === "overlay" ||
          d.kind === "branch_condition" ||
          d.kind === "term_distinction" ||
          d.kind === "cross_procedure"
        ) {
          return 0.72;
        }
        return 1;
      })
      .style("cursor", "pointer")
      .style("filter", (d: SimNode) => (d.id === selectedId ? "url(#glow)" : null))
      .on("mousedown", (ev: MouseEvent, d: SimNode) => {
        ev.stopPropagation();
        didDrag = false;
        shiftHeld = ev.shiftKey;
        dragNode = d;
        dragStart = { x: ev.clientX, y: ev.clientY };
        const x = (ev.clientX - zoom.x) / zoom.k;
        const y = (ev.clientY - headerPad - zoom.y) / zoom.k;
        d.fx = x;
        d.fy = y;
      });

    circleRef = circle as Selection<SVGCircleElement, SimNode, SVGGElement, unknown>;
    pathRef = path as Selection<SVGPathElement, SimLink, SVGGElement, unknown>;

    const label = gNodes
      .selectAll("text")
      .data(nodes)
      .join("text")
      .text((d: SimNode) => nodeLabel(d))
      .attr("font-size", 5.2)
      .attr("fill", "#a8c4e8")
      .attr("dx", 8)
      .attr("dy", 2)
      .style("pointer-events", "none")
      .attr("opacity", 0.85);

    labelRef = label as Selection<SVGTextElement, SimNode, SVGGElement, unknown>;

    if (selectedId) setSelected(circleRef, selectedId);
    updateHighlightVisuals();

    simInst = forceSimulation(nodes as SimNode[])
      .force(
        "link",
        forceLink<SimNode, SimLink>(links)
          .id((d: SimNode) => d.id)
          .distance(18)
          .strength(0.14),
      )
      .force("charge", forceManyBody().strength(-42))
      .force("center", forceCenter(w / 2, h / 2))
      .force(
        "collide",
        forceCollide<SimNode>().radius((d) => {
          const cr = CONSTRAINT_NODE_RADII[d.kind];
          if (cr !== undefined) return cr + 1.5;
          return d.kind === "parameter" || d.kind === "variable_canonical" ? 6 : 10;
        }),
      );

    simInst.on("tick", () => {
      for (const l of links) {
        l._geom = linkGeometry(l);
      }
      path.attr("d", (d) => d._geom!.d);
      gradSel
        .attr("x1", (d) => d._geom!.gx1)
        .attr("y1", (d) => d._geom!.gy1)
        .attr("x2", (d) => d._geom!.gx2)
        .attr("y2", (d) => d._geom!.gy2);
      circle.attr("cx", (d: SimNode) => d.x ?? 0).attr("cy", (d: SimNode) => d.y ?? 0);
      label.attr("x", (d: SimNode) => d.x ?? 0).attr("y", (d: SimNode) => d.y ?? 0);
    });
  };

  const graphSourceSel = document.getElementById("graphSource") as HTMLSelectElement | null;
  if (graphSourceSel) {
    if (!variableGraph) {
      const opt = graphSourceSel.querySelector('option[value="variables"]');
      if (opt) {
        opt.setAttribute("disabled", "disabled");
        opt.textContent += " (missing JSON)";
      }
    }
    graphSourceSel.addEventListener("change", () => {
      graphMode = graphSourceSel.value === "variables" ? "variables" : "ir";
      runLayout();
    });
  }

  const edgeTypeCbHost = document.getElementById("edgeTypeCheckboxes")!;
  const onFilterChange = (_: GraphFilterState) => {
    runLayout();
  };
  const remountEdges = () => mountEdgeTypeFilters(edgeTypeCbHost, ir, filterState, onFilterChange);
  mountNodeKindFilters(document.getElementById("nodeKindCheckboxes")!, filterState, onFilterChange);
  mountFilterPresetBar(document.getElementById("edgeFilterPresets")!, ir, filterState, remountEdges, onFilterChange);
  remountEdges();

  runLayout();
}

type ViewMode = "legacy" | "dkg";
let currentViewMode: ViewMode = "legacy";
let legacyBooted = false;
let dkgTeardown: (() => void) | null = null;

async function switchView(mode: ViewMode): Promise<void> {
  if (mode === currentViewMode) return;
  currentViewMode = mode;
  const dkgRoot = document.getElementById("dkg-root") as HTMLElement | null;
  const legacyEls = [
    document.querySelector(".panel.controls") as HTMLElement | null,
    document.getElementById("viz") as unknown as HTMLElement | null,
    document.getElementById("detail-panel") as HTMLElement | null,
    document.getElementById("mergeModal") as HTMLElement | null,
  ];
  const legacyBtn = document.getElementById("viewModeLegacy");
  const dkgBtn = document.getElementById("viewModeDkg");
  if (mode === "dkg") {
    for (const el of legacyEls) el?.classList.add("hidden");
    if (dkgRoot) {
      dkgRoot.classList.remove("hidden");
      dkgRoot.setAttribute("aria-hidden", "false");
    }
    legacyBtn?.classList.remove("active");
    legacyBtn?.setAttribute("aria-selected", "false");
    dkgBtn?.classList.add("active");
    dkgBtn?.setAttribute("aria-selected", "true");
    if (!dkgTeardown && dkgRoot) {
      const mod = await import("./dkg/index");
      dkgTeardown = await mod.initDkgView(dkgRoot, {});
    }
  } else {
    for (const el of legacyEls) el?.classList.remove("hidden");
    if (dkgRoot) {
      dkgRoot.classList.add("hidden");
      dkgRoot.setAttribute("aria-hidden", "true");
    }
    legacyBtn?.classList.add("active");
    legacyBtn?.setAttribute("aria-selected", "true");
    dkgBtn?.classList.remove("active");
    dkgBtn?.setAttribute("aria-selected", "false");
    if (!legacyBooted) {
      legacyBooted = true;
      main().catch((e) => {
        console.error(e);
        const s = document.querySelector("#stats");
        if (s) s.textContent = String(e);
      });
    }
  }
}

function bootViewMode(): void {
  const legacyBtn = document.getElementById("viewModeLegacy");
  const dkgBtn = document.getElementById("viewModeDkg");
  legacyBtn?.addEventListener("click", () => {
    void switchView("legacy");
  });
  dkgBtn?.addEventListener("click", () => {
    void switchView("dkg");
  });
  // Default view: legacy. Boot it immediately so existing behavior is unchanged.
  legacyBooted = true;
  main().catch((e) => {
    console.error(e);
    const s = document.querySelector("#stats");
    if (s) s.textContent = String(e);
  });
  // Hash override: #view=dkg
  if (window.location.hash.includes("view=dkg")) {
    void switchView("dkg");
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", bootViewMode);
} else {
  bootViewMode();
}
