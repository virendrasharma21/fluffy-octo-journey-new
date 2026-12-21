// Time-travel dropdown for historical DKG snapshots.
import type { DkgStore, HistoryEntry } from "./loader";
import type { Snapshot } from "./snapshot";

export class TimeTravelControl {
  private root: HTMLElement;
  private select: HTMLSelectElement;
  private banner: HTMLElement | null = null;

  constructor(
    container: HTMLElement,
    private store: DkgStore,
    private onLoadHistorical: (snap: Snapshot, ts: string) => void,
    private onReturnToCurrent: () => void,
  ) {
    this.root = document.createElement("div");
    this.root.className = "dkg-time-travel";
    const label = document.createElement("label");
    label.textContent = "Time travel";
    label.className = "dkg-time-travel-label";
    this.root.appendChild(label);
    this.select = document.createElement("select");
    this.select.className = "dkg-filter-select";
    const opt = document.createElement("option");
    opt.value = "";
    opt.textContent = "— current —";
    this.select.appendChild(opt);
    this.select.addEventListener("change", () => {
      void this.handleChange();
    });
    this.root.appendChild(this.select);
    container.appendChild(this.root);
    void this.populate();
  }

  async populate(): Promise<void> {
    const history = await this.store.fetchHistory();
    if (!history.length) {
      this.root.classList.add("dkg-time-travel-empty");
      return;
    }
    for (const h of history) this.select.appendChild(this.optionFor(h));
  }

  private optionFor(h: HistoryEntry): HTMLOptionElement {
    const opt = document.createElement("option");
    opt.value = h.timestamp;
    const kb = Math.round(h.size_bytes / 1024);
    opt.textContent = `${h.timestamp} (${kb} KB)`;
    return opt;
  }

  private async handleChange(): Promise<void> {
    const ts = this.select.value;
    if (!ts) {
      this.removeBanner();
      this.onReturnToCurrent();
      return;
    }
    const snap = await this.store.fetchHistorical(ts);
    if (!snap) return;
    this.showBanner(ts);
    this.onLoadHistorical(snap, ts);
  }

  private showBanner(ts: string): void {
    this.removeBanner();
    const b = document.createElement("div");
    b.className = "dkg-readonly-banner";
    b.textContent = `VIEWING HISTORY — ${ts}`;
    document.body.appendChild(b);
    this.banner = b;
  }

  private removeBanner(): void {
    if (this.banner) {
      this.banner.remove();
      this.banner = null;
    }
  }
}
