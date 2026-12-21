// DKG detail panel — evidence cards per dkg-viewer-ui.md §4.
import type {
  AnyNode,
  EquationNode,
  ModelNode,
  Snapshot,
  VariableNode,
} from "./snapshot";
import { renderProvenanceBadge } from "./provenance-badge";

export type DetailPanelOptions = {
  onClose?: () => void;
  onOpenAudit?: (nodeId: string) => void;
  onJumpNode?: (nodeId: string) => void;
  onAddToStack?: (nodeId: string) => void;
  isInStack?: (nodeId: string) => boolean;
};

export class DetailPanel {
  private root: HTMLElement;
  private content: HTMLElement;
  private current: AnyNode | null = null;

  constructor(
    container: HTMLElement,
    private snapshot: () => Snapshot | null,
    private options: DetailPanelOptions = {},
  ) {
    this.root = document.createElement("aside");
    this.root.className = "dkg-detail-panel hidden";
    this.root.setAttribute("role", "dialog");
    this.root.setAttribute("aria-label", "DKG node detail");
    container.appendChild(this.root);

    const header = document.createElement("div");
    header.className = "dkg-detail-header";
    const close = document.createElement("button");
    close.type = "button";
    close.className = "dkg-detail-close";
    close.textContent = "\u00d7";
    close.setAttribute("aria-label", "Close detail panel");
    close.addEventListener("click", () => this.close());
    header.appendChild(close);
    this.root.appendChild(header);

    this.content = document.createElement("div");
    this.content.className = "dkg-detail-content";
    this.root.appendChild(this.content);

    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && !this.root.classList.contains("hidden")) {
        this.close();
      }
    });
  }

  show(node: AnyNode): void {
    this.current = node;
    this.render();
    this.root.classList.remove("hidden");
  }

  close(): void {
    this.root.classList.add("hidden");
    this.current = null;
    this.options.onClose?.();
  }

  isOpen(): boolean {
    return !this.root.classList.contains("hidden");
  }

  currentNode(): AnyNode | null {
    return this.current;
  }

  private render(): void {
    this.content.innerHTML = "";
    if (!this.current) return;
    const node = this.current;
    switch (node.node_type) {
      case "var":
        this.renderVariable(node as VariableNode);
        break;
      case "eq":
        this.renderEquation(node as EquationNode);
        break;
      case "mod":
        this.renderModel(node as ModelNode);
        break;
      default:
        this.renderGeneric(node);
    }

    const actionsCard = this.card("Actions");
    const stackBtn = document.createElement("button");
    stackBtn.type = "button";
    const inStack = this.options.isInStack?.(node.node_id) ?? false;
    stackBtn.className = inStack ? "dkg-btn dkg-btn-in-stack" : "dkg-btn";
    stackBtn.textContent = inStack ? "In stack" : "Add to stack";
    stackBtn.disabled = inStack;
    stackBtn.addEventListener("click", () => {
      if (this.current) {
        this.options.onAddToStack?.(this.current.node_id);
        stackBtn.textContent = "In stack";
        stackBtn.className = "dkg-btn dkg-btn-in-stack";
        stackBtn.disabled = true;
      }
    });
    actionsCard.body.appendChild(stackBtn);

    const auditBtn = document.createElement("button");
    auditBtn.type = "button";
    auditBtn.className = "dkg-btn";
    auditBtn.textContent = "Audit log";
    auditBtn.style.marginLeft = "6px";
    auditBtn.addEventListener("click", () => {
      if (this.current) this.options.onOpenAudit?.(this.current.node_id);
    });
    actionsCard.body.appendChild(auditBtn);
    this.content.appendChild(actionsCard.root);
  }

  private renderVariable(v: VariableNode): void {
    // Header
    const head = this.card(v.canonical_name || v.node_id, v.provenance);
    const chips: string[] = [v.node_id, v.variable_type];
    if (v.symbol) chips.push(v.symbol);
    if (v.economic_type) chips.push(v.economic_type);
    if (v.source_type) chips.push(v.source_type);
    if (v.unit) chips.push(v.unit);
    head.body.appendChild(this.chipRow(chips));
    if (v.domain && v.domain.length) head.body.appendChild(this.chipRow(v.domain, "domain"));
    this.content.appendChild(head.root);

    if (v.aliases && v.aliases.length) {
      const c = this.card("Aliases");
      for (const a of v.aliases) {
        const row = document.createElement("div");
        row.className = "dkg-card-row";
        row.innerHTML = `<span class="dkg-chip">${escape(a.name)}</span><span class="dkg-meta">${escape(a.kind)}</span>`;
        row.appendChild(renderProvenanceBadge(a.provenance));
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if (v.definitions && v.definitions.length) {
      const c = this.card("Definitions");
      for (const d of v.definitions) {
        const row = document.createElement("div");
        row.className = "dkg-definition";
        row.innerHTML = `<div class="dkg-prose">${escape(d.text)}</div>`;
        if (d.citation) {
          const cite = document.createElement("div");
          cite.className = "dkg-citation";
          cite.textContent = formatCitation(d.citation);
          row.appendChild(cite);
        }
        if (d.provenance) row.appendChild(renderProvenanceBadge(d.provenance));
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if (v.precise_description) {
      const c = this.card("Precise description", v.precise_description.provenance);
      c.body.appendChild(proseEl(v.precise_description.text));
      this.content.appendChild(c.root);
    }

    if (v.valid_range || v.edge_range || (v.invalid_conditions && v.invalid_conditions.length)) {
      const c = this.card("Ranges");
      if (v.valid_range)
        c.body.appendChild(kvEl("valid_range", formatRange(v.valid_range)));
      if (v.edge_range) c.body.appendChild(kvEl("edge_range", formatRange(v.edge_range)));
      if (v.invalid_conditions && v.invalid_conditions.length)
        c.body.appendChild(kvEl("invalid_conditions", v.invalid_conditions.join("; ")));
      this.content.appendChild(c.root);
    }

    if ((v.is_not && v.is_not.length) || (v.confusable_with && v.confusable_with.length)) {
      const c = this.card("Confusion surface");
      for (const isn of v.is_not ?? []) {
        const row = document.createElement("div");
        row.className = "dkg-card-row";
        row.innerHTML = `<strong>\u2260 ${escape(isn.confused_with)}</strong><div class="dkg-prose">${escape(isn.distinction)}</div>`;
        c.body.appendChild(row);
      }
      for (const cw of v.confusable_with ?? []) {
        const row = document.createElement("div");
        row.className = "dkg-card-row";
        const link = document.createElement("a");
        link.href = "#";
        link.textContent = cw.variable_id;
        link.addEventListener("click", (ev) => {
          ev.preventDefault();
          this.options.onJumpNode?.(cw.variable_id);
        });
        row.appendChild(link);
        const d = document.createElement("div");
        d.className = "dkg-prose";
        d.textContent = cw.distinction;
        row.appendChild(d);
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if ((v.components && v.components.length) || v.decomposition_depth != null) {
      const c = this.card("Decomposition");
      if (v.components && v.components.length) {
        const row = document.createElement("div");
        row.className = "dkg-chip-row";
        for (const cid of v.components) {
          const chip = document.createElement("a");
          chip.className = "dkg-chip dkg-chip-link";
          chip.href = "#";
          chip.textContent = cid;
          chip.addEventListener("click", (ev) => {
            ev.preventDefault();
            this.options.onJumpNode?.(cid);
          });
          row.appendChild(chip);
        }
        c.body.appendChild(row);
      }
      if (v.decomposition_depth != null)
        c.body.appendChild(kvEl("depth", String(v.decomposition_depth)));
      if (v.fully_expanded_atomics && v.fully_expanded_atomics.length)
        c.body.appendChild(kvEl("atomics", String(v.fully_expanded_atomics.length)));
      this.content.appendChild(c.root);
    }

    if (v.appears_in && v.appears_in.length) {
      const c = this.card("Appears in");
      for (const a of v.appears_in) {
        const row = document.createElement("div");
        row.className = "dkg-card-row";
        const link = document.createElement("a");
        link.href = "#";
        link.textContent = a.equation_id;
        link.addEventListener("click", (ev) => {
          ev.preventDefault();
          this.options.onJumpNode?.(a.equation_id);
        });
        row.appendChild(link);
        const role = document.createElement("span");
        role.className = "dkg-chip";
        role.textContent = a.role;
        row.appendChild(role);
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if (v.common_errors && v.common_errors.length) {
      const c = this.card("Common errors");
      for (const e of v.common_errors) {
        const row = document.createElement("div");
        row.className = "dkg-card-row";
        row.appendChild(proseEl(e.text));
        row.appendChild(renderProvenanceBadge(e.provenance));
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if (v.category_assignments && v.category_assignments.length) {
      const c = this.card("Categories");
      for (const ca of v.category_assignments) {
        c.body.appendChild(kvEl(ca.category, ca.rationale));
      }
      this.content.appendChild(c.root);
    }
  }

  private renderEquation(e: EquationNode): void {
    const head = this.card(e.human_name ?? e.func_name, e.provenance);
    const chips: string[] = [e.node_id, e.func_name];
    if (e.sub_domain) chips.push(e.sub_domain);
    if (e.difficulty_tier != null) chips.push(`tier ${e.difficulty_tier}`);
    head.body.appendChild(this.chipRow(chips));
    if (e.domain && e.domain.length) head.body.appendChild(this.chipRow(e.domain, "domain"));
    this.content.appendChild(head.root);

    if (e.formula || e.formal_definition) {
      const c = this.card("Formula", e.formal_definition?.provenance ?? null);
      if (e.formula) {
        const pre = document.createElement("pre");
        pre.className = "dkg-code";
        pre.textContent = e.formula;
        c.body.appendChild(pre);
      }
      if (e.formal_definition)
        c.body.appendChild(proseEl(e.formal_definition.text));
      this.content.appendChild(c.root);
    }

    if (e.definitions && e.definitions.length) {
      const c = this.card("Definitions");
      for (const d of e.definitions) {
        const row = document.createElement("div");
        row.className = "dkg-definition";
        row.appendChild(proseEl(d.text));
        if (d.citation) {
          const cite = document.createElement("div");
          cite.className = "dkg-citation";
          cite.textContent = formatCitation(d.citation);
          row.appendChild(cite);
        }
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if (e.description || e.function_context || e.use_case) {
      const c = this.card("Description");
      if (e.description) c.body.appendChild(proseEl(e.description.text));
      if (e.function_context) c.body.appendChild(proseEl(e.function_context.text));
      if (e.use_case) c.body.appendChild(proseEl(e.use_case.text));
      this.content.appendChild(c.root);
    }

    if ((e.input_variables && e.input_variables.length) || e.output_variable) {
      const c = this.card("Inputs and output");
      if (e.input_variables && e.input_variables.length) {
        const row = document.createElement("div");
        row.className = "dkg-chip-row";
        for (const iv of e.input_variables) {
          const chip = document.createElement("a");
          chip.className = "dkg-chip dkg-chip-link";
          chip.href = "#";
          chip.textContent = `${iv.param_name}: ${iv.variable_id}`;
          chip.addEventListener("click", (ev) => {
            ev.preventDefault();
            this.options.onJumpNode?.(iv.variable_id);
          });
          row.appendChild(chip);
        }
        c.body.appendChild(row);
      }
      if (e.output_variable) {
        const row = document.createElement("div");
        row.className = "dkg-card-row";
        const link = document.createElement("a");
        link.href = "#";
        link.className = "dkg-chip dkg-chip-link dkg-chip-output";
        link.textContent = `\u2192 ${e.output_variable.variable_id}`;
        link.addEventListener("click", (ev) => {
          ev.preventDefault();
          if (e.output_variable) this.options.onJumpNode?.(e.output_variable.variable_id);
        });
        row.appendChild(link);
        c.body.appendChild(row);
      }
      this.content.appendChild(c.root);
    }

    if (e.reasoning_trace && e.reasoning_trace.length) {
      const c = this.card("Reasoning trace");
      const ol = document.createElement("ol");
      for (const step of e.reasoning_trace) {
        const li = document.createElement("li");
        li.innerHTML = `<span class="dkg-chip">${escape(step.step_type)}</span> ${escape(step.description)}`;
        ol.appendChild(li);
      }
      c.body.appendChild(ol);
      this.content.appendChild(c.root);
    }

    if (e.implementations) {
      const c = this.card("Implementations");
      const impl = e.implementations;
      for (const key of ["python", "julia", "r", "rust", "wolfram"] as const) {
        const entry = impl[key];
        if (!entry) continue;
        const det = document.createElement("details");
        const sum = document.createElement("summary");
        sum.textContent = key;
        det.appendChild(sum);
        const pre = document.createElement("pre");
        pre.className = "dkg-code";
        pre.textContent = entry.code;
        det.appendChild(pre);
        c.body.appendChild(det);
      }
      this.content.appendChild(c.root);
    }

    if (e.canonical_scenarios && e.canonical_scenarios.length) {
      const c = this.card("Canonical scenarios");
      for (const s of e.canonical_scenarios) {
        const det = document.createElement("details");
        const sum = document.createElement("summary");
        sum.textContent = s.scenario_id;
        det.appendChild(sum);
        det.appendChild(proseEl(s.narrative));
        c.body.appendChild(det);
      }
      this.content.appendChild(c.root);
    }

    if (e.edge_cases && e.edge_cases.length) {
      const c = this.card("Edge cases");
      for (const ec of e.edge_cases) {
        c.body.appendChild(kvEl(ec.case_id, ec.condition_natural));
      }
      this.content.appendChild(c.root);
    }

    if (e.implicit_constraints && e.implicit_constraints.length) {
      const c = this.card("Implicit constraints");
      for (const ic of e.implicit_constraints) {
        c.body.appendChild(kvEl(ic.constraint_id, ic.constraint));
      }
      this.content.appendChild(c.root);
    }

    if (e.algorithm_scores) {
      const c = this.card("Analytics");
      const a = e.algorithm_scores;
      const entries: [string, number | null][] = [
        ["pagerank", a.pagerank],
        ["katz", a.katz],
        ["betweenness", a.betweenness_undirected],
        ["eigenvector", a.eigenvector],
        ["harmonic", a.harmonic],
        ["k_core", a.k_core],
        ["burt_brokerage", a.burt_brokerage],
        ["in_degree", a.in_degree],
        ["out_degree", a.out_degree],
      ];
      for (const [k, v] of entries) {
        if (v != null) c.body.appendChild(kvEl(k, String(v)));
      }
      this.content.appendChild(c.root);
    }
  }

  private renderModel(m: ModelNode): void {
    const head = this.card(m.name, m.provenance);
    const chips: string[] = [m.node_id];
    if (m.short_name) chips.push(m.short_name);
    if (m.model_class) chips.push(m.model_class);
    if (m.sub_domain) chips.push(m.sub_domain);
    head.body.appendChild(this.chipRow(chips));
    this.content.appendChild(head.root);

    if (m.definitions && m.definitions.length) {
      const c = this.card("Definitions");
      for (const d of m.definitions) {
        c.body.appendChild(proseEl(d.text));
      }
      this.content.appendChild(c.root);
    }

    if (m.assumptions && m.assumptions.length) {
      const c = this.card("Assumptions");
      for (const a of m.assumptions) {
        c.body.appendChild(kvEl(a.assumption_id, a.statement));
      }
      this.content.appendChild(c.root);
    }

    if (m.equations && m.equations.length) {
      const c = this.card("Equations");
      const row = document.createElement("div");
      row.className = "dkg-chip-row";
      for (const id of m.equations) {
        const chip = document.createElement("a");
        chip.className = "dkg-chip dkg-chip-link";
        chip.href = "#";
        chip.textContent = id;
        chip.addEventListener("click", (ev) => {
          ev.preventDefault();
          this.options.onJumpNode?.(id);
        });
        row.appendChild(chip);
      }
      c.body.appendChild(row);
      this.content.appendChild(c.root);
    }
  }

  private renderGeneric(node: AnyNode): void {
    const name = (node as { name?: string; canonical_name?: string }).name
      ?? (node as { canonical_name?: string }).canonical_name
      ?? node.node_id;
    const head = this.card(name, (node as { provenance?: null }).provenance ?? null);
    head.body.appendChild(this.chipRow([node.node_id, node.node_type]));
    this.content.appendChild(head.root);
    const def = (node as { definition?: { text: string } | null }).definition;
    if (def) {
      const c = this.card("Definition");
      c.body.appendChild(proseEl(def.text));
      this.content.appendChild(c.root);
    }
  }

  private card(
    title: string,
    provenance: Parameters<typeof renderProvenanceBadge>[0] = null,
  ): { root: HTMLElement; body: HTMLElement } {
    const root = document.createElement("section");
    root.className = "dkg-card";
    const header = document.createElement("div");
    header.className = "dkg-card-header";
    const h = document.createElement("h3");
    h.className = "dkg-card-title";
    h.textContent = title;
    header.appendChild(h);
    header.appendChild(renderProvenanceBadge(provenance));
    root.appendChild(header);
    const body = document.createElement("div");
    body.className = "dkg-card-body";
    root.appendChild(body);
    return { root, body };
  }

  private chipRow(items: string[], cls: string = ""): HTMLElement {
    const row = document.createElement("div");
    row.className = `dkg-chip-row ${cls}`.trim();
    for (const it of items) {
      const chip = document.createElement("span");
      chip.className = "dkg-chip";
      chip.textContent = it;
      row.appendChild(chip);
    }
    return row;
  }
}

function proseEl(text: string): HTMLElement {
  const p = document.createElement("p");
  p.className = "dkg-prose";
  p.textContent = text;
  return p;
}

function kvEl(k: string, v: string): HTMLElement {
  const row = document.createElement("div");
  row.className = "dkg-kv";
  row.innerHTML = `<dt>${escape(k)}</dt><dd>${escape(v)}</dd>`;
  return row;
}

function formatRange(r: { min: number | null; max: number | null; range_note: string | null }): string {
  const lo = r.min == null ? "-\u221e" : String(r.min);
  const hi = r.max == null ? "+\u221e" : String(r.max);
  return `[${lo}, ${hi}]${r.range_note ? ` — ${r.range_note}` : ""}`;
}

function formatCitation(c: {
  author: string;
  title: string;
  year: number | null;
  page: string | null;
}): string {
  return `${c.author}, ${c.title}${c.year ? ` (${c.year})` : ""}${c.page ? `, p.${c.page}` : ""}`;
}

function escape(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
