// DKG graph rendering with d3-force + zoom/pan + layout switching.
import {
  forceCenter,
  forceCollide,
  forceLink,
  forceManyBody,
  forceSimulation,
  type Simulation,
  type SimulationLinkDatum,
  type SimulationNodeDatum,
} from "d3-force";
import { select, type Selection } from "d3-selection";
import type {
  AnyNode,
  Edge,
  EdgeType,
  FieldProvenance,
  ProvenanceStatus,
  Snapshot,
  VariableNode,
} from "./snapshot";
import type { FilterResult } from "./filters";

export type LayoutMode = "force" | "sugiyama" | "tree";

interface RenderSimNode extends SimulationNodeDatum {
  id: string;
  node: AnyNode;
  radius: number;
  color: string;
  shape: NodeShape;
  provStatus: ProvenanceStatus;
  label: string;
}

interface RenderSimLink extends SimulationLinkDatum<RenderSimNode> {
  edge: Edge;
}

type NodeShape = "circle" | "rect" | "diamond";

const NODE_COLORS: Record<string, string> = {
  var: "#d946ef",
  eq: "#f97316",
  mod: "#a78bfa",
  modcluster: "#6b21a8",
  dom: "#10b981",
  conv: "#22d3ee",
  docschema: "#14b8a6",
  reg: "#6366f1",
  regbody: "#f43f5e",
  jur: "#fbbf24",
};

const PROV_BORDERS: Record<ProvenanceStatus, string> = {
  verified: "#22c55e",
  rag_grounded: "#22c55e",
  llm_inferred: "#fbbf24",
  inconsistent: "#ef4444",
  unpopulated: "#9ca3af",
};

const EDGE_STYLES: Partial<Record<EdgeType, { stroke: string; dash: string | null }>> = {
  CONFUSABLE_WITH: { stroke: "#ef4444", dash: "4 2" },
  INPUT_TO: { stroke: "#9ca3af", dash: null },
  OUTPUT_OF: { stroke: "#9ca3af", dash: null },
  FEEDS_INTO: { stroke: "#4db2ff", dash: null },
  DECOMPOSES_INTO: { stroke: "#22c55e", dash: null },
  CONSISTENCY: { stroke: "#a78bfa", dash: "2 3" },
  CONFLICTS: { stroke: "#f97316", dash: "6 3" },
};

export type PathResult = {
  nodeIds: string[];
  edgeIds: string[];
};

export type DkgRendererOptions = {
  onSelectNode?: (nodeId: string) => void;
  onMultiSelect?: (nodeIds: [string, string]) => void;
  onBatchSelect?: (nodeIds: string[]) => void;
  initialLayout?: LayoutMode;
};

export class DkgRenderer {
  private svg: Selection<SVGSVGElement, unknown, null, undefined>;
  private gRoot: Selection<SVGGElement, unknown, null, undefined>;
  private gEdges: Selection<SVGGElement, unknown, null, undefined>;
  private gNodes: Selection<SVGGElement, unknown, null, undefined>;
  private gLabels: Selection<SVGGElement, unknown, null, undefined>;
  private sim: Simulation<RenderSimNode, RenderSimLink> | null = null;
  private nodes: RenderSimNode[] = [];
  private links: RenderSimLink[] = [];
  private snapshot: Snapshot | null = null;
  private layout: LayoutMode;
  private transform = { x: 0, y: 0, k: 1 };
  private selectedNodeId: string | null = null;
  private secondSelectedNodeId: string | null = null;
  private highlightedPath: PathResult | null = null;
  private batchSelectedIds: Set<string> = new Set();
  private marqueeRect: SVGRectElement | null = null;

