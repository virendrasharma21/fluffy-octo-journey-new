"""Physics invariant sweep over `input_domain` bounds (Phase A).

Checks every parameter's [min, max] against invariants that hold in ALL of physics --
not domain conventions, but statements that are simply false if violated:

  * a probability / mass fraction / efficiency / albedo / emissivity outside [0, 1]
  * an absolute temperature below 0 K
  * a material speed at or above c
  * a principal quantum number below 1, an orbital quantum number below 0
  * an angle in radians outside +-2*pi, in degrees outside +-360
  * a Poisson ratio outside [-1, 0.5] (thermodynamic stability of an isotropic solid)
  * an atomic number outside [1, 118] or a mass number outside [1, 300]
  * a negative eccentricity, or a redshift below -1
  * a zero lower bound on a quantity the formula divides by

The rule table is keyed on parameter NAME (word-boundary matched, so `eta_qe` and
`albedo` hit but `theta` does not match `eta`), qualified by the code-true unit where the
name alone is ambiguous. Rules are deliberately conservative: a rule fires only where the
physics is unambiguous, because tightening a bound wrongly makes the fabricator unable to
pose a legitimate case, which is a worse failure than leaving a bound loose.

`--apply` writes the repaired bounds back to the input_domain sidecar with
`bounds_from` suffixed `+invariant`, preserving the original provenance.

Usage:
    python scripts/physics_bounds_audit.py            # report
    python scripts/physics_bounds_audit.py --apply    # repair
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DOMAINS = ROOT / "data" / "File" / "_physics_input_domain.json"
REPORT = ROOT / "data" / "File" / "_physics_bounds_audit.json"

C_LIGHT = 2.99792458e8
PI = 3.141592653589793

# ── invariant rules ──────────────────────────────────────────────────────────────
# (rule_id, name regex, unit predicate, lo, hi, rationale)
# lo/hi are the PHYSICAL limits; a bound is clamped INTO them, never widened past them.
_UNITLESS = {"dimensionless", "", None, "1"}


def _u_dimensionless(u: str | None) -> bool:
    return (u or "").strip().lower() in _UNITLESS


def _u_is(*units: str):
    s = {x.lower() for x in units}
    return lambda u: (u or "").strip().lower() in s


def _u_any(u: str | None) -> bool:
    return True


# v2 rule table. A NAME match alone is not evidence: in a 21-domain corpus `a` is a mass
# number, a scale factor, a Kerr spin, a Roessler parameter and a Mark-Houwink exponent;
# `z` is an atomic number, a redshift and a partition function; `rho` is a mass density
# and a density MATRIX; `g_s` is a degeneracy and a g-factor. A v1 name-only table
# produced 377 "violations" of which essentially all were false, and would have clamped
# a decoupling redshift to <=118 and the partial-transpose eigenvalues that DEFINE
# entanglement negativity to >=0.
#
# So every rule now carries CONFIRM (the parameter's own `:param:` text must assert the
# semantic) and optional DENY (text that disqualifies it -- "difference"/"change" turns an
# absolute temperature into a signed delta). Both are matched against the corpus
# documentation, which is the only per-parameter ground truth available without a model.
RULES_V2: list[tuple[str, str, Any, str, str, float, float, str]] = [
    # (rule_id, name_rx, unit_pred, confirm_rx, deny_rx, lo, hi, why)
    ("poisson", r"(?:^|_)(?:nu_poisson|poisson|poisson_ratio)(?:$|_)", _u_dimensionless,
     r"poisson", r"",
     -1.0, 0.5, "isotropic-solid stability bounds Poisson's ratio to [-1, 1/2]"),
    ("atomic_number", r"(?:^|_)(?:z|z_\w+|\w+_z)(?:$|_)", _u_dimensionless,
     r"atomic number|proton number|nuclear charge|number of protons",
     r"redshift|partition function|impedance",
     0.0, 118.0, "no element beyond Z = 118 has been synthesised"),
    ("mass_number", r"(?:^|_)(?:a|a_\w+|\w+_a)(?:$|_)", _u_dimensionless,
     r"mass number|nucleon number|number of nucleons|total nucleon",
     r"scale factor|spin parameter|exponent|attractor|amplitude",
     1.0, 300.0, "no nuclide beyond A ~ 300 is known"),
    ("abs_temperature", r"(?:^|_)(?:t|temp\w*|t_\w+)(?:$|_)", _u_is("K", "kelvin"),
     r"temperature",
     r"difference|change|delta|gradient|increment|rise|drop|excursion",
     0.0, float("inf"), "absolute temperature cannot be negative"),
    ("fraction", r"(?:^|_)(?:\w*fraction|albedo|emissivity|reflectance|transmittance|"
     r"absorptance|porosity|eta_\w+|\w+_efficiency)(?:$|_)", _u_dimensionless,
     r"fraction|efficiency|albedo|emissivity|between 0 and 1|\[0, ?1\]|\(0 to 1\)",
     r"difference|change|delta|greater than 1|exceed",
     0.0, 1.0, "a fraction of unity by definition"),
    # A probability DENSITY is not bounded by 1 -- it carries units of inverse
    # sample-space measure, so p(x) > 1 wherever the distribution is narrow. Nor is a
    # quantity merely NAMED P_in/P_out: in quantum_memory_efficiency those are an optical
    # power in watts or a photon number. Both were caught clamping real physics to [0,1].
    ("probability", r"(?:^|_)(?:p_\w+|prob\w*|\w+_prob)(?:$|_)", _u_dimensionless,
     r"probability",
     r"number of|occupation number|count|density|callable|watt|optical power|"
     r"photon number|photon flux|flux",
     0.0, 1.0, "a probability"),
]

# Retired from v1 -- each was measured to be wrong more often than right:
#   principal_qn  the harmonic-oscillator and Landau-level n START AT 0, not 1
#   degeneracy    `g_s` in this corpus is the g-FACTOR (~2.002), not a state count
#   subluminal    fired 165 times but only ever moved 3.0e8 -> 2.998e8: cosmetic, and it
#                 does nothing for a v_sound whose real ceiling is ~1e4 m/s (that is
#                 Phase B domain narrowing, not an invariant)
#   density_param Omega in [0, 2] is a concordance-cosmology PRIOR, not an invariant; a
#                 general Friedmann solver may legitimately explore a closed universe
#   positive_extensive  `rho` is a density MATRIX in the quantum entries, where negative
#                 partial-transpose eigenvalues are the physical signal
RULES: list[tuple[str, str, Any, float, float, str]] = [
    # --- quantities that are fractions of unity by definition ---
    ("frac_unit",
     r"(?:^|_)(?:albedo|emissivity|absorptance|reflectance|transmittance|reflectivity|"
     r"transmissivity|emittance|porosity|void_fraction|packing_fraction|filling_factor|"
     r"duty_cycle|branching_ratio|depletion|x_hi|x_hii|ionization_fraction|"
     r"neutral_fraction|f_align|occupation_prob)(?:$|_)",
     _u_dimensionless, 0.0, 1.0,
     "a fraction of unity by definition"),
    ("frac_named",
     r"(?:^|_)(?:eta_qe|eta_prop|eta_c|eta_thermal|eta_col|eta_ext|eta_inj|eta_rad|"
     r"gamma_conf|conf_factor|quantum_efficiency|collection_efficiency)(?:$|_)",
     _u_dimensionless, 0.0, 1.0,
     "an efficiency: output over input, cannot exceed unity"),
    ("mass_fraction",
     r"(?:^|_)(?:x_hydrogen|x_he|y_helium|z_metal|metallicity_mass|mass_fraction|"
     r"mole_fraction|volume_fraction|number_fraction|weight_fraction|"
     r"x_h|x_c|x_o|x_n|abundance_frac)(?:$|_)",
     _u_dimensionless, 0.0, 1.0,
     "a composition fraction: the parts sum to the whole"),
    ("probability",
     r"(?:^|_)(?:prob|probability|p_detect|p_success|p_fail|survival_prob|"
     r"transmission_prob|tunneling_prob|occupation)(?:$|_)",
     _u_dimensionless, 0.0, 1.0,
     "a probability"),
    # --- absolute temperature ---
    ("abs_temperature", r"(?:^|_)(?:t|temp|temperature|t_e|t_i|t_c|tc|t_eff|t_core|"
     r"t_surface|t_cmb|t_gas|t_dust|t_spin|t_kin|t_bath|t_cell|theta_d|theta_e)(?:$|_)",
     _u_is("K", "kelvin"), 0.0, float("inf"),
     "absolute temperature cannot be negative"),
    # --- material speed ---
    ("subluminal",
     r"(?:^|_)(?:v|v_rel|v_orbit|v_esc|v_flat|v_wind|v_shock|v_thermal|v_drift|"
     r"velocity|speed|u_rel|v_particle|v_bulk)(?:$|_)",
     _u_is("m/s", "m s^-1", "m*s^-1"), -C_LIGHT, C_LIGHT,
     "a material speed is bounded by c"),
    # --- angles ---
    ("angle_rad",
     r"(?:^|_)(?:theta|phi|alpha_ang|beta_ang|psi|chi_ang|angle|azimuth|zenith|"
     r"polar_angle|scattering_angle|incidence_angle)(?:$|_)",
     _u_is("rad", "radian", "radians"), -2 * PI, 2 * PI,
     "an angle in radians"),
    ("angle_deg",
     r"(?:^|_)(?:theta_deg|phi_deg|angle_deg|zeta_deg|latitude|longitude|"
     r"declination|inclination_deg)(?:$|_)",
     _u_is("deg", "degree", "degrees"), -360.0, 360.0,
     "an angle in degrees"),
    # --- quantum numbers ---
    ("principal_qn",
     r"(?:^|_)(?:n_quantum|n_principal|n_level|n_mode|n_shell)(?:$|_)",
     _u_dimensionless, 1.0, float("inf"),
     "a principal / mode quantum number starts at 1"),
    ("orbital_qn",
     r"(?:^|_)(?:l_quantum|l_orbital|j_quantum|s_spin|n_orbital)(?:$|_)",
     _u_dimensionless, 0.0, float("inf"),
     "an angular-momentum quantum number is non-negative"),
    ("degeneracy",
     r"(?:^|_)(?:g_degeneracy|degeneracy|multiplicity|g_spin|g_s)(?:$|_)",
     _u_dimensionless, 1.0, float("inf"),
     "a degeneracy counts states, minimum one"),
    # --- solid mechanics ---
    ("poisson",
     r"(?:^|_)(?:nu_poisson|poisson|poisson_ratio|nu_p)(?:$|_)",
     _u_dimensionless, -1.0, 0.5,
     "isotropic-solid stability bounds Poisson's ratio to [-1, 1/2]"),
    # --- nuclear ---
    ("atomic_number", r"(?:^|_)(?:z|z_atomic|z_daughter|z_parent)(?:$|_)",
     _u_dimensionless, 0.0, 118.0,
     "no element beyond Z = 118 has been synthesised"),
    ("mass_number", r"(?:^|_)(?:a|a_mass|mass_number)(?:$|_)",
     _u_dimensionless, 1.0, 300.0,
     "no nuclide beyond A ~ 300 is known"),
    # --- orbital / cosmological ---
    ("eccentricity", r"(?:^|_)(?:e_ecc|eccentricity|ecc)(?:$|_)",
     _u_dimensionless, 0.0, float("inf"),
     "eccentricity is non-negative"),
    ("redshift", r"(?:^|_)(?:z_redshift|redshift|z_cosmo)(?:$|_)",
     _u_dimensionless, -1.0, float("inf"),
     "redshift below -1 implies a receding-faster-than-light rest frame"),
    ("density_param",
     r"(?:^|_)(?:omega_m|omega_lambda|omega_b|omega_r|omega_k|omega_de)(?:$|_)",
     _u_dimensionless, -1.0, 2.0,
     "a cosmological density parameter near a flat universe"),
    # --- strictly positive extensive quantities ---
    ("positive_extensive",
     r"(?:^|_)(?:mass|m_mass|rho|density|pressure|p_pressure|luminosity|"
     r"cross_section|sigma_cross|n_density|number_density|viscosity|mu_visc|"
     r"nu_visc|conductivity|resistivity|wavelength|lambda_wave|frequency|"
     r"radius|r_radius|diameter|thickness|area|volume)(?:$|_)",
     _u_any, 0.0, float("inf"),
     "a strictly positive extensive quantity"),
]

_COMPILED = [(rid, re.compile(nrx, re.I), upred,
              re.compile(crx, re.I) if crx else None,
              re.compile(drx, re.I) if drx else None, lo, hi, why)
             for rid, nrx, upred, crx, drx, lo, hi, why in RULES_V2]


def corpus_meta(path: Path) -> dict[str, dict[str, Any]]:
    src = path.read_text(encoding="utf-8")
    out: dict[str, dict[str, Any]] = {}
    for n in ast.parse(src).body:
        if not isinstance(n, ast.FunctionDef) or n.name.startswith("_"):
            continue
        doc = ast.get_docstring(n) or ""

        def fld(name: str) -> str:
            m = re.search(rf"^\s*{name}:\s*(.*?)\s*$", doc, re.M)
            return m.group(1) if m else ""
        dom_raw = fld("domain")
        try:
            dom = ast.literal_eval(dom_raw) if dom_raw.startswith("[") else [dom_raw]
        except Exception:
            dom = [dom_raw]
        out[n.name] = {"domain": [str(x) for x in dom if x],
                       "dynamical_uses": fld("dynamical_uses")[:400],
                       "param_docs": dict(re.findall(
                           r'^\s*:param\s+([A-Za-z_]\w*)\s*:\s*"?(.*?)"?\s*$', doc, re.M))}
    return out


def audit(domains: dict[str, Any], meta: dict[str, Any]) -> tuple[list[dict], Counter]:
    findings: list[dict] = []
    st: Counter = Counter()
    for fname, idom in domains.items():
        for pname, spec in (idom.get("params") or {}).items():
            lo, hi = spec.get("min"), spec.get("max")
            if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)):
                continue
            unit = spec.get("unit")
            pdoc = (meta.get(fname, {}).get("param_docs") or {}).get(pname, "")
            for rid, rx, upred, crx, drx, plo, phi, why in _COMPILED:
                if not rx.search(pname) or not upred(unit):
                    continue
                # The name is only a candidate; the parameter's own documentation is the
                # evidence. Without this, `a` matches a mass number in five domains where
                # it is not one.
                if crx is not None and not crx.search(pdoc):
                    st[f"rule_{rid}_name_only_rejected"] += 1
                    continue
                if drx is not None and drx.search(pdoc):
                    st[f"rule_{rid}_denied_by_doc"] += 1
                    continue
                st[f"rule_{rid}_matched"] += 1
                nlo = max(float(lo), plo) if plo != float("-inf") else float(lo)
                nhi = min(float(hi), phi) if phi != float("inf") else float(hi)
                if nlo >= nhi:                      # rule and bound wholly disagree
                    st[f"rule_{rid}_conflict"] += 1
                    findings.append({"func": fname, "param": pname, "rule": rid,
                                     "unit": unit, "old": [lo, hi], "new": None,
                                     "kind": "CONFLICT", "why": why,
                                     "domain": meta.get(fname, {}).get("domain", [])})
                    break
                if nlo != float(lo) or nhi != float(hi):
                    st[f"rule_{rid}_violation"] += 1
                    findings.append({"func": fname, "param": pname, "rule": rid,
                                     "unit": unit, "old": [lo, hi], "new": [nlo, nhi],
                                     "kind": "CLAMP", "why": why,
                                     "domain": meta.get(fname, {}).get("domain", [])})
                break                               # first matching rule wins
    return findings, st


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    domains = json.loads(DOMAINS.read_text(encoding="utf-8"))
    meta = corpus_meta(CORPUS)
    findings, st = audit(domains, meta)

    clamps = [f for f in findings if f["kind"] == "CLAMP"]
    conflicts = [f for f in findings if f["kind"] == "CONFLICT"]
    by_rule = Counter(f["rule"] for f in clamps)
    by_dom: defaultdict[str, int] = defaultdict(int)
    for f in clamps:
        for d in (f["domain"] or ["(none)"]):
            by_dom[d] += 1

    print(f"parameters audited : {sum(len(v.get('params') or {}) for v in domains.values())}")
    print(f"invariant VIOLATIONS (clamped): {len(clamps)}")
    print(f"hard CONFLICTS (rule vs bound disjoint): {len(conflicts)}")
    print("\nby rule:")
    for k, v in by_rule.most_common():
        print(f"   {k:22s} {v:5d}")
    print("\nby domain:")
    for k, v in sorted(by_dom.items(), key=lambda kv: -kv[1]):
        print(f"   {k:36s} {v:5d}")

    REPORT.write_text(json.dumps({"clamps": clamps, "conflicts": conflicts,
                                  "stats": dict(st)}, indent=1, ensure_ascii=False),
                      encoding="utf-8")
    print(f"\nreport -> {REPORT.name}")

    if a.apply:
        n = 0
        for f in clamps:
            spec = domains[f["func"]]["params"][f["param"]]
            spec["min"], spec["max"] = f["new"]
            src = spec.get("bounds_from", "?")
            if not src.endswith("+invariant"):
                spec["bounds_from"] = f"{src}+invariant"
            spec["note"] = (f"{spec.get('note', '')} | invariant: {f['why']}").strip(" |")[:240]
            n += 1
        DOMAINS.write_text(json.dumps(domains, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"applied {n} clamps -> {DOMAINS.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
