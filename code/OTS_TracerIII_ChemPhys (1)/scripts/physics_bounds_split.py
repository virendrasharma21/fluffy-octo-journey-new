"""Split the bounds-review work into per-domain packets, and merge the results back.

Phase B hands each physics domain to a reviewer that has to judge bounds against the
function's actual physics. A packet carries everything needed to make that judgement and
nothing else: the signature, what the function computes, its `dynamical_uses` (the
scenarios the band must cover), and for each parameter the code-true unit, the current
[min, max] with its provenance, and the parameter's own description.

Two provenance classes need opposite treatment and are labelled so the reviewer can tell
them apart:

  param-doc           a range lifted from the description. VERIFY, do not assume: the
                      extractor has a known failure mode where the range in the sentence
                      describes a DIFFERENT quantity -- `A_target` bound to [0.4, 0.5]
                      because the text read "Z/A ~ 0.4-0.5", `beta` bound to [5, 40]
                      because the text quoted the Lorentz factor.
  quantity-kind-floor a broad SI band for the quantity kind, carrying no knowledge of this
  general-wide        equation at all. NARROW to the physics, unless the equation really
                      is general, in which case wide is correct and should stay.

Usage:
    python scripts/physics_bounds_split.py --emit      # write packets
    python scripts/physics_bounds_split.py --merge     # fold reviewed packets back
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DOMAINS = ROOT / "data" / "File" / "_physics_input_domain.json"
PACKETS = ROOT / "data" / "File" / "_bounds_packets"
REVIEWED = ROOT / "data" / "File" / "_bounds_reviewed"

# Domains with few functions are folded into a neighbour so no packet is trivially small.
MERGE_INTO = {
    "Special Relativity": "General Relativity",
    "Topological Matter": "Condensed Matter Physics",
    "Black Hole Thermodynamics": "General Relativity",
    "Nonlinear Dynamics": "Computational Physics",
    "Plasma Physics": "Magnetohydrodynamics",
}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def corpus_meta() -> dict[str, dict[str, Any]]:
    src = CORPUS.read_text(encoding="utf-8")
    out: dict[str, dict[str, Any]] = {}
    for n in ast.parse(src).body:
        if not isinstance(n, ast.FunctionDef) or n.name.startswith("_"):
            continue
        doc = ast.get_docstring(n) or ""

        def fld(k: str) -> str:
            m = re.search(rf"^\s*{k}:\s*(.*?)\s*$", doc, re.M)
            return m.group(1) if m else ""
        raw = fld("domain")
        try:
            doms = ast.literal_eval(raw) if raw.startswith("[") else [raw]
        except Exception:
            doms = [raw]
        out[n.name] = {
            "signature": f"{n.name}({', '.join(a.arg for a in n.args.args)})",
            "domains": [str(x) for x in doms if x] or ["Other Physics"],
            "function": fld("function")[:1200],
            "dynamical_uses": fld("dynamical_uses")[:1800],
            "param_docs": dict(re.findall(
                r'^\s*:param\s+([A-Za-z_]\w*)\s*:\s*"?(.*?)"?\s*$', doc, re.M)),
        }
    return out


def emit() -> int:
    PACKETS.mkdir(parents=True, exist_ok=True)
    domains = json.loads(DOMAINS.read_text(encoding="utf-8"))
    meta = corpus_meta()
    buckets: defaultdict[str, list[dict]] = defaultdict(list)
    st: Counter = Counter()

    for fname, idom in domains.items():
        m = meta.get(fname)
        if not m:
            continue
        dom = m["domains"][0]
        dom = MERGE_INTO.get(dom, dom)
        params = []
        for p, spec in (idom.get("params") or {}).items():
            if spec.get("role") != "input":
                continue
            prov = (spec.get("bounds_from") or "").split("+")[0]
            params.append({
                "name": p,
                "unit": spec.get("unit"),
                "current": [spec.get("min"), spec.get("max")],
                "provenance": prov,
                "action": ("VERIFY" if prov in ("param-doc", "reviewer")
                           else "NARROW" if prov in ("quantity-kind-floor", "general-wide",
                                                     "variable-node-exclusive")
                           else "SET"),
                "integer": bool(spec.get("integer")),
                "description": (m["param_docs"].get(p) or "")[:350],
            })
            st[prov] += 1
        if not params:
            continue
        buckets[dom].append({
            "function": fname,
            "signature": m["signature"],
            "computes": m["function"][:600],
            "dynamical_uses": m["dynamical_uses"][:900],
            "params": params,
        })

    # Chunked: a whole domain runs to 2 MB, which no single reviewer context can hold and
    # judge carefully. 40 functions per chunk keeps each file around 100 kB, small enough
    # that the reviewer reads it once and spends its attention on the physics.
    CHUNK = 40
    total_chunks = 0
    for dom, items in sorted(buckets.items()):
        parts = [items[i:i + CHUNK] for i in range(0, len(items), CHUNK)]
        for i, part in enumerate(parts):
            p = PACKETS / f"{slug(dom)}_{i:02d}.json"
            p.write_text(json.dumps({"domain": dom, "chunk": i, "of": len(parts),
                                     "functions": part}, indent=1, ensure_ascii=False),
                         encoding="utf-8")
        npar = sum(len(f["params"]) for f in items)
        total_chunks += len(parts)
        print(f"   {slug(dom):36s} {len(items):4d} fn {npar:5d} par -> {len(parts)} chunks")
    print(f"\n{len(buckets)} domains, {total_chunks} chunks -> {PACKETS}")
    print("provenance mix:", dict(st))
    return 0


def _known_good_inputs() -> dict[tuple[str, str], list[float]]:
    """Every (function, param) value that has actually produced working ground truth.

    This is the one piece of hard evidence available about what a bound MUST admit: the
    value ran, the solver returned a finite result, and the case was built on it. A
    reviewed band that excludes such a value is wrong no matter how good its physics
    argument sounds -- over-narrowing is the failure mode that silently makes legitimate
    cases unbuildable, and it is exactly what the domain reviewers did in 12 places
    (a concordance Omega prior excluding Omega_m = 0.54; a stellar-scale dynamo band
    excluding the 4.5 cm liquid-sodium laboratory experiment)."""
    out: dict[tuple[str, str], list[float]] = defaultdict(list)
    for gp in (ROOT / "data" / "rlvr_physics").rglob("ground_truth.json"):
        try:
            g = json.loads(gp.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        for s in g.get("steps", []):
            fn = s.get("func_name")
            for k, v in (s.get("inputs_used") or {}).items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    out[(fn, k.lower())].append(float(v))
    return out


def merge() -> int:
    """Fold reviewed packets back. A reviewer entry must give min/max and a reason;
    anything malformed, non-finite or inverted is refused rather than written. A band
    that would exclude a value known to produce working GT is WIDENED to admit it."""
    domains = json.loads(DOMAINS.read_text(encoding="utf-8"))
    known = _known_good_inputs()
    applied = refused = widened = 0
    reasons: list[str] = []
    widen_log: list[str] = []
    for p in sorted(REVIEWED.glob("*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            reasons.append(f"{p.name}: unreadable ({exc})")
            continue
        for fname, pmap in (data.get("functions") or {}).items():
            spec_all = (domains.get(fname) or {}).get("params") or {}
            for pname, entry in (pmap or {}).items():
                spec = spec_all.get(pname)
                if spec is None:
                    refused += 1; reasons.append(f"{fname}.{pname}: not a parameter"); continue
                lo, hi = entry.get("min"), entry.get("max")
                if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
                    refused += 1; reasons.append(f"{fname}.{pname}: non-numeric"); continue
                lo, hi = float(lo), float(hi)
                if lo != lo or hi != hi or lo >= hi or abs(lo) == float("inf") or abs(hi) == float("inf"):
                    refused += 1; reasons.append(f"{fname}.{pname}: bad interval [{lo},{hi}]"); continue
                # Widen to admit any value that has demonstrably produced working GT.
                # 5% margin so the value is inside the band, not sitting on its edge.
                hits = known.get((fname, pname.lower())) or []
                out = [v for v in hits if not (lo <= v <= hi)]
                if out:
                    nlo, nhi = min(lo, min(out)), max(hi, max(out))
                    # Margin must be MULTIPLICATIVE and sign-preserving. An additive 5% of
                    # the span sends the floor of a wide positive band far below zero --
                    # it produced a negative carrier density, a negative length and a
                    # negative chirp mass, each of which is worse than the over-narrow
                    # band being repaired. A band that started non-negative stays so.
                    nlo = nlo * 0.95 if nlo > 0 else nlo * 1.05 if nlo < 0 else nlo
                    nhi = nhi * 1.05 if nhi > 0 else nhi * 0.95 if nhi < 0 else nhi
                    if lo >= 0:
                        nlo = max(nlo, 0.0)
                    if nlo >= nhi:
                        nhi = nlo + abs(nlo) * 0.1 + 1e-300
                    widen_log.append(f"{fname}.{pname}: [{lo:g},{hi:g}] -> [{nlo:g},{nhi:g}] "
                                     f"to admit GT value(s) {sorted(set(out))[:3]}")
                    lo, hi = nlo, nhi
                    widened += 1
                spec["min"], spec["max"] = lo, hi
                src = (spec.get("bounds_from") or "?").split("+")[0]
                spec["bounds_from"] = f"{src}+reviewed"
                if entry.get("reason"):
                    spec["note"] = str(entry["reason"])[:240]
                applied += 1
    DOMAINS.write_text(json.dumps(domains, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"applied {applied} reviewed bounds, refused {refused}, widened {widened}")
    for w in widen_log:
        print("   WIDENED", w)
    for r in reasons[:20]:
        print("   -", r)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--emit", action="store_true")
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    raise SystemExit(emit() if a.emit else merge() if a.merge else 0)