  constructor(
    private container: HTMLElement,
    private options: DkgRendererOptions = {},
  ) {
    this.layout = options.initialLayout ?? "force";
    this.container.innerHTML = "";
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "dkg-svg");
    svg.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    this.container.appendChild(svg);
    this.svg = select(svg);
    this.gRoot = this.svg.append("g").attr("class", "dkg-root-g");
    this.gEdges = this.gRoot.append("g").attr("class", "dkg-edges");
    this.gNodes = this.gRoot.append("g").attr("class", "dkg-nodes");
    this.gLabels = this.gRoot.append("g").attr("class", "dkg-labels");
    this.installPanZoom();
  }

  setSnapshot(snap: Snapshot, filter: FilterResult): void {
    this.snapshot = snap;
    this.buildSimData(snap, filter);
    this.renderStatic();
    this.runLayout();
  }

  updateFilter(filter: FilterResult): void {
    if (!this.snapshot) return;
    this.buildSimData(this.snapshot, filter);
    this.renderStatic();
    this.runLayout();
  }

  setLayout(layout: LayoutMode): void {
    this.layout = layout;
    this.runLayout();
  }

  getLayout(): LayoutMode {
    return this.layout;
  }

  select(nodeId: string | null): void {
    this.selectedNodeId = nodeId;
    this.secondSelectedNodeId = null;
    this.clearPathHighlight();
    this.applySelectionClasses();
  }

  getSelection(): { primary: string | null; secondary: string | null } {
    return { primary: this.selectedNodeId, secondary: this.secondSelectedNodeId };
  }

  clearMultiSelect(): void {
    this.secondSelectedNodeId = null;
    this.clearPathHighlight();
    this.applySelectionClasses();
  }

  /**
   * BFS over the current visible edges (undirected) to find the shortest path
   * between two node IDs. Returns null if no path exists.
   */
  findShortestPath(fromId: string, toId: string): PathResult | null {
    const adj = new Map<string, { neighbor: string; edgeId: string }[]>();
    for (const link of this.links) {
      const src = typeof link.source === "string" ? link.source : (link.source as RenderSimNode).id;
      const tgt = typeof link.target === "string" ? link.target : (link.target as RenderSimNode).id;
      if (!adj.has(src)) adj.set(src, []);
      if (!adj.has(tgt)) adj.set(tgt, []);
      adj.get(src)!.push({ neighbor: tgt, edgeId: link.edge.edge_id });
      adj.get(tgt)!.push({ neighbor: src, edgeId: link.edge.edge_id });
    }
    if (!adj.has(fromId) || !adj.has(toId)) return null;

    const visited = new Set<string>([fromId]);
    const parent = new Map<string, { prev: string; edgeId: string }>();
    const queue: string[] = [fromId];

    while (queue.length > 0) {
      const current = queue.shift()!;
      if (current === toId) break;
      for (const { neighbor, edgeId } of adj.get(current) ?? []) {
        if (visited.has(neighbor)) continue;
        visited.add(neighbor);
        parent.set(neighbor, { prev: current, edgeId });
        queue.push(neighbor);
      }
    }

    if (!parent.has(toId)) return null;

    const nodeIds: string[] = [];
    const edgeIds: string[] = [];
    let cur = toId;
    while (cur !== fromId) {
      nodeIds.push(cur);
      const p = parent.get(cur)!;
      edgeIds.push(p.edgeId);
      cur = p.prev;
    }
    nodeIds.push(fromId);
    nodeIds.reverse();
    edgeIds.reverse();
    return { nodeIds, edgeIds };
  }

  highlightPath(path: PathResult | null): void {
    this.highlightedPath = path;
    const pathNodeSet = new Set(path?.nodeIds ?? []);
    const pathEdgeSet = new Set(path?.edgeIds ?? []);

    this.gNodes.selectAll<SVGGElement, RenderSimNode>(".dkg-node").each(function (d) {
      select(this).classed("path-node", pathNodeSet.has(d.id));
    });
    this.gEdges.selectAll<SVGLineElement, RenderSimLink>("line").each(function (d) {
      const el = select(this);
      const onPath = pathEdgeSet.has(d.edge.edge_id);
      el.classed("path-edge", onPath);
      el.attr("stroke-width", onPath ? 2.8 : 1.2);
    });
  }

  clearPathHighlight(): void {
    this.highlightPath(null);
  }

  getBatchSelected(): string[] {
    return [...this.batchSelectedIds];
  }

  clearBatchSelect(): void {
    this.batchSelectedIds.clear();
    this.gNodes.selectAll<SVGGElement, RenderSimNode>(".dkg-node").classed("batch-selected", false);
  }

  private applyBatchClasses(): void {
    const ids = this.batchSelectedIds;
    this.gNodes.selectAll<SVGGElement, RenderSimNode>(".dkg-node").each(function (d) {
      select(this).classed("batch-selected", ids.has(d.id));
    });
  }

  private applySelectionClasses(): void {
    const primary = this.selectedNodeId;
    const secondary = this.secondSelectedNodeId;
    this.gNodes.selectAll<SVGGElement, RenderSimNode>(".dkg-node").each(function (d) {
      const el = select(this);
      el.classed("selected", d.id === primary);
      el.classed("selected-secondary", d.id === secondary);
    });
  }

  zoomToFit(): void {
    if (this.nodes.length === 0) return;
    let minX = Infinity,
      minY = Infinity,
      maxX = -Infinity,
      maxY = -Infinity;
    for (const n of this.nodes) {
      if (n.x == null || n.y == null) continue;
      if (n.x < minX) minX = n.x;
      if (n.y < minY) minY = n.y;
      if (n.x > maxX) maxX = n.x;
      if (n.y > maxY) maxY = n.y;
    }
    if (!Number.isFinite(minX)) return;
    const w = this.container.clientWidth || 800;
    const h = this.container.clientHeight || 600;
    const dx = maxX - minX || 100;
    const dy = maxY - minY || 100;
    const k = Math.min((w * 0.9) / dx, (h * 0.9) / dy, 3);
    const cx = (minX + maxX) / 2;
    const cy = (minY + maxY) / 2;
    this.transform.k = k;
    this.transform.x = w / 2 - cx * k;
    this.transform.y = h / 2 - cy * k;
    this.applyTransform();
  }

  dispose(): void {
    if (this.sim) this.sim.stop();
    this.container.innerHTML = "";
  }

  // -----------------------------------------------------------------------

  private buildSimData(snap: Snapshot, filter: FilterResult): void {
    const byId = new Map<string, AnyNode>();
    const allNodes: AnyNode[] = [
      ...(snap.variables ?? []),
      ...(snap.equations ?? []),
      ...(snap.models ?? []),
      ...(snap.model_clusters ?? []),
      ...(snap.domains ?? []),
      ...(snap.conventions ?? []),
      ...(snap.document_schemas ?? []),
      ...(snap.regulatory_rules ?? []),
      ...(snap.regulatory_bodies ?? []),
      ...(snap.jurisdictions ?? []),
    ];
    for (const n of allNodes) byId.set(n.node_id, n);

    const priorPositions = new Map<string, { x: number; y: number }>();
    for (const n of this.nodes) {
      if (n.x != null && n.y != null) priorPositions.set(n.id, { x: n.x, y: n.y });
    }

    const pr = snap.analytics?.pagerank ?? {};
    const prValues = Object.values(pr);
    const maxPr = prValues.length ? Math.max(...prValues) : 0;
    const minPr = prValues.length ? Math.min(...prValues.filter((v) => v > 0)) : 0;

    this.nodes = [];
    for (const id of filter.visibleNodeIds) {
      const node = byId.get(id);
      if (!node) continue;
      const radius = pageRankRadius(pr[id] ?? 0, minPr, maxPr);
      const color = NODE_COLORS[node.node_type] ?? "#60a5fa";
      const shape = shapeForNode(node);
      const provStatus = overallNodeProvenance(node);
      const label = labelForNode(node);
      const prior = priorPositions.get(id);
      this.nodes.push({
        id,
        node,
        x: prior?.x,
        y: prior?.y,
        radius,
        color,
        shape,
        provStatus,
        label,
      });
    }
    this.links = [];
    const nodeSet = new Set(this.nodes.map((n) => n.id));
    for (const e of snap.edges ?? []) {
      if (!filter.visibleEdgeIds.has(e.edge_id)) continue;
      if (!nodeSet.has(e.from) || !nodeSet.has(e.to)) continue;
      this.links.push({ source: e.from, target: e.to, edge: e });
    }
  }

  private renderStatic(): void {
    const linkSel = this.gEdges.selectAll<SVGLineElement, RenderSimLink>("line").data(
      this.links,
      (d) => d.edge.edge_id,
    );
    linkSel.exit().remove();
    const linkEnter = linkSel
      .enter()
      .append("line")
      .attr("class", "dkg-edge")
      .attr("stroke-width", 1.2)
      .attr("fill", "none");
    linkEnter
      .merge(linkSel)
      .attr("stroke", (d) => EDGE_STYLES[d.edge.edge_type]?.stroke ?? "#6b7280")
      .attr("stroke-dasharray", (d) => EDGE_STYLES[d.edge.edge_type]?.dash ?? "")
      .attr("data-edge-type", (d) => d.edge.edge_type);

    const nodeSel = this.gNodes.selectAll<SVGGElement, RenderSimNode>(".dkg-node").data(
      this.nodes,
      (d) => d.id,
    );
    nodeSel.exit().remove();
    const nodeEnter = nodeSel
      .enter()
      .append("g")
      .attr("class", "dkg-node")
      .on("click", (ev: MouseEvent, d) => {
        if (ev.shiftKey && this.selectedNodeId && this.selectedNodeId !== d.id) {
          this.secondSelectedNodeId = d.id;
          this.applySelectionClasses();
          this.options.onMultiSelect?.([this.selectedNodeId, d.id]);
        } else {
          this.clearMultiSelect();
          this.options.onSelectNode?.(d.id);
          this.select(d.id);
        }
      });
    nodeEnter.each(function (d) {
      const g = select(this);
      appendShape(g, d);
    });
    nodeEnter.append("title").text((d) => d.id);
    nodeSel.merge(nodeEnter).each(function (d) {
      const g = select(this);
      g.selectAll("[data-shape]").remove();
      appendShape(g, d);
    });
    this.applySelectionClasses();

    const labelSel = this.gLabels
      .selectAll<SVGTextElement, RenderSimNode>("text")
      .data(this.nodes, (d) => d.id);
    labelSel.exit().remove();
    const labelEnter = labelSel
      .enter()
      .append("text")
      .attr("class", "dkg-label")
      .attr("text-anchor", "middle")
      .attr("dy", "-0.8em")
      .style("display", this.transform.k > 1.5 ? "block" : "none");
    labelEnter.merge(labelSel).text((d) => d.label);
  }

  private runLayout(): void {
    if (this.sim) {
      this.sim.stop();
      this.sim = null;
    }
    if (this.layout === "force") {
      const sim = forceSimulation<RenderSimNode, RenderSimLink>(this.nodes)
        .force(
          "link",
          forceLink<RenderSimNode, RenderSimLink>(this.links)
            .id((d) => d.id)
            .distance(60)
            .strength(0.3),
        )
        .force("charge", forceManyBody().strength(-120))
        .force("collide", forceCollide<RenderSimNode>().radius((d) => d.radius + 2))
        .force(
          "center",
          forceCenter(this.container.clientWidth / 2, this.container.clientHeight / 2),
        )
        .alpha(0.7)
        .alphaDecay(0.04)
        .on("tick", () => this.tick());
      this.sim = sim;
    } else {
      const coords = this.layout === "sugiyama"
        ? this.snapshot?.layouts?.sugiyama ?? []
        : this.snapshot?.layouts?.tree ?? [];
      const byId = new Map(coords.map((c) => [c.node_id, c]));
      for (const n of this.nodes) {
        const c = byId.get(n.id);
        if (c) {
          n.x = c.x;
          n.y = c.y;
        } else {
          n.x ??= Math.random() * 400 + 200;
          n.y ??= Math.random() * 400 + 200;
        }
      }
      this.tick();
      this.zoomToFit();
    }
  }

  private tick(): void {
    this.gEdges
      .selectAll<SVGLineElement, RenderSimLink>("line")
      .attr("x1", (d) => (d.source as RenderSimNode).x ?? 0)
      .attr("y1", (d) => (d.source as RenderSimNode).y ?? 0)
      .attr("x2", (d) => (d.target as RenderSimNode).x ?? 0)
      .attr("y2", (d) => (d.target as RenderSimNode).y ?? 0);
    this.gNodes
      .selectAll<SVGGElement, RenderSimNode>(".dkg-node")
      .attr("transform", (d) => `translate(${d.x ?? 0},${d.y ?? 0})`);
    this.gLabels
      .selectAll<SVGTextElement, RenderSimNode>("text")
      .attr("x", (d) => d.x ?? 0)
      .attr("y", (d) => d.y ?? 0);
  }

  private installPanZoom(): void {
    const svgNode = this.svg.node();
    if (!svgNode) return;
    let dragging = false;
    let lastX = 0;
    let lastY = 0;

    let marqueeActive = false;
    let marqueeStartX = 0;
    let marqueeStartY = 0;

    svgNode.addEventListener("mousedown", (ev) => {
      if (ev.button !== 0 && ev.button !== 1) return;
      const target = ev.target as Element;
      if (target.closest(".dkg-node")) return;

      if (ev.altKey && ev.button === 0) {
        marqueeActive = true;
        const rect = svgNode.getBoundingClientRect();
        marqueeStartX = ev.clientX - rect.left;
        marqueeStartY = ev.clientY - rect.top;
        if (!this.marqueeRect) {
          this.marqueeRect = document.createElementNS("http://www.w3.org/2000/svg", "rect");
          this.marqueeRect.setAttribute("class", "dkg-marquee");
          svgNode.appendChild(this.marqueeRect);
        }
        const r = this.marqueeRect;
        r.setAttribute("x", String(marqueeStartX));
        r.setAttribute("y", String(marqueeStartY));
        r.setAttribute("width", "0");
        r.setAttribute("height", "0");
        r.style.display = "block";
        ev.preventDefault();
        return;
      }

      dragging = true;
      lastX = ev.clientX;
      lastY = ev.clientY;
    });
    window.addEventListener("mousemove", (ev) => {
      if (marqueeActive && this.marqueeRect) {
        const rect = svgNode.getBoundingClientRect();
        const cx = ev.clientX - rect.left;
        const cy = ev.clientY - rect.top;
        const x = Math.min(marqueeStartX, cx);
        const y = Math.min(marqueeStartY, cy);
        const w = Math.abs(cx - marqueeStartX);
        const h = Math.abs(cy - marqueeStartY);
        this.marqueeRect.setAttribute("x", String(x));
        this.marqueeRect.setAttribute("y", String(y));
        this.marqueeRect.setAttribute("width", String(w));
        this.marqueeRect.setAttribute("height", String(h));
        return;
      }
      if (!dragging) return;
      this.transform.x += ev.clientX - lastX;
      this.transform.y += ev.clientY - lastY;
      lastX = ev.clientX;
      lastY = ev.clientY;
      this.applyTransform();
    });
    window.addEventListener("mouseup", (ev) => {
      if (marqueeActive && this.marqueeRect) {
        marqueeActive = false;
        this.marqueeRect.style.display = "none";
        const rect = svgNode.getBoundingClientRect();
        const endX = ev.clientX - rect.left;
        const endY = ev.clientY - rect.top;
        const sx = Math.min(marqueeStartX, endX);
        const sy = Math.min(marqueeStartY, endY);
        const ex = Math.max(marqueeStartX, endX);
        const ey = Math.max(marqueeStartY, endY);

        if (ex - sx > 4 && ey - sy > 4) {
          this.batchSelectedIds.clear();
          for (const n of this.nodes) {
            if (n.x == null || n.y == null) continue;
            const screenX = n.x * this.transform.k + this.transform.x;
            const screenY = n.y * this.transform.k + this.transform.y;
            if (screenX >= sx && screenX <= ex && screenY >= sy && screenY <= ey) {
              this.batchSelectedIds.add(n.id);
            }
          }
          this.applyBatchClasses();
          if (this.batchSelectedIds.size > 0) {
            this.options.onBatchSelect?.([...this.batchSelectedIds]);
          }
        }
        return;
      }
      dragging = false;
    });
    svgNode.addEventListener(
      "wheel",
      (ev) => {
        ev.preventDefault();
        const rect = svgNode.getBoundingClientRect();
        const mx = ev.clientX - rect.left;
        const my = ev.clientY - rect.top;
        const scale = ev.deltaY < 0 ? 1.1 : 1 / 1.1;
        const newK = Math.max(0.1, Math.min(10, this.transform.k * scale));
        const ratio = newK / this.transform.k;
        this.transform.x = mx - (mx - this.transform.x) * ratio;
        this.transform.y = my - (my - this.transform.y) * ratio;
        this.transform.k = newK;
        this.applyTransform();
      },
      { passive: false },
    );
  }

  private applyTransform(): void {
    this.gRoot.attr(
      "transform",
      `translate(${this.transform.x},${this.transform.y}) scale(${this.transform.k})`,
    );
    this.gLabels
      .selectAll<SVGTextElement, RenderSimNode>("text")
      .style("display", this.transform.k > 1.5 ? "block" : "none");
  }
}

