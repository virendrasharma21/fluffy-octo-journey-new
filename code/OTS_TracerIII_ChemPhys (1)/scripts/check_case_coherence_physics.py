#!/usr/bin/env python3
"""Deterministic physical-coherence checker for physics RLVR cases.

Detects GT-integrity defects where a case states the SAME physical degree of
freedom two inconsistent ways -- e.g. a source speed given both as a velocity
`v` and a Lorentz factor `gamma` that violate gamma = 1/sqrt(1-(v/c)^2) (the
case_39 defect), or a radius and a diameter that violate d = 2r.

It is organised as a REGISTRY OF QUANTITY FAMILIES. Each family lists members
(name predicate + a map to a common canonical value) related by a relationship
that holds *unconditionally*. A case is flagged when, within one family, two
inputs map to canonical values that DISAGREE beyond tolerance -- either

  INPUT-COHERENCE  -- in the `inputs` dict (two distinct parametrisations of one
                      quantity that disagree), or
  CROSS-STEP       -- across steps' `inputs_used` (two steps consume different
                      values of the family's quantity -> two different sources).

Only relationships with NO hidden dependence on another DOF are included:
  * speed:      v <-> beta <-> gamma      (gamma = 1/sqrt(1-(v/c)^2))
  * size:       radius <-> diameter       (d = 2r)
  * mass/rest-energy: mass <-> REST energy (E0 = m c^2) -- REST energy ONLY.
                      Total energy is E = gamma*m*c^2, so a generic/total `energy`
                      is NOT coupled to mass (it needs gamma too).
  * frequency:  frequency <-> period <-> angular-frequency  (T = 1/f, omega = 2*pi*f)

These are GT-integrity defects the ideal response can still reproduce, so
C7/C8/C17 miss them -- only a coherence check catches them. Imported by
generate_rlvr_cases_physics.py (audit) and runnable as a scanner:

    python scripts/check_case_coherence_physics.py                 # scan default factory roots
    python scripts/check_case_coherence_physics.py <dir> [<dir>..] # scan given roots
    python scripts/check_case_coherence_physics.py --case <ground_truth.json>
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os

C_LIGHT = 2.99792458e8  # m/s


# --------------------------------------------------------------------------- #
# Name predicates (conservative -- unambiguous names only, to bound false positives).
# --------------------------------------------------------------------------- #
def _is_speed(k: str) -> bool:
    k = k.lower()
    return (k in {"v", "u", "velocity", "speed", "v_source", "v_rel", "v_s", "recession_velocity",
                  "vel", "v_knot", "v_jet"} or "veloc" in k or k.endswith("_speed") or k.endswith("_v"))


def _is_beta(k: str) -> bool:
    k = k.lower()
    return k in {"beta", "b", "β"} or k.endswith("_beta")


def _is_gamma(k: str) -> bool:
    k = k.lower()
    return "gamma" in k or "lorentz" in k


def _is_radius(k: str) -> bool:
    k = k.lower()
    return k in {"r", "r0", "r_0"} or "radius" in k


def _is_diameter(k: str) -> bool:
    k = k.lower()
    return k in {"d", "dia"} or "diameter" in k


def _is_mass(k: str) -> bool:
    k = k.lower()
    return k in {"m", "mass", "rest_mass", "m0", "m_0", "rest_mass_kg"}


def _is_rest_energy(k: str) -> bool:
    # REST energy ONLY -- never a generic / total / kinetic energy (total is gamma*m*c^2).
    k = k.lower()
    return k in {"e0", "e_0", "e_rest", "rest_energy", "rest_mass_energy"} or ("rest" in k and "energy" in k)


def _is_frequency(k: str) -> bool:
    k = k.lower()
    return (k in {"f", "freq", "frequency", "nu", "f0", "f_0"}
            or ("frequency" in k and "angular" not in k))


def _is_period(k: str) -> bool:
    k = k.lower()
    return k in {"period", "t_period"} or ("period" in k and "amplitude" not in k)


def _is_angfreq(k: str) -> bool:
    k = k.lower()
    return "angular_frequency" in k or k in {"omega"} or ("angular" in k and "freq" in k)


def _pos(x):
    return float(x) if (x is not None and math.isfinite(x) and x > 0) else None


# --------------------------------------------------------------------------- #
# Family registry: (family_name, [(kind, name_predicate, to_canonical)...], canonical_desc)
# to_canonical returns the family's common comparison value, or None if not applicable.
# --------------------------------------------------------------------------- #
_FAMILIES = (
    ("speed (v/beta/gamma)", [
        ("v",     _is_speed, lambda x: (x / C_LIGHT) if 1e-4 <= x / C_LIGHT < 1.0 else None),
        ("beta",  _is_beta,  lambda x: float(x) if 0.0 <= x < 1.0 else None),
        ("gamma", _is_gamma, lambda x: math.sqrt(1.0 - 1.0 / (x * x)) if x > 1.0 + 1e-9 else None),
    ], "beta"),
    ("size (radius/diameter)", [
        ("radius",   _is_radius,   lambda x: _pos(x)),
        ("diameter", _is_diameter, lambda x: (_pos(x) / 2.0) if _pos(x) else None),
    ], "radius"),
    ("mass/rest-energy", [                       # E0 = m c^2 -- REST energy only, NOT total (gamma m c^2)
        ("mass",        _is_mass,        lambda x: _pos(x)),
        ("rest_energy", _is_rest_energy, lambda x: (_pos(x) / (C_LIGHT * C_LIGHT)) if _pos(x) else None),
    ], "mass (kg)"),
    ("frequency (f/period/omega)", [
        ("frequency",  _is_frequency, lambda x: _pos(x)),
        ("period",     _is_period,    lambda x: (1.0 / x) if _pos(x) else None),
        ("ang_freq",   _is_angfreq,   lambda x: (x / (2.0 * math.pi)) if _pos(x) else None),
    ], "frequency (Hz)"),
)


def _canonicals(vals: dict, members) -> dict:
    """key -> (kind, canonical) for every input in `vals` that belongs to this family."""
    out = {}
    for k, v in (vals or {}).items():
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
            continue
        for kind, pred, to_can in members:
            if pred(k):
                cv = to_can(float(v))
                if cv is not None and cv > 0:
                    out[k] = (kind, cv)
                break
    return out


def _disagree(cvals, rel_tol: float) -> bool:
    return bool(cvals) and (max(cvals) - min(cvals) > rel_tol * max(max(cvals), 1e-300))


def analyze_gt(gt: dict, rel_tol: float = 0.02) -> list[str]:
    """Return coherence-defect strings for one ground_truth dict (empty list = clean)."""
    issues: list[str] = []
    inputs = gt.get("inputs", {}) or {}
    steps = gt.get("steps", []) or []
    for fam_name, members, canon_desc in _FAMILIES:
        # (a) INPUT-COHERENCE: >=2 DISTINCT parametrisations of the family disagree.
        found = _canonicals(inputs, members)
        kinds = {kind for (kind, _) in found.values()}
        cvals = [cv for (_, cv) in found.values()]
        if len(kinds) >= 2 and _disagree(cvals, rel_tol):
            detail = ", ".join(f"{k}({kind})={cv:.6g}" for k, (kind, cv) in found.items())
            issues.append(
                f"INPUT-COHERENCE [{fam_name}]: inputs state the same quantity inconsistently "
                f"(canonical {canon_desc}): {detail}")
        # (b) CROSS-STEP: two steps consume different values of the family's quantity.
        per_step = []
        for s in steps:
            sc = _canonicals(s.get("inputs_used", {}) or {}, members)
            if sc:
                per_step.append((s.get("equation_id", "?"), sorted({round(cv, 9) for (_, cv) in sc.values()})))
        allc = [cv for (_, cs) in per_step for cv in cs]
        if len(per_step) >= 2 and _disagree(allc, rel_tol):
            detail = "; ".join(f"{eid}: {cs}" for eid, cs in per_step)
            issues.append(
                f"CROSS-STEP-COHERENCE [{fam_name}]: steps use inconsistent {canon_desc} "
                f"[{detail}] -- the compound case describes two different values of one quantity.")
    return issues


# --------------------------------------------------------------------------- #
# Scanner CLI
# --------------------------------------------------------------------------- #
def _scan(roots: list[str]) -> int:
    gts: list[str] = []
    for root in roots:
        if os.path.isfile(root):
            gts.append(root)
        else:
            gts.extend(glob.glob(os.path.join(root, "**", "ground_truth.json"), recursive=True))
    gts = sorted(set(gts))
    bad = 0
    for gt_path in gts:
        try:
            gt = json.loads(open(gt_path, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError):
            continue
        issues = analyze_gt(gt)
        if issues:
            bad += 1
            case = os.path.basename(os.path.dirname(gt_path)) or gt_path
            print(f"\n[DEFECT] {case}")
            print(f"         {gt_path}")
            for i in issues:
                print(f"         - {i}")
    print(f"\n==== scanned {len(gts)} case(s); {bad} with coherence defects ====")
    return bad


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Physical-coherence checker for physics RLVR cases.")
    ap.add_argument("roots", nargs="*", help="dirs to scan for ground_truth.json (recursive)")
    ap.add_argument("--case", help="a single ground_truth.json to check")
    args = ap.parse_args(argv)
    if args.case:
        gt = json.loads(open(args.case, encoding="utf-8").read())
        issues = analyze_gt(gt)
        print("\n".join(issues) if issues else "OK (no coherence defect)")
        return
    roots = args.roots or ["data/rlvr_physics", "data/rlvr/factory"]
    _scan(roots)


if __name__ == "__main__":
    main()
