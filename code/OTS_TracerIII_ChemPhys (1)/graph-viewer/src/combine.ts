import type { EquationIR, IR } from "./types";

/** Kahn topological sort on FEEDS_INTO restricted to `funcNames`. Ties broken lexically. */
export function topoSortFeedsInto(funcNames: Set<string>, ir: IR): string[] {
  if (funcNames.size === 0) return [];
  const id2fn = new Map<string, string>();
  for (const e of ir.equations) id2fn.set(e.id, e.func_name);

  const inCount = new Map<string, number>();
  const outs = new Map<string, string[]>();
  for (const f of funcNames) {
    inCount.set(f, 0);
    outs.set(f, []);
  }

  for (const e of ir.edges) {
    if (e.edge_type !== "FEEDS_INTO") continue;
    const from = id2fn.get(e.from);
    const to = id2fn.get(e.to);
    if (!from || !to || !funcNames.has(from) || !funcNames.has(to)) continue;
    outs.get(from)!.push(to);
    inCount.set(to, (inCount.get(to) ?? 0) + 1);
  }

  const q = [...funcNames].filter((f) => (inCount.get(f) ?? 0) === 0).sort();
  const out: string[] = [];
  while (q.length > 0) {
    const u = q.shift()!;
    out.push(u);
    for (const w of outs.get(u) ?? []) {
      const c = (inCount.get(w) ?? 0) - 1;
      inCount.set(w, c);
      if (c === 0) {
        q.push(w);
        q.sort();
      }
    }
  }

  if (out.length < funcNames.size) {
    const rest = [...funcNames].filter((f) => !out.includes(f)).sort();
    out.push(...rest);
  }
  return out;
}

export function equationByFuncName(ir: IR): Map<string, EquationIR> {
  return new Map(ir.equations.map((e) => [e.func_name, e]));
}

/** Markdown report: per-layer topo blocks, then union topo for stacked RLVR-style cases. */
export function formatStackedCombinedReport(stacks: string[][], ir: IR): string {
  const fn2eq = equationByFuncName(ir);
  const lines: string[] = [];
  lines.push("# Stacked equation sets");
  lines.push("");

  for (let i = 0; i < stacks.length; i++) {
    const layer = [...new Set(stacks[i].filter(Boolean))];
    if (layer.length === 0) continue;
    const order = topoSortFeedsInto(new Set(layer), ir);
    lines.push(`## Layer ${i + 1} (${layer.length} equations)`);
    lines.push("");
    for (const fname of order) {
      const eq = fn2eq.get(fname);
      if (!eq) continue;
      lines.push(`### ${eq.human_name} — \`${fname}\``);
      lines.push("");
      lines.push(`**Formula:** ${eq.formula}`);
      if (eq.return_description) lines.push(`**Return:** ${eq.return_description}`);
      if (eq.description) lines.push(`**Description:** ${eq.description}`);
      lines.push("");
    }
  }

  const union = new Set(stacks.flat().filter(Boolean));
  if (union.size > 0) {
    const merged = topoSortFeedsInto(union, ir);
    lines.push("## Merged execution order (FEEDS_INTO over all layers)");
    lines.push("");
    let step = 1;
    for (const fname of merged) {
      const eq = fn2eq.get(fname);
      if (!eq) continue;
      lines.push(`${step}. **${eq.human_name}** (\`${fname}\`) — ${eq.formula}`);
      step++;
    }
    lines.push("");
  }

  return lines.join("\n");
}