function appendShape<Datum>(
  g: Selection<SVGGElement, Datum, null, undefined>,
  d: RenderSimNode,
): void {
  const borderColor = PROV_BORDERS[d.provStatus];
  if (d.shape === "circle") {
    g.append("circle")
      .attr("data-shape", "circle")
      .attr("r", d.radius)
      .attr("fill", d.color)
      .attr("stroke", borderColor)
      .attr("stroke-width", 1.8);
  } else if (d.shape === "rect") {
    const s = d.radius * 1.8;
    g.append("rect")
      .attr("data-shape", "rect")
      .attr("x", -s / 2)
      .attr("y", -s / 2)
      .attr("width", s)
      .attr("height", s)
      .attr("fill", d.color)
      .attr("stroke", borderColor)
      .attr("stroke-width", 1.8);
  } else {
    const s = d.radius * 1.6;
    g.append("polygon")
      .attr("data-shape", "diamond")
      .attr("points", `0,${-s} ${s},0 0,${s} ${-s},0`)
      .attr("fill", d.color)
      .attr("stroke", borderColor)
      .attr("stroke-width", 1.8);
  }
}

function pageRankRadius(pr: number, minPr: number, maxPr: number): number {
  if (!pr || !maxPr) return 4;
  const lo = Math.log(Math.max(minPr, 1e-6));
  const hi = Math.log(Math.max(maxPr, 1e-5));
  if (hi <= lo) return 6;
  const t = (Math.log(pr) - lo) / (hi - lo);
  return Math.max(3, Math.min(15, 3 + t * 12));
}

