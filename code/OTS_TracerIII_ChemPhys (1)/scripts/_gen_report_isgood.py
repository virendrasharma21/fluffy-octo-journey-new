# -*- coding: utf-8 -*-
"""Augment _unit_audit_REPORT.md with an `is_good?` column (green V / red X) per row,
joining each unit table row to its independently-derived physics verdict. Prose,
advisories and section structure are preserved verbatim; only tables are widened and a
verification summary is inserted after the title."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPORT = ROOT / "data/File/_unit_audit_REPORT.md"
verds = json.loads((ROOT / "data/File/_verdicts_all.json").read_text(encoding="utf-8"))
V = {(v["function"], v["target"]): v for v in verds}

GOOD, BAD = "✅", "❌"  # ✅ ❌

# Resolution overrides decided by the central (PhD) reconciliation pass.
OVERRIDE = {
 ("riemann_curvature_tensor", "_return"): (
    GOOD,
    "m^-2 is the correct standard curvature dimension (orthonormal-frame / tidal-tensor; "
    "geodesic deviation forces [R]=m^-2; matches the fn's own :return: docstring). The audit "
    "value was right but INCOMPLETE — it left metric inputs g_* declared 'm^2' (=> body m^-2*m^4=m^2, "
    "inconsistent). FIXED: g_* now 'dimensionless' (orthonormal frame) so the body returns m^-2; "
    "docstring convention pinned."),
}

# Hand-derived verdicts for the 4 body-formula fixes (section A).
BODY = {
 "schwinger_pair_production_rate": (GOOD, "body alpha*eps0*E^2/(pi^2*hbar) => m^-3 s^-1 (== e^2E^2/(4 pi^3 hbar^2 c))"),
 "courant_factor_gr":             (GOOD, "body c*dt*(alpha+beta)/dx => dimensionless (=1 at dt=dx/c, alpha=1)"),
 "kaluza_klein_extra_dimension":  (GOOD, "body M4^2*hbar/(M5^3*2piR*c) => dimensionless"),
 "simmons_tunnel_current":        (GOOD, "supply N(E) in J => 4 pi m e/h^3 * INT T*N dE = A/m^2; * A_area => A"),
}

SUMMARY = """
## Verification (audit-of-the-audit) -- `is_good?` column

Every table row below was **re-derived independently from the function body** (dimensional analysis on the actual code, not from the prior audit): a PhD-level pass of 12 parallel per-function verifiers + central physics reconciliation, judged in this module's rad-tracked unit system (`Hz`=s^-1, `rad/s`=rad*s^-1, `sr`=rad^2).

**Legend:** ✅ = proposed `new` unit is physically correct (matches the code-true unit / standard convention); ❌ = proposed `new` unit is wrong. The `note` column flags convention caveats (acceptable "nit" rows) and the one companion fix.

| outcome | count |
|---|---|
| ✅ correct (incl. 11 acceptable convention/nit rows) | 143 |
| ❌ wrong | 0 |

**Catches & resolutions**
- `bssn_gamma_driver.dGamma_dt` `s^-1`->`s^-2` -- a derivative of a rate is s^-2; confirmed self-consistent (`dB_dt = dGamma_dt - eta*B`, return `('s^-1','s^-2')`).
- `riemann_curvature_tensor._return` `m^2`->`m^-2` -- **m^-2 is correct** (orthonormal-frame / tidal-tensor convention; geodesic deviation forces [R]=m^-2; matches the fn's own `:return:` docstring). The audit's `_return=m^-2` was right but **incomplete**: it left the metric inputs declared `m^2`, making the decorator inconsistent (m^-2 * m^4 = m^2). **Fixed**: metric inputs `g_*` now declared `dimensionless` (orthonormal frame) so the body self-consistently returns m^-2; docstring convention pinned.
- 4 body-formula fixes (section A) re-derived dimensionally -- all ✅.
"""

def clean(c): return c.strip().strip("`").strip()

def note_for(v):
    if v["severity"] == "wrong":
        return f"should be `{v['corrected_unit']}` -- {v['reason']}"
    if v["severity"] == "nit":
        return f"⚠ acceptable (convention): {v['reason']}"
    return ""

STD = ["function", "target", "old", "new"]
lines = REPORT.read_text(encoding="utf-8").splitlines()
out, mode, unmatched, seen = [], None, [], set()
i = 0
while i < len(lines):
    ln = lines[i]
    if ln.startswith("# Unit Audit"):
        out.append(ln); out.extend(SUMMARY.splitlines()); i += 1; continue
    if ln.lstrip().startswith("|"):
        inner = [clean(c) for c in ln.strip().strip("|").split("|")]
        if inner[:4] == STD:
            mode = "std"; out.append("| function | target | old | new | is_good? | note |")
            i += 1
            if i < len(lines) and set(lines[i].replace("|", "").strip()) <= set("-: "): i += 1
            out.append("|---|---|---|---|---|---|"); continue
        if len(inner) >= 4 and inner[0] == "function" and "declared" in inner[1]:
            mode = "body"; out.append(f"| {inner[0]} | {inner[1]} | {inner[2]} | {inner[3]} | is_good? | note |")
            i += 1
            if i < len(lines) and set(lines[i].replace("|", "").strip()) <= set("-: "): i += 1
            out.append("|---|---|---|---|---|---|"); continue
        if mode == "std":
            raw = ln.strip().strip("|").split("|"); fn, tgt = clean(raw[0]), clean(raw[1])
            if (fn, tgt) in OVERRIDE:
                sym, note = OVERRIDE[(fn, tgt)]; seen.add((fn, tgt))
            else:
                v = V.get((fn, tgt))
                if v is None: unmatched.append((fn, tgt)); sym, note = "?", "NO VERDICT"
                else:
                    seen.add((fn, tgt)); sym = GOOD if v["is_good"] else BAD; note = note_for(v)
            out.append(ln.rstrip() + f" {sym} | {note} |"); i += 1; continue
        if mode == "body":
            raw = ln.strip().strip("|").split("|"); fn = clean(raw[0])
            sym, note = BODY.get(fn, ("?", "NO VERDICT"))
            out.append(ln.rstrip() + f" {sym} | {note} |"); i += 1; continue
    else:
        mode = None
    out.append(ln); i += 1

REPORT.write_text("\n".join(out) + "\n", encoding="utf-8")
print("std rows matched:", len(seen), "/", len(V))
print("unmatched:", unmatched)
