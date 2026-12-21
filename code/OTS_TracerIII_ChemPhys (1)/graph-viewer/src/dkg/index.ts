// DKG view entry point. The legacy viewer (main.ts) dynamically imports this
// module and calls initDkgView() when the user switches to the "DKG" view.
//
// Returns a teardown function that can be called if the view is ever torn
// down. In the current slice the legacy view simply hides; we keep the DKG
// DOM mounted so ws state, selection, and transforms survive a toggle.
import "./styles.css";
import { DkgStore, type ConnectionStatus } from "./loader";
import { DkgRenderer, type LayoutMode } from "./render";
import {
  applyFilters,
  defaultFilterState,
  deserializeFilterState,
  mountFilterPanel,
  serializeFilterState,
  type DkgFilterState,
} from "./filters";
import { DetailPanel } from "./detail-panel";
import { AuditPanel } from "./audit-panel";
import { PathFillPanel } from "./path-fill-panel";
import { StackManager, type StackEntry } from "./node-stack";
import { StackPanel } from "./stack-panel";
import { installKeyboard } from "./keyboard";
import { TimeTravelControl } from "./time-travel";
import { StagingControl } from "./staging";
import type { AnyNode, Snapshot } from "./snapshot";

export type DkgViewOptions = {
  serverBase?: string;
};

