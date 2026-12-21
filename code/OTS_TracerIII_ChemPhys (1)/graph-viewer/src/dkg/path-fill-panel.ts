// Panel shown when two nodes are selected (Shift+click). Displays the shortest
// path between them and lets the user inspect connecting nodes.
import type { AnyNode, Edge, Snapshot } from "./snapshot";
import type { PathResult } from "./render";

export type PathFillPanelOptions = {
  onClose?: () => void;
  onJumpNode?: (nodeId: string) => void;
  onAddEndpointsToStack?: (fromId: string, toId: string) => void;
  onAddPathToStack?: (path: PathResult) => void;
};

export class PathFillPanel {
  private root: HTMLElement;
  private content: HTMLElement;
  private headerTitle: HTMLElement;
  private visible = false;

  constructor(
    container: HTMLElement,
    private getSnapshot: () => Snapshot | null,
    private options: PathFillPanelOptions = {},
  ) {
    this.root = document.createElement("div");
    this.root.className = "dkg-path-fill-panel hidden";
    this.root.setAttribute("role", "dialog");
    this.root.setAttribute("aria-label", "Path between nodes");

    const header = document.createElement("div");
    header.className = "dkg-path-fill-header";

    this.headerTitle = document.createElement("span");
    this.headerTitle.className = "dkg-path-fill-title";
    header.appendChild(this.headerTitle);

    const close = document.createElement("button");
    close.type = "button";
    close.className = "dkg-detail-close";
    close.textContent = "\u00d7";
    close.setAttribute("aria-label", "Close path panel");
    close.addEventListener("click", () => this.close());
    header.appendChild(close);

    this.root.appendChild(header);

    this.content = document.createElement("div");
    this.content.className = "dkg-path-fill-content";
    this.root.appendChild(this.content);

    container.appendChild(this.root);
  }

  show(fromId: string, toId: string, path: PathResult | null): void {
    this.visible = true;
    this.root.classList.remove("hidden");

    const snap = this.getSnapshot();
    const fromLabel = snap ? nodeLabelById(snap, fromId) : fromId;
    const toLabel = snap ? nodeLabelById(snap, toId) : toId;

    this.headerTitle.textContent = `Path: ${fromLabel} \u2192 ${toLabel}`;
    this.content.innerHTML = "";

    if (!path || path.nodeIds.length < 2) {
      const empty = document.createElement("div");
      empty.className = "dkg-path-fill-empty";
      empty.textContent = "No connecting path found between these nodes in the visible graph.";
      this.content.appendChild(empty);
      return;
    }

    const summary = document.createElement("div");
    summary.className = "dkg-path-fill-summary";
    const hops = path.nodeIds.length - 1;
    const intermediates = path.nodeIds.length - 2;
    summary.textContent = `${hops} hop${hops !== 1 ? "s" : ""}, ${intermediates} connecting node${intermediates !== 1 ? "s" : ""}`;
    this.content.appendChild(summary);

    const edgeMap = new Map<string, Edge>();
    if (snap) {
      for (const e of snap.edges ?? []) edgeMap.set(e.edge_id, e);
    }

    const list = document.createElement("ol");
    list.className = "dkg-path-fill-list";

    for (let i = 0; i < path.nodeIds.length; i++) {
      const nodeId = path.nodeIds[i];
      const node = snap ? findNodeInSnapshot(snap, nodeId) : null;
      const isEndpoint = i === 0 || i === path.nodeIds.length - 1;

      const li = document.createElement("li");
      li.className = `dkg-path-fill-step${isEndpoint ? " endpoint" : " intermediate"}`;

      const nodeRow = document.createElement("div");
      nodeRow.className = "dkg-path-fill-node-row";

      const typeChip = document.createElement("span");
      typeChip.className = "dkg-chip";
      typeChip.textContent = node?.node_type ?? "?";
      nodeRow.appendChild(typeChip);

      const link = document.createElement("a");
      link.href = "#";
      link.className = "dkg-path-fill-node-link";
      link.textContent = node ? labelForAnyNode(node) : nodeId;
      link.addEventListener("click", (ev) => {
        ev.preventDefault();
        this.options.onJumpNode?.(nodeId);
      });
      nodeRow.appendChild(link);

      if (isEndpoint) {
        const tag = document.createElement("span");
        tag.className = "dkg-chip dkg-chip-endpoint";
        tag.textContent = i === 0 ? "start" : "end";
        nodeRow.appendChild(tag);
      }

      li.appendChild(nodeRow);

      if (i < path.edgeIds.length) {
        const edge = edgeMap.get(path.edgeIds[i]);
        if (edge) {
          const edgeRow = document.createElement("div");
          edgeRow.className = "dkg-path-fill-edge";
          edgeRow.textContent = `\u2502 ${edge.edge_type} \u2192`;
          li.appendChild(edgeRow);
        }
      }

      list.appendChild(li);
    }

    this.content.appendChild(list);

    const btnRow = document.createElement("div");
    btnRow.className = "dkg-path-fill-actions";

    const addEndpoints = document.createElement("button");
    addEndpoints.type = "button";
    addEndpoints.className = "dkg-btn";
    addEndpoints.textContent = "Add endpoints to stack";
    addEndpoints.addEventListener("click", () => {
      this.options.onAddEndpointsToStack?.(fromId, toId);
      addEndpoints.textContent = "Added";
      addEndpoints.disabled = true;
    });
    btnRow.appendChild(addEndpoints);

    if (path.nodeIds.length > 2) {
      const addAll = document.createElement("button");
      addAll.type = "button";
      addAll.className = "dkg-btn dkg-btn-primary";
      addAll.textContent = "Add path with intermediates to stack";
      addAll.addEventListener("click", () => {
        this.options.onAddPathToStack?.(path);
        addAll.textContent = "Added";
        addAll.disabled = true;
      });
      btnRow.appendChild(addAll);
    }

    this.content.appendChild(btnRow);
  }

  close(): void {
    this.visible = false;
    this.root.classList.add("hidden");
    this.content.innerHTML = "";
    this.options.onClose?.();
  }

  isOpen(): boolean {
    return this.visible;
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
