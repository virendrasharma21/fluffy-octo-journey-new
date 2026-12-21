import type { Analyzed } from "./types";

export type HighlightAlgorithmId =
  | "none"
  | "pagerank"
  | "katz"
  | "betweenness_undirected"
  | "out_degree"
  | "in_degree";

const LABELS: Record<Exclude<HighlightAlgorithmId, "none">, string> = {
  pagerank: "PageRank (slice: pagerank)",
  katz: "Katz centrality",
  betweenness_undirected: "Betweenness (undir. FEEDS_INTO)",
  out_degree: "Out-degree (feeds hub)",
  in_degree: "In-degree (fed hub)",
};

export function algorithmLabels(): { id: HighlightAlgorithmId; label: string }[] {
  const out: { id: HighlightAlgorithmId; label: string }[] = [{ id: "none", label: "None (full brightness)" }];
  (Object.keys(LABELS) as (keyof typeof LABELS)[]).forEach((id) => {
    out.push({ id, label: LABELS[id] });
  });
  return out;
}

/** Resolve score map for an algorithm; falls back to flat analyzed fields on older JSON. */
export function scoresFor(analyzed: Analyzed | null, id: HighlightAlgorithmId): Record<string, number> | null {
  if (!analyzed || id === "none") return null;
  const as = analyzed.algorithm_scores;
  if (as) {
    switch (id) {
      case "pagerank":
        return as.pagerank;
      case "katz":
        return as.katz;
      case "betweenness_undirected":
        return as.betweenness_undirected;
      case "out_degree":
        return as.out_degree;
      case "in_degree":
        return as.in_degree;
      default:
        return null;
    }
  }
  if (id === "pagerank") return analyzed.pagerank;
  if (id === "in_degree") return recordFromIntMap(analyzed.in_degree);
  if (id === "out_degree") return recordFromIntMap(analyzed.out_degree);
  return null;
}

function recordFromIntMap(m: Record<string, number> | undefined): Record<string, number> | null {
  if (!m) return null;
  const o: Record<string, number> = {};
  for (const [k, v] of Object.entries(m)) o[k] = Number(v);
  return o;
}

export function topNByScore(scores: Record<string, number>, n: number): Set<string> {
  const nn = Math.max(1, Math.floor(n));
  const entries = Object.entries(scores).sort((a, b) => b[1] - a[1]);
  const set = new Set<string>();
  for (let i = 0; i < Math.min(nn, entries.length); i++) set.add(entries[i][0]);
  return set;
}
