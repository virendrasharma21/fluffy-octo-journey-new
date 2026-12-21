// Stack panel UI — sits in the filter sidebar, shows active stack contents,
// lets user switch stacks, add/remove/new, export markdown, and copy.
import type { StackManager } from "./node-stack";
import type { Snapshot } from "./snapshot";

export type StackPanelOptions = {
  onJumpNode?: (nodeId: string) => void;
  getSnapshot: () => Snapshot | null;
};

export class StackPanel {
  private root: HTMLElement;
  private listEl: HTMLElement;
  private selectEl: HTMLSelectElement;
  private countEl: HTMLElement;
  private exportModal: HTMLElement | null = null;

  constructor(
    container: HTMLElement,
    private stacks: StackManager,
    private options: StackPanelOptions,
  ) {
    this.root = document.createElement("div");
    this.root.className = "dkg-stack-panel";

    const header = document.createElement("div");
    header.className = "dkg-stack-header";
    const title = document.createElement("span");
    title.className = "dkg-filter-label";
    title.textContent = "Node stack";
    header.appendChild(title);
    this.root.appendChild(header);

    const controls = document.createElement("div");
    controls.className = "dkg-stack-controls";

    this.selectEl = document.createElement("select");
    this.selectEl.className = "dkg-filter-select";
    this.selectEl.addEventListener("change", () => {
      stacks.setActive(Number(this.selectEl.value));
    });
    controls.appendChild(this.selectEl);

    const newBtn = document.createElement("button");
    newBtn.type = "button";
    newBtn.className = "dkg-btn dkg-stack-btn";
    newBtn.textContent = "+";
    newBtn.title = "New stack";
    newBtn.addEventListener("click", () => stacks.addStack());
    controls.appendChild(newBtn);

    this.countEl = document.createElement("span");
    this.countEl.className = "dkg-stack-count";
    controls.appendChild(this.countEl);

    this.root.appendChild(controls);

    this.listEl = document.createElement("div");
    this.listEl.className = "dkg-stack-list";
    this.root.appendChild(this.listEl);

    const actions = document.createElement("div");
    actions.className = "dkg-stack-actions";

    const exportBtn = document.createElement("button");
    exportBtn.type = "button";
    exportBtn.className = "dkg-btn";
    exportBtn.textContent = "Export Markdown";
    exportBtn.addEventListener("click", () => this.showExport());
    actions.appendChild(exportBtn);

    const clearBtn = document.createElement("button");
    clearBtn.type = "button";
    clearBtn.className = "dkg-btn dkg-btn-danger";
    clearBtn.textContent = "Clear";
    clearBtn.addEventListener("click", () => stacks.clearActive());
    actions.appendChild(clearBtn);

    this.root.appendChild(actions);
    container.appendChild(this.root);

    stacks.onChange(() => this.render());
    this.render();
  }

  render(): void {
    const allStacks = this.stacks.getStacks();
    const activeIdx = this.stacks.getActiveIndex();

    this.selectEl.innerHTML = "";
    for (let i = 0; i < allStacks.length; i++) {
      const opt = document.createElement("option");
      opt.value = String(i);
      opt.textContent = allStacks[i].name;
      if (i === activeIdx) opt.selected = true;
      this.selectEl.appendChild(opt);
    }

    const active = this.stacks.getActive();
    this.countEl.textContent = `${active.entries.length}`;

    this.listEl.innerHTML = "";
    if (active.entries.length === 0) {
      const empty = document.createElement("div");
      empty.className = "dkg-stack-empty";
      empty.textContent = "Click a node then press S or use 'Add to stack'";
      this.listEl.appendChild(empty);
      return;
    }

    const snap = this.options.getSnapshot();
    for (const entry of active.entries) {
      const row = document.createElement("div");
      row.className = "dkg-stack-entry";

      const label = document.createElement("a");
      label.href = "#";
      label.className = "dkg-stack-entry-label";
      label.textContent = snap ? nodeLabel(snap, entry.nodeId) : entry.nodeId;
      label.title = entry.nodeId;
      label.addEventListener("click", (ev) => {
        ev.preventDefault();
        this.options.onJumpNode?.(entry.nodeId);
      });
      row.appendChild(label);

      if (entry.addedVia !== "direct") {
        const via = document.createElement("span");
        via.className = "dkg-stack-via";
        via.textContent = entry.addedVia === "path-intermediate" ? "via" : "end";
        row.appendChild(via);
      }

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "dkg-stack-remove";
      removeBtn.textContent = "\u00d7";
      removeBtn.title = "Remove from stack";
      removeBtn.addEventListener("click", () => this.stacks.removeNode(entry.nodeId));
      row.appendChild(removeBtn);

      this.listEl.appendChild(row);
    }
  }

  showExport(): void {
    const md = this.stacks.exportMarkdown(this.options.getSnapshot());
    if (this.exportModal) this.exportModal.remove();

    const modal = document.createElement("div");
    modal.className = "dkg-stack-export-modal";

    const card = document.createElement("div");
    card.className = "dkg-stack-export-card";
    card.addEventListener("click", (e) => e.stopPropagation());

    const header = document.createElement("div");
    header.className = "dkg-stack-export-header";
    const title = document.createElement("span");
    title.textContent = "Stack Markdown";
    title.className = "dkg-card-title";
    header.appendChild(title);

    const btnRow = document.createElement("div");
    btnRow.style.display = "flex";
    btnRow.style.gap = "6px";

    const copyBtn = document.createElement("button");
    copyBtn.type = "button";
    copyBtn.className = "dkg-btn dkg-btn-primary";
    copyBtn.textContent = "Copy";
    copyBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(md);
        copyBtn.textContent = "Copied";
        setTimeout(() => { copyBtn.textContent = "Copy"; }, 1200);
      } catch { /* ignore */ }
    });
    btnRow.appendChild(copyBtn);

    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "dkg-btn";
    closeBtn.textContent = "Close";
    closeBtn.addEventListener("click", () => modal.remove());
    btnRow.appendChild(closeBtn);
    header.appendChild(btnRow);
    card.appendChild(header);

    const pre = document.createElement("pre");
    pre.className = "dkg-code dkg-stack-export-body";
    pre.textContent = md;
    card.appendChild(pre);

    modal.appendChild(card);
    modal.addEventListener("click", () => modal.remove());
    document.body.appendChild(modal);
    this.exportModal = modal;

    const escHandler = (ev: KeyboardEvent) => {
      if (ev.key === "Escape") {
        modal.remove();
        window.removeEventListener("keydown", escHandler);
      }
    };
    window.addEventListener("keydown", escHandler);
  }
}

function nodeLabel(snap: Snapshot, id: string): string {
  const collections = [
    snap.variables, snap.equations, snap.models, snap.model_clusters,
    snap.domains, snap.conventions, snap.document_schemas,
    snap.regulatory_rules, snap.regulatory_bodies, snap.jurisdictions,
  ];
  for (const col of collections) {
    if (!col) continue;
    const found = col.find((n) => n.node_id === id);
    if (found) {
      if (found.node_type === "var") return (found as { canonical_name: string }).canonical_name;
      if (found.node_type === "eq") {
        const e = found as { human_name: string | null; func_name: string };
        return e.human_name ?? e.func_name;
      }
      return (found as { name?: string }).name ?? id;
    }
  }
  return id;
}