export async function initDkgView(
  container: HTMLElement,
  options: DkgViewOptions = {},
): Promise<() => void> {
  container.classList.add("dkg-root");
  container.classList.remove("hidden");
  container.innerHTML = "";

  // ----- Layout skeleton -----
  const topbar = document.createElement("div");
  topbar.className = "dkg-topbar";
  const title = document.createElement("span");
  title.className = "dkg-topbar-title";
  title.textContent = "DKG viewer";
  topbar.appendChild(title);

  const layoutSwitch = document.createElement("div");
  layoutSwitch.className = "dkg-layout-switch";
  const layoutButtons: Partial<Record<LayoutMode, HTMLButtonElement>> = {};
  for (const mode of ["force", "sugiyama", "tree"] as const) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = mode[0].toUpperCase() + mode.slice(1);
    b.addEventListener("click", () => setLayout(mode));
    layoutSwitch.appendChild(b);
    layoutButtons[mode] = b;
  }
  topbar.appendChild(layoutSwitch);

  container.appendChild(topbar);

  const filtersEl = document.createElement("div");
  filtersEl.className = "dkg-filters";
  container.appendChild(filtersEl);

  const canvasEl = document.createElement("div");
  canvasEl.className = "dkg-canvas";
  canvasEl.tabIndex = 0;
  container.appendChild(canvasEl);

  // Detail panel is appended directly to container; its own CSS sets grid-area.

  const statusBar = document.createElement("div");
  statusBar.className = "dkg-status-bar";
  statusBar.dataset.status = "static";
  statusBar.innerHTML = `
    <span class="dkg-status-label"><span class="dkg-status-dot"></span><span class="dkg-status-text">loading…</span></span>
    <span class="dkg-status-counts">0 nodes / 0 edges</span>
    <span class="dkg-status-time"></span>
    <span class="dkg-time-travel-host" style="margin-left:auto;"></span>
  `;
  container.appendChild(statusBar);

  const kbBar = document.createElement("div");
  kbBar.className = "dkg-kb-bar";
  kbBar.innerHTML = [
    "<kbd>j</kbd><kbd>k</kbd> nav",
    "<kbd>Enter</kbd> detail",
    "<kbd>a</kbd> audit",
    "<kbd>s</kbd> add to stack",
    "<kbd>Shift+click</kbd> path",
    "<kbd>Alt+drag</kbd> batch select",
    "<kbd>P</kbd> show path",
    "<kbd>X</kbd> export stack",
    "<kbd>0</kbd> fit",
    "<kbd>L</kbd>+<kbd>F</kbd>/<kbd>S</kbd>/<kbd>T</kbd> layout",
    "<kbd>1</kbd>-<kbd>5</kbd> difficulty",
    "<kbd>V</kbd><kbd>E</kbd><kbd>M</kbd> type toggle",
    "<kbd>Esc</kbd> close",
  ].map((s) => `<span class="dkg-kb-item">${s}</span>`).join("");
  container.appendChild(kbBar);

  // Staging banner (above everything else).
  const stagingHost = document.createElement("div");
  container.appendChild(stagingHost);

  // ----- State -----
  const store = new DkgStore(options.serverBase);
  let snapshot: Snapshot | null = null;
  let filterState: DkgFilterState = defaultFilterState();
  let historicalMode = false;

  // URL hash restore
  const hashMatch = window.location.hash.match(/dkgfilter=([^&]+)/);
  if (hashMatch) filterState = deserializeFilterState(hashMatch[1]);

  let selectedNodeId: string | null = null;
  let sortedNodeIds: string[] = [];

  // ----- Node stack -----
  const stackManager = new StackManager();

  // ----- Renderer -----
  const renderer = new DkgRenderer(canvasEl, {
    initialLayout: "force",
    onSelectNode: (id) => {
      selectedNodeId = id;
      pathFillPanel.close();
      closeBatchPanel();
      const node = findNode(id);
      if (node) detailPanel.show(node);
    },
    onMultiSelect: ([primaryId, secondaryId]) => {
      closeBatchPanel();
      showPathBetween(primaryId, secondaryId);
    },
    onBatchSelect: (ids) => {
      showBatchPanel(ids);
    },
  });

  // ----- Detail panel -----
  const detailPanel = new DetailPanel(
    container,
    () => snapshot,
    {
      onClose: () => {
        selectedNodeId = null;
        renderer.select(null);
      },
      onOpenAudit: (id) => {
        void auditPanel.open(id);
      },
      onJumpNode: (id) => {
        selectedNodeId = id;
        renderer.select(id);
        const node = findNode(id);
        if (node) detailPanel.show(node);
      },
      onAddToStack: (id) => {
        stackManager.addNode(id, "direct");
        showToast("Added to stack");
      },
      isInStack: (id) => stackManager.hasNode(id),
    },
  );

  // ----- Audit panel -----
  const auditPanel = new AuditPanel(container, store);

  // ----- Path fill panel -----
  const pathFillPanel = new PathFillPanel(
    container,
    () => snapshot,
    {
      onClose: () => {
        renderer.clearMultiSelect();
        renderer.clearPathHighlight();
      },
      onJumpNode: (id) => {
        selectedNodeId = id;
        renderer.select(id);
        const node = findNode(id);
        if (node) detailPanel.show(node);
      },
      onAddEndpointsToStack: (fromId, toId) => {
        stackManager.addNode(fromId, "path-endpoint");
        stackManager.addNode(toId, "path-endpoint");
        showToast("Endpoints added to stack");
      },
      onAddPathToStack: (path) => {
        const entries: StackEntry[] = path.nodeIds.map((id, i) => ({
          nodeId: id,
          addedVia: (i === 0 || i === path.nodeIds.length - 1) ? "path-endpoint" as const : "path-intermediate" as const,
        }));
        stackManager.addNodes(entries);
        showToast(`${path.nodeIds.length} nodes added to stack`);
      },
    },
  );

  function showPathBetween(fromId: string, toId: string): void {
    const path = renderer.findShortestPath(fromId, toId);
    renderer.highlightPath(path);
    pathFillPanel.show(fromId, toId, path);
  }

  // ----- Batch selection panel -----
  const batchPanel = document.createElement("div");
  batchPanel.className = "dkg-batch-panel hidden";
  batchPanel.innerHTML = `
    <div class="dkg-batch-header">
      <span class="dkg-batch-title"></span>
      <button type="button" class="dkg-detail-close" aria-label="Close">\u00d7</button>
    </div>
    <div class="dkg-batch-content"></div>
  `;
  container.appendChild(batchPanel);
  batchPanel.querySelector(".dkg-detail-close")!.addEventListener("click", closeBatchPanel);

  function showBatchPanel(ids: string[]): void {
    const titleEl = batchPanel.querySelector(".dkg-batch-title") as HTMLElement;
    const contentEl = batchPanel.querySelector(".dkg-batch-content") as HTMLElement;
    titleEl.textContent = `${ids.length} nodes selected`;
    contentEl.innerHTML = "";

    const chips = document.createElement("div");
    chips.className = "dkg-batch-chips";
    for (const id of ids) {
      const node = findNode(id);
      const chip = document.createElement("span");
      chip.className = "dkg-chip";
      chip.textContent = node ? labelForNode(node) : id;
      chip.title = id;
      chips.appendChild(chip);
    }
    contentEl.appendChild(chips);

    const actions = document.createElement("div");
    actions.className = "dkg-batch-actions";

    const addAll = document.createElement("button");
    addAll.type = "button";
    addAll.className = "dkg-btn dkg-btn-primary";
    addAll.textContent = `Add all ${ids.length} to stack`;
    addAll.addEventListener("click", () => {
      for (const id of ids) stackManager.addNode(id, "direct");
      showToast(`${ids.length} nodes added to stack`);
      addAll.textContent = "Added";
      addAll.disabled = true;
    });
    actions.appendChild(addAll);

    const clearBtn = document.createElement("button");
    clearBtn.type = "button";
    clearBtn.className = "dkg-btn";
    clearBtn.textContent = "Clear selection";
    clearBtn.addEventListener("click", closeBatchPanel);
    actions.appendChild(clearBtn);

    contentEl.appendChild(actions);
    batchPanel.classList.remove("hidden");
  }

  function closeBatchPanel(): void {
    batchPanel.classList.add("hidden");
    renderer.clearBatchSelect();
  }

  function labelForNode(node: AnyNode): string {
    if (node.node_type === "var") return (node as { canonical_name: string }).canonical_name;
    if (node.node_type === "eq") {
      const e = node as { human_name: string | null; func_name: string };
      return e.human_name ?? e.func_name;
    }
    return (node as { name?: string }).name ?? node.node_id;
  }

  // ----- Stack panel (in filters sidebar) -----
  const stackPanelHost = document.createElement("div");
  stackPanelHost.className = "dkg-stack-panel-host";
  filtersEl.appendChild(stackPanelHost);
  const _stackPanel = new StackPanel(stackPanelHost, stackManager, {
    onJumpNode: (id) => {
      selectedNodeId = id;
      renderer.select(id);
      const node = findNode(id);
      if (node) detailPanel.show(node);
    },
    getSnapshot: () => snapshot,
  });
  void _stackPanel;

  // ----- Staging control -----
  const staging = new StagingControl(stagingHost, store, async (showStaging) => {
    // For now, just reload the current snapshot; the server chooses source.
    void showStaging;
    await refreshSnapshot();
  });

  // ----- Time travel -----
  const ttHost = statusBar.querySelector(".dkg-time-travel-host") as HTMLElement;
  const timeTravel = new TimeTravelControl(
    ttHost,
    store,
    (snap, ts) => {
      historicalMode = true;
      applySnapshot(snap);
      setStatusText(`history @ ${ts}`);
    },
    () => {
      historicalMode = false;
      void refreshSnapshot();
    },
  );
  void timeTravel;

  // ----- Snapshot lifecycle -----
  function applySnapshot(snap: Snapshot): void {
    snapshot = snap;
    mountFilterPanel(filtersEl, snap, filterState, onFilterChange);
    staging.updateFromSnapshot(snap);
    recomputeAndRender();
    updateCounts();
    setStatusTime(snap.generated_at);
  }

  function recomputeAndRender(): void {
    if (!snapshot) return;
    const filter = applyFilters(snapshot, filterState);
    renderer.setSnapshot(snapshot, filter);
    sortedNodeIds = [...filter.visibleNodeIds];
    sortedNodeIds.sort();
    if (selectedNodeId) renderer.select(selectedNodeId);
  }

  function onFilterChange(): void {
    if (!snapshot) return;
    const filter = applyFilters(snapshot, filterState);
    renderer.updateFilter(filter);
    updateCounts();
    const serialized = serializeFilterState(filterState);
    const newHash = `dkgfilter=${serialized}`;
    if (window.location.hash !== `#${newHash}`) {
      history.replaceState(null, "", `#${newHash}`);
    }
  }

  function updateCounts(): void {
    if (!snapshot) return;
    const filter = applyFilters(snapshot, filterState);
    const el = statusBar.querySelector(".dkg-status-counts");
    if (el) {
      el.textContent = `${filter.visibleNodeIds.size} nodes / ${filter.visibleEdgeIds.size} edges`;
    }
  }

  function setStatusText(text: string): void {
    const el = statusBar.querySelector(".dkg-status-text");
    if (el) el.textContent = text;
  }

  function setStatusTime(ts: string): void {
    const el = statusBar.querySelector(".dkg-status-time");
    if (el) el.textContent = ts;
  }

  store.onStatusChange((s: ConnectionStatus) => {
    statusBar.dataset.status = s;
    if (s === "connected") setStatusText("live");
    else if (s === "disconnected") setStatusText("reconnecting…");
    else setStatusText("static (no server)");
  });

  async function refreshSnapshot(): Promise<void> {
    if (historicalMode) return;
    const snap = await store.loadSnapshot();
    applySnapshot(snap);
  }

  store.onSnapshotUpdate((snap) => {
    if (historicalMode) return;
    applySnapshot(snap);
    showToast("Graph updated");
  });

  // Initial load
  try {
    const snap = await store.init();
    applySnapshot(snap);
  } catch (e) {
    console.error("DKG init failed", e);
    setStatusText("load failed");
    const err = document.createElement("div");
    err.className = "dkg-prose";
    err.textContent = `Failed to load DKG snapshot: ${String(e)}`;
    canvasEl.appendChild(err);
  }

  // ----- Layout switcher state -----
  function setLayout(mode: LayoutMode): void {
    renderer.setLayout(mode);
    for (const [k, btn] of Object.entries(layoutButtons)) {
      btn?.classList.toggle("active", k === mode);
    }
  }
  setLayout("force");

  // ----- Keyboard -----
  const teardownKb = installKeyboard(container, {
    nextNode: () => navigateNode(1),
    prevNode: () => navigateNode(-1),
    panLeft: () => {
      /* handled by mouse drag; stub */
    },
    panRight: () => {
      /* stub */
    },
    zoomIn: () => {
      /* stub */
    },
    zoomOut: () => {
      /* stub */
    },
    fit: () => renderer.zoomToFit(),
    openDetail: () => {
      if (selectedNodeId) {
        const node = findNode(selectedNodeId);
        if (node) detailPanel.show(node);
      }
    },
    openAudit: () => {
      if (selectedNodeId) void auditPanel.open(selectedNodeId);
    },
    closeAll: () => {
      if (!batchPanel.classList.contains("hidden")) closeBatchPanel();
      else if (pathFillPanel.isOpen()) pathFillPanel.close();
      else if (auditPanel.isOpen()) auditPanel.close();
      else if (detailPanel.isOpen()) detailPanel.close();
    },
    setLayout: (m) => setLayout(m),
    toggleDifficulty: (tier) => {
      if (filterState.difficultyTiers.has(tier)) filterState.difficultyTiers.delete(tier);
      else filterState.difficultyTiers.add(tier);
      onFilterChange();
      // Re-mount filter panel to reflect external change.
      if (snapshot) mountFilterPanel(filtersEl, snapshot, filterState, onFilterChange);
    },
    toggleNodeType: (kind) => {
      if (filterState.nodeTypes.has(kind)) filterState.nodeTypes.delete(kind);
      else filterState.nodeTypes.add(kind);
      onFilterChange();
      if (snapshot) mountFilterPanel(filtersEl, snapshot, filterState, onFilterChange);
    },
    focusFilter: () => {
      (filtersEl.querySelector("input, select") as HTMLElement | null)?.focus();
    },
    showPath: () => {
      const sel = renderer.getSelection();
      if (sel.primary && sel.secondary) {
        showPathBetween(sel.primary, sel.secondary);
      }
    },
    addToStack: () => {
      if (selectedNodeId) {
        stackManager.addNode(selectedNodeId, "direct");
        showToast("Added to stack");
        const node = findNode(selectedNodeId);
        if (node) detailPanel.show(node);
      }
    },
    exportStack: () => {
      _stackPanel.showExport();
    },
    help: () => {
      /* handled by keyboard hint bar */
    },
    firstNode: () => {
      if (sortedNodeIds.length) selectById(sortedNodeIds[0]);
    },
    lastNode: () => {
      if (sortedNodeIds.length) selectById(sortedNodeIds[sortedNodeIds.length - 1]);
    },
  });

  function navigateNode(dir: 1 | -1): void {
    if (sortedNodeIds.length === 0) return;
    const idx = selectedNodeId ? sortedNodeIds.indexOf(selectedNodeId) : -1;
    let next = idx + dir;
    if (next < 0) next = sortedNodeIds.length - 1;
    if (next >= sortedNodeIds.length) next = 0;
    selectById(sortedNodeIds[next]);
  }

  function selectById(id: string): void {
    selectedNodeId = id;
    renderer.select(id);
    const n = findNode(id);
    if (n) detailPanel.show(n);
  }

  function findNode(id: string): AnyNode | null {
    if (!snapshot) return null;
    const all: AnyNode[] = [];
    for (const n of snapshot.variables ?? []) all.push(n);
    for (const n of snapshot.equations ?? []) all.push(n);
    for (const n of snapshot.models ?? []) all.push(n);
    for (const n of snapshot.model_clusters ?? []) all.push(n);
    for (const n of snapshot.domains ?? []) all.push(n);
    for (const n of snapshot.conventions ?? []) all.push(n);
    for (const n of snapshot.document_schemas ?? []) all.push(n);
    for (const n of snapshot.regulatory_rules ?? []) all.push(n);
    for (const n of snapshot.regulatory_bodies ?? []) all.push(n);
    for (const n of snapshot.jurisdictions ?? []) all.push(n);
    return all.find((n) => n.node_id === id) ?? null;
  }

  function showToast(msg: string): void {
    const t = document.createElement("div");
    t.className = "dkg-toast";
    t.textContent = msg;
    t.style.cssText =
      "position:fixed;bottom:40px;left:50%;transform:translateX(-50%);background:#0a121c;border:1px solid #2b3a4a;color:#dbe7f3;padding:8px 14px;border-radius:4px;z-index:60;font-size:12px;";
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 2500);
  }

  // Teardown
  return () => {
    teardownKb();
    store.dispose();
    renderer.dispose();
    container.innerHTML = "";
    container.classList.add("hidden");
  };
}
