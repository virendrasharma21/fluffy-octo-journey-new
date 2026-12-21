// DKG audit panel — modal that shows enrichment log entries for a node + field.
import type { AuditEntry, DkgStore, LogFileEntry } from "./loader";

export class AuditPanel {
  private root: HTMLElement;
  private content: HTMLElement;
  private entries: AuditEntry[] = [];
  private logIndex: LogFileEntry[] = [];
  private currentNodeId: string | null = null;
  private currentField: string | null = null;
  private fetchedAll = false;

  constructor(
    container: HTMLElement,
    private store: DkgStore,
  ) {
    this.root = document.createElement("div");
    this.root.className = "dkg-audit-modal hidden";
    this.root.setAttribute("role", "dialog");
    this.root.setAttribute("aria-modal", "true");
    this.root.setAttribute("aria-label", "Audit log");
    container.appendChild(this.root);

    const header = document.createElement("div");
    header.className = "dkg-audit-header";
    const title = document.createElement("h2");
    title.textContent = "Enrichment audit log";
    title.className = "dkg-audit-title";
    header.appendChild(title);

    const filterBar = document.createElement("div");
    filterBar.className = "dkg-audit-filter-bar";
    const fieldInput = document.createElement("input");
    fieldInput.type = "text";
    fieldInput.placeholder = "filter by field…";
    fieldInput.addEventListener("input", () => {
      this.currentField = fieldInput.value || null;
      this.renderEntries();
    });
    filterBar.appendChild(fieldInput);
    header.appendChild(filterBar);

    const close = document.createElement("button");
    close.type = "button";
    close.className = "dkg-audit-close";
    close.textContent = "\u00d7";
    close.addEventListener("click", () => this.close());
    header.appendChild(close);
    this.root.appendChild(header);

    this.content = document.createElement("div");
    this.content.className = "dkg-audit-content";
    this.root.appendChild(this.content);

    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && !this.root.classList.contains("hidden")) {
        this.close();
      }
    });
  }

  async open(nodeId: string): Promise<void> {
    this.currentNodeId = nodeId;
    this.root.classList.remove("hidden");
    this.content.innerHTML = '<p class="dkg-audit-loading">Loading audit log…</p>';
    if (!this.fetchedAll) {
      this.logIndex = await this.store.fetchEnrichmentLogIndex();
      const all: AuditEntry[] = [];
      for (const lf of this.logIndex) {
        const parsed = await this.store.fetchEnrichmentLogFile(lf.filename);
        all.push(...parsed);
      }
      this.entries = all;
      this.fetchedAll = true;
    }
    this.renderEntries();
  }

  close(): void {
    this.root.classList.add("hidden");
  }

  isOpen(): boolean {
    return !this.root.classList.contains("hidden");
  }

  private renderEntries(): void {
    this.content.innerHTML = "";
    const filtered = this.entries.filter((e) => {
      if (this.currentNodeId && e.node_id !== this.currentNodeId) return false;
      if (this.currentField && !e.field.includes(this.currentField)) return false;
      return true;
    });
    if (this.entries.length === 0 && !this.store.isServerAvailable()) {
      const p = document.createElement("p");
      p.className = "dkg-audit-empty";
      p.textContent = "No enrichment log available (Go server offline).";
      this.content.appendChild(p);
      return;
    }
    if (filtered.length === 0) {
      const p = document.createElement("p");
      p.className = "dkg-audit-empty";
      p.textContent = "No audit entries for this node.";
      this.content.appendChild(p);
      return;
    }
    filtered.sort((a, b) => (b.timestamp < a.timestamp ? -1 : 1));
    for (const entry of filtered) {
      this.content.appendChild(this.renderEntry(entry));
    }
  }

  private renderEntry(entry: AuditEntry): HTMLElement {
    const card = document.createElement("div");
    card.className = "dkg-audit-entry";

    const head = document.createElement("div");
    head.className = "dkg-audit-entry-head";
    head.innerHTML = `
      <span class="dkg-chip">Pass ${entry.pass}</span>
      <span class="dkg-chip">${escape(entry.node_id)}</span>
      <span class="dkg-chip">field: ${escape(entry.field)}</span>
      <span class="dkg-audit-ts">${escape(entry.timestamp)}</span>
    `;
    card.appendChild(head);

    const meta = document.createElement("div");
    meta.className = "dkg-audit-meta";
    const metaBits: string[] = [];
    if (entry.llm_model) metaBits.push(`model: ${entry.llm_model}`);
    if (entry.llm_temperature != null) metaBits.push(`temp: ${entry.llm_temperature}`);
    if (entry.cost_usd != null) metaBits.push(`cost: $${entry.cost_usd.toFixed(4)}`);
    if (entry.duration_ms != null) metaBits.push(`duration: ${entry.duration_ms}ms`);
    if (entry.action) metaBits.push(`status: ${entry.action}`);
    meta.textContent = metaBits.join("  |  ");
    card.appendChild(meta);

    if (entry.rag_query) {
      const q = document.createElement("div");
      q.className = "dkg-audit-section";
      q.innerHTML = `<strong>RAG query:</strong> ${escape(entry.rag_query)}`;
      card.appendChild(q);
    }

    if (entry.rag_chunks && entry.rag_chunks.length) {
      const det = document.createElement("details");
      const sum = document.createElement("summary");
      sum.textContent = `${entry.rag_chunks.length} RAG chunks`;
      det.appendChild(sum);
      for (const ch of entry.rag_chunks) {
        const d = document.createElement("div");
        d.className = "dkg-audit-chunk";
        d.innerHTML = `<span class="dkg-chip">${escape(ch.chunk_id)}</span> score: ${ch.score.toFixed(2)}<div class="dkg-prose">${escape(ch.text)}</div>`;
        det.appendChild(d);
      }
      card.appendChild(det);
    }

    if (entry.prompt_hash || entry.prompt_preview) {
      const det = document.createElement("details");
      const sum = document.createElement("summary");
      sum.textContent = `Prompt ${entry.prompt_hash ? `[${entry.prompt_hash.slice(0, 16)}…]` : ""}`;
      det.appendChild(sum);
      if (entry.prompt_preview) {
        const pre = document.createElement("pre");
        pre.className = "dkg-code";
        pre.textContent = entry.prompt_preview;
        det.appendChild(pre);
      }
      card.appendChild(det);
    }

    if (entry.response_hash || entry.response_preview) {
      const det = document.createElement("details");
      const sum = document.createElement("summary");
      sum.textContent = `Response ${entry.response_hash ? `[${entry.response_hash.slice(0, 16)}…]` : ""}`;
      det.appendChild(sum);
      if (entry.response_preview) {
        const pre = document.createElement("pre");
        pre.className = "dkg-code";
        pre.textContent = entry.response_preview;
        det.appendChild(pre);
      }
      card.appendChild(det);
    }

    if (entry.validation) {
      const v = document.createElement("div");
      v.className = "dkg-audit-section";
      const ok = entry.validation.passed ? "\u2713 passed" : "\u2717 failed";
      const n = entry.validation.checks?.length ?? 0;
      v.innerHTML = `<strong>Validation:</strong> ${ok} (${n} checks)`;
      card.appendChild(v);
    }

    if (entry.old_value !== undefined || entry.new_value !== undefined) {
      const det = document.createElement("details");
      const sum = document.createElement("summary");
      sum.textContent = "Old / new value";
      det.appendChild(sum);
      const pre = document.createElement("pre");
      pre.className = "dkg-code";
      pre.textContent = `OLD: ${JSON.stringify(entry.old_value, null, 2)}\nNEW: ${JSON.stringify(entry.new_value, null, 2)}`;
      det.appendChild(pre);
      card.appendChild(det);
    }

    if (entry.warnings && entry.warnings.length) {
      const w = document.createElement("div");
      w.className = "dkg-audit-warnings";
      w.innerHTML = `<strong>warnings:</strong> ${entry.warnings.map(escape).join("; ")}`;
      card.appendChild(w);
    }

    return card;
  }
}

function escape(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
