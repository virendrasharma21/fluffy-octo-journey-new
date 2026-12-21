// Staging banner + promote/discard + diff view toggle.
import type { DkgStore } from "./loader";
import type { Snapshot } from "./snapshot";

export class StagingControl {
  private banner: HTMLElement;
  private isStagingPresent = false;
  private showingStaging = false;

  constructor(
    container: HTMLElement,
    private store: DkgStore,
    private onToggle: (showStaging: boolean) => void,
  ) {
    this.banner = document.createElement("div");
    this.banner.className = "dkg-staging-banner hidden";
    this.banner.innerHTML = `
      <span class="dkg-staging-icon">\u26A0</span>
      <span class="dkg-staging-text">PREVIEWING STAGING</span>
      <div class="dkg-staging-actions">
        <button type="button" data-act="diff" class="dkg-btn">Diff</button>
        <button type="button" data-act="promote" class="dkg-btn dkg-btn-primary">Promote</button>
        <button type="button" data-act="discard" class="dkg-btn dkg-btn-danger">Discard</button>
        <button type="button" data-act="toggle" class="dkg-btn">Toggle main/staging</button>
      </div>
    `;
    container.appendChild(this.banner);
    this.banner.querySelector('[data-act="diff"]')?.addEventListener("click", () => {
      this.showDiff();
    });
    this.banner.querySelector('[data-act="promote"]')?.addEventListener("click", () => {
      void this.promote();
    });
    this.banner.querySelector('[data-act="discard"]')?.addEventListener("click", () => {
      void this.discard();
    });
    this.banner.querySelector('[data-act="toggle"]')?.addEventListener("click", () => {
      this.showingStaging = !this.showingStaging;
      this.onToggle(this.showingStaging);
    });
  }

  updateFromSnapshot(snap: Snapshot): void {
    const sf = snap.source_file ?? "";
    this.isStagingPresent = sf.includes("staging");
    if (this.isStagingPresent) {
      this.banner.classList.remove("hidden");
      this.showingStaging = true;
    } else {
      this.banner.classList.add("hidden");
      this.showingStaging = false;
    }
  }

  private async promote(): Promise<void> {
    if (!confirm("Promote staging to main? This is atomic but not reversible.")) return;
    const ok = await this.store.promoteStaging();
    if (!ok) alert("Promotion failed or server unavailable.");
  }

  private async discard(): Promise<void> {
    if (!confirm("Discard staging? All enrichment changes will be lost.")) return;
    const ok = await this.store.discardStaging();
    if (!ok) alert("Discard failed or server unavailable.");
  }

  private showDiff(): void {
    // Slice 1: placeholder diff modal. Full side-by-side diff is scoped to slice 2.
    alert(
      "Diff view is scaffolded for slice 2. Staging and main snapshots load as separate full snapshots via the toggle button.",
    );
  }
}