function shapeForNode(node: AnyNode): NodeShape {
  if (node.node_type === "var") {
    const v = node as VariableNode;
    if (v.variable_type === "composite") return "rect";
    if (v.variable_type === "intermediate") return "diamond";
    return "circle";
  }
  if (node.node_type === "eq") return "rect";
  return "circle";
}

function overallNodeProvenance(node: AnyNode): ProvenanceStatus {
  const top = (node as { provenance?: FieldProvenance | null }).provenance ?? null;
  const extras: (FieldProvenance | null | undefined)[] = [top];
  const narrativeFields = [
    "precise_description",
    "definition_short",
    "formal_definition",
    "description",
    "function_context",
    "use_case",
  ];
  for (const f of narrativeFields) {
    const v = (node as unknown as Record<string, unknown>)[f];
    if (v && typeof v === "object" && "provenance" in (v as object)) {
      extras.push((v as { provenance: FieldProvenance | null }).provenance);
    }
  }
  let inconsistent = false;
  let amber = false;
  let any = false;
  for (const p of extras) {
    if (!p) continue;
    any = true;
    if (p.status === "inconsistent") inconsistent = true;
    else if (p.status === "llm_inferred" || p.status === "unpopulated") amber = true;
  }
  if (!any) return "unpopulated";
  if (inconsistent) return "inconsistent";
  if (amber) return "llm_inferred";
  return "verified";
}

function labelForNode(node: AnyNode): string {
  if (node.node_type === "var") return (node as VariableNode).canonical_name;
  if (node.node_type === "eq") {
    const e = node as { human_name: string | null; func_name: string };
    return e.human_name ?? e.func_name;
  }
  const n = node as { name?: string };
  return n.name ?? node.node_id;
}
