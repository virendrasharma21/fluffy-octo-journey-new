// Reusable provenance badge component.
import type { FieldProvenance, ProvenanceStatus } from "./snapshot";

const STATUS_LABELS: Record<ProvenanceStatus, string> = {
  verified: "verified",
  rag_grounded: "rag",
  llm_inferred: "llm",
  inconsistent: "inconsistent",
  unpopulated: "unpopulated",
};

const STATUS_ICONS: Record<ProvenanceStatus, string> = {
  verified: "\u2713",
  rag_grounded: "\u266B",
  llm_inferred: "\u26A1",
  inconsistent: "\u26A0",
  unpopulated: "\u2014",
};

export function renderProvenanceBadge(prov: FieldProvenance | null | undefined): HTMLElement {
  const el = document.createElement("button");
  el.type = "button";
  el.className = "dkg-prov-badge";
  const status: ProvenanceStatus = prov?.status ?? "unpopulated";
  el.dataset.status = status;
  el.title = prov?.source ?? STATUS_LABELS[status];
  el.innerHTML = `<span class="dkg-prov-icon">${STATUS_ICONS[status]}</span><span class="dkg-prov-label">${STATUS_LABELS[status]}</span>`;
  el.addEventListener("click", (ev) => {
    ev.stopPropagation();
    showPopover(el, prov);
  });
  return el;
}

export function overallProvenanceStatus(
  provs: (FieldProvenance | null | undefined)[],
): ProvenanceStatus {
  let hasInconsistent = false;
  let hasLlmOrUnpopulated = false;
  let hasAny = false;
  for (const p of provs) {
    if (!p) continue;
    hasAny = true;
    if (p.status === "inconsistent") hasInconsistent = true;
    else if (p.status === "llm_inferred" || p.status === "unpopulated") hasLlmOrUnpopulated = true;
  }
  if (!hasAny) return "unpopulated";
  if (hasInconsistent) return "inconsistent";
  if (hasLlmOrUnpopulated) return "llm_inferred";
  return "verified";
}

function showPopover(anchor: HTMLElement, prov: FieldProvenance | null | undefined): void {
  document.querySelectorAll(".dkg-prov-popover").forEach((n) => n.remove());
  const pop = document.createElement("div");
  pop.className = "dkg-prov-popover";
  const rect = anchor.getBoundingClientRect();
  pop.style.top = `${rect.bottom + 4}px`;
  pop.style.left = `${rect.left}px`;
  if (!prov) {
    pop.textContent = "No provenance";
  } else {
    const rows: string[] = [];
    rows.push(`<div><strong>status:</strong> ${prov.status}</div>`);
    if (prov.source) rows.push(`<div><strong>source:</strong> ${escapeHtml(prov.source)}</div>`);
    rows.push(`<div><strong>generator:</strong> ${prov.generator}</div>`);
    if (prov.model_version)
      rows.push(`<div><strong>model:</strong> ${escapeHtml(prov.model_version)}</div>`);
    if (prov.prompt_hash)
      rows.push(`<div><strong>prompt:</strong> ${escapeHtml(prov.prompt_hash.slice(0, 16))}…</div>`);
    if (prov.rag_chunk_ids && prov.rag_chunk_ids.length)
      rows.push(`<div><strong>rag chunks:</strong> ${prov.rag_chunk_ids.length}</div>`);
    if (prov.warnings && prov.warnings.length) {
      rows.push(
        `<div><strong>warnings:</strong><ul>${prov.warnings.map((w) => `<li>${escapeHtml(w)}</li>`).join("")}</ul></div>`,
      );
    }
    if (prov.citation) {
      const c = prov.citation;
      rows.push(
        `<div class="dkg-prov-cite"><strong>citation:</strong> ${escapeHtml(c.author)}, <em>${escapeHtml(c.title)}</em>${c.year ? ` (${c.year})` : ""}${c.page ? `, p.${escapeHtml(c.page)}` : ""}</div>`,
      );
    }
    pop.innerHTML = rows.join("");
  }
  const close = (e: MouseEvent) => {
    if (!pop.contains(e.target as Node)) {
      pop.remove();
      document.removeEventListener("click", close, true);
    }
  };
  document.body.appendChild(pop);
  setTimeout(() => document.addEventListener("click", close, true), 0);
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
