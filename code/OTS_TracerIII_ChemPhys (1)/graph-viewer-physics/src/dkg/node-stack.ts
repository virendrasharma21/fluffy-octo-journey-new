// Named node stacks for building test case slices from the DKG viewer.
// Each stack is an ordered list of node IDs with edge context. Stacks
// persist to localStorage and can be exported as markdown suitable for
// feeding into the RLVR case factory.
import type { AnyNode, Edge, Snapshot } from "./snapshot";

export type StackEntry = {
  nodeId: string;
  addedVia: "direct" | "path-intermediate" | "path-endpoint";
};

export type NodeStack = {
  name: string;
  entries: StackEntry[];
};

const STORAGE_KEY = "dkg-node-stacks";
const ACTIVE_IDX_KEY = "dkg-node-stacks-active";

export class StackManager {
  private stacks: NodeStack[] = [];
  private activeIdx = 0;
  private listeners: (() => void)[] = [];

  constructor() {
    this.load();
    if (this.stacks.length === 0) {
      this.stacks.push({ name: "Stack 1", entries: [] });
    }
    try {
      const idx = Number(localStorage.getItem(ACTIVE_IDX_KEY));
      if (Number.isFinite(idx) && idx >= 0 && idx < this.stacks.length) {
        this.activeIdx = idx;
      }
    } catch { /* disabled */ }
  }

  getStacks(): readonly NodeStack[] {
    return this.stacks;
  }

  getActiveIndex(): number {
    return this.activeIdx;
  }

  getActive(): NodeStack {
    return this.stacks[this.activeIdx];
  }

  setActive(idx: number): void {
    if (idx >= 0 && idx < this.stacks.length) {
      this.activeIdx = idx;
      this.notify();
    }
  }

  addStack(): void {
    this.stacks.push({ name: `Stack ${this.stacks.length + 1}`, entries: [] });
    this.activeIdx = this.stacks.length - 1;
    this.save();
    this.notify();
  }

  removeStack(idx: number): void {
    if (this.stacks.length <= 1) return;
    this.stacks.splice(idx, 1);
    if (this.activeIdx >= this.stacks.length) this.activeIdx = this.stacks.length - 1;
    this.save();
    this.notify();
  }

  renameStack(idx: number, name: string): void {
    if (this.stacks[idx]) {
      this.stacks[idx].name = name;
      this.save();
      this.notify();
    }
  }

  addNode(nodeId: string, via: StackEntry["addedVia"] = "direct"): void {
    const stack = this.getActive();
    if (stack.entries.some((e) => e.nodeId === nodeId)) return;
    stack.entries.push({ nodeId, addedVia: via });
    this.save();
    this.notify();
  }

  addNodes(entries: StackEntry[]): void {
    const stack = this.getActive();
    const existing = new Set(stack.entries.map((e) => e.nodeId));
    for (const entry of entries) {
      if (existing.has(entry.nodeId)) continue;
      existing.add(entry.nodeId);
      stack.entries.push(entry);
    }
    this.save();
    this.notify();
  }

  removeNode(nodeId: string): void {
    const stack = this.getActive();
    stack.entries = stack.entries.filter((e) => e.nodeId !== nodeId);
    this.save();
    this.notify();
  }

  clearActive(): void {
    this.getActive().entries = [];
    this.save();
    this.notify();
  }

  hasNode(nodeId: string): boolean {
    return this.getActive().entries.some((e) => e.nodeId === nodeId);
  }

  onChange(fn: () => void): void {
    this.listeners.push(fn);
  }

  /** Generate markdown for the active stack, suitable as RLVR case seed. */
  exportMarkdown(snap: Snapshot | null): string {
    const stack = this.getActive();
    if (stack.entries.length === 0) return `# ${stack.name}\n\n_Empty stack._\n`;

    const lines: string[] = [`# ${stack.name}`, ""];
    lines.push(`> ${stack.entries.length} nodes selected from DKG`);
    lines.push("");

    const edgeMap = new Map<string, Edge>();
    if (snap) {
      for (const e of snap.edges ?? []) edgeMap.set(e.edge_id, e);
    }

    const nodeIds = new Set(stack.entries.map((e) => e.nodeId));

    lines.push("## Nodes", "");
    for (const entry of stack.entries) {
      const node = snap ? findNodeInSnapshot(snap, entry.nodeId) : null;
      const label = node ? labelForAnyNode(node) : entry.nodeId;
      const type = node?.node_type ?? "?";
      const via = entry.addedVia !== "direct" ? ` _(${entry.addedVia})_` : "";
      lines.push(`- **${label}** \`${entry.nodeId}\` [${type}]${via}`);

      if (node) {
        const desc = getNodeDescription(node);
        if (desc) lines.push(`  > ${desc}`);
      }
    }

    const internalEdges: Edge[] = [];
    if (snap) {
      for (const e of snap.edges ?? []) {
        if (nodeIds.has(e.from) && nodeIds.has(e.to)) {
          internalEdges.push(e);
        }
      }
    }

    if (internalEdges.length > 0) {
      lines.push("", "## Internal edges", "");
      for (const e of internalEdges) {
        const fromLabel = snap ? nodeLabelById(snap, e.from) : e.from;
        const toLabel = snap ? nodeLabelById(snap, e.to) : e.to;
        lines.push(`- ${fromLabel} **--${e.edge_type}-->** ${toLabel}`);
      }
    }

    lines.push("", "---", `_Generated from DKG viewer stack "${stack.name}"_`);
    return lines.join("\n");
  }

  private save(): void {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.stacks));
      localStorage.setItem(ACTIVE_IDX_KEY, String(this.activeIdx));
    } catch {
      /* quota or disabled */
    }
  }

  private load(): void {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) this.stacks = parsed;
      }
    } catch {
      /* corrupt or disabled */
    }
  }

  private notify(): void {
    for (const fn of this.listeners) fn();
  }
}

function findNodeInSnapshot(snap: Snapshot, id: string): AnyNode | null {
  const collections: (AnyNode[] | undefined)[] = [
    snap.variables, snap.equations, snap.models, snap.model_clusters,
    snap.domains, snap.conventions, snap.document_schemas,
    snap.regulatory_rules, snap.regulatory_bodies, snap.jurisdictions,
  ];
  for (const col of collections) {
    if (!col) continue;
    const found = col.find((n) => n.node_id === id);
    if (found) return found;
  }
  return null;
}

function labelForAnyNode(node: AnyNode): string {
  if (node.node_type === "var") return (node as { canonical_name: string }).canonical_name;
  if (node.node_type === "eq") {
    const e = node as { human_name: string | null; func_name: string };
    return e.human_name ?? e.func_name;
  }
  return (node as { name?: string }).name ?? node.node_id;
}

function nodeLabelById(snap: Snapshot, id: string): string {
  const node = findNodeInSnapshot(snap, id);
  return node ? labelForAnyNode(node) : id;
}

function getNodeDescription(node: AnyNode): string | null {
  if (node.node_type === "var") {
    const v = node as { precise_description?: { text: string } | null };
    return v.precise_description?.text ?? null;
  }
  if (node.node_type === "eq") {
    const e = node as { description?: { text: string } | null; formula?: string | null };
    return e.description?.text ?? e.formula ?? null;
  }
  const g = node as { definition?: { text: string } | null };
  return g.definition?.text ?? null;
}
