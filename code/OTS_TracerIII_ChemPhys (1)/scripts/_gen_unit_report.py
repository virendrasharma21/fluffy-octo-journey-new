"""Generate the categorized unit-audit change report (markdown) from the authoritative diff."""
import json
from collections import defaultdict

CH = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_changes_final.json"
OUT = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_audit_REPORT.md"
ARROW = "->"


def cat(c):
    o, n = c["old"], c["new"]
    if n == "rad/s":
        return "1. Angular frequency (Hz/s^-1/rad " + ARROW + " rad/s)"
    if n == "rad/m":
        return "2. Wavevector (m^-1 " + ARROW + " rad/m)"
    if isinstance(n, str) and ("(-1/2)" in n or "(-3/2)" in n):
        return "3. Fraction-exponent parser fix (e.g. m^-1/2 " + ARROW + " m^(-1/2))"
    if n == "km/s/Mpc":
        return "4. Hubble constant (km/s " + ARROW + " km/s/Mpc)"
    if n in ("eV/c^2", "GeV/c^2"):
        return "5. Particle mass (energy " + ARROW + " energy/c^2)"
    if isinstance(n, str) and "/sr" in n:
        return "6. Per-solid-angle (m^2 " + ARROW + " m^2/sr etc.)"
    if n == "s^-1" and o == "dimensionless":
        return "7. Lyapunov exponent / rate (dimensionless " + ARROW + " s^-1)"
    if n is None:
        return "8. Non-dimensional marker (dimensionless " + ARROW + " None)"
    if isinstance(n, (dict, list, tuple)):
        return "9. Return arity / structure (scalar " + ARROW + " tuple/dict, keys, per-component units)"
    return "10. Other dimensional corrections"


def fmt(v):
    if v is None:
        return "None"
    if isinstance(v, str):
        return "'" + v + "'"
    return str(v)


def body_fixes():
    return [
        "## Body-formula fixes (section A) - APPLIED on request (these change numeric output)",
        "",
        "The declared `_return` unit was the physically intended one, but the function **body** was "
        "dimensionally wrong (off by a constant factor). Per your approval these were corrected in the "
        "code, so each function now actually computes its declared unit; the numeric output changes by "
        "the stated factor. All verified numerically (dimension + physical sanity).",
        "",
        "| function | declared `_return` | body: old -> new | effect on value |",
        "|---|---|---|---|",
        "| `schwinger_pair_production_rate` | `m^-3*s^-1` | `alpha*E^2/(pi^2*hbar*c)` -> `alpha*eps0*E^2/(pi^2*hbar)` | x eps0*c (~2.65e-3); now = e^2E^2/(4pi^3 hbar^2 c), verified 4.7e54 /m^3/s at E_crit |",
        "| `courant_factor_gr` | `dimensionless` | `dt*(a+b)/dx` -> `c*dt*(a+b)/dx` | x c; CFL number now dimensionless, =1.0 for dt=dx/c |",
        "| `kaluza_klein_extra_dimension` | `dimensionless` | `M4^2/(M5^3*2piR)` -> `M4^2*hbar/(M5^3*2piR*c)` | x hbar/c; ratio now =1.0 for inputs satisfying the SI KK relation |",
        "| `simmons_tunnel_current` | `A` | supply `f(E)-f(E+eV)` (dimensionless) -> Tsu-Esaki `N(E)` (transverse-integrated, energy units) | adds one energy power; now A, verified ~53 nA, rises with V, exp-drops with d |",
        "",
        "Docstrings/comments for `schwinger_pair_production_rate` and `simmons_tunnel_current` were "
        "updated to state the corrected formulas. The other two functions' docstrings already noted "
        "the natural-units (c=1, hbar=c=1) origin, consistent with the SI factor restored.",
        "",
    ]


def advisories():
    A = [
        "## Advisories - reviewed but deliberately NOT changed",
        "",
        "These need a human decision or are correct as-is; auto-editing them would risk "
        "numeric ground truth or impose a scenario choice. Listed for your final call.",
        "",
        "### A. Body (code) dimensional defects - RESOLVED (see Body-formula fixes above)",
        "",
        "`schwinger_pair_production_rate`, `simmons_tunnel_current`, `courant_factor_gr`, "
        "`kaluza_klein_extra_dimension` were the four body-dimensional defects; all four are now "
        "FIXED in the code per your approval (see the Body-formula fixes section).",
        "",
        "### B. Polymorphic (flag-dependent) return shape - left as-is",
        "",
        "Return shape depends on a boolean flag and the branches are non-dimensional, so there is "
        "no unit error, only a shape choice your scenario script controls: "
        "`hertzsprung_russell_position` (scalar vs 2-tuple), `bifurcation_saddle_node` (scalar vs "
        "trajectory tuple), `chern_qwz_bz` (scalar vs (C,F)), "
        "`canonical_transformation_generating_function` ((p,Q) vs (p,Q,dF2_dt)), "
        "`bremsstrahlung_spectrum_endpoint`, `stochastic_gw_background_pta`, `lorenz_fn`.",
        "",
        "### C. Variable / parametric units (depend on a free exponent)",
        "",
        "`power_law_viscosity` & `herschel_bulkley_model` `K_consistency` = `Pa*s^n` (depends on "
        "flow index n); `anomalous_diffusion_msd` `D_alpha` is physically `m^2/s^alpha` and "
        "`_return='m^2'` holds only at alpha=1.",
        "",
        "### D. Domain-notation units absent from the convert_units atom table",
        "",
        "Correct physics notation but not machine-parseable by this module (consider adding atoms "
        "or normalizing to counts): `dB`/`dBm`/`dBi` (`link_budget_db`, `fiber_attenuation_db`, "
        "`photonics_fiber_loss_1550nm`/`_1310nm`, `photonics_integrated_photonics_loss`, "
        "`ultrasound_attenuation`); `bit/s` (`shannon_channel_capacity`); `events/kg/day/keV` "
        "(`dark_matter_direct_detection_rate`, `dark_matter_annual_modulation_amplitude`); "
        "`e-/s`,`e-` (`exposure_time_photometry`); `1/(person*day)` (`sis_epidemic_equilibrium`). "
        "Note: `sir_model_basic_reproduction` `beta` WAS normalized to `1/day`.",
        "",
        "### E. Conditional-prose _return (flag-dependent, documents both branches)",
        "",
        "`free_particle_dispersion` (`'J if return_group_velocity=False else m/s'`), "
        "`evaporation_spectrum_neutron` (`'MeV^-1 ... else MeV'`), `membrane_fluctuation_spectrum` "
        "(`'m^4 ... else m^2'`), `massive_graviton_yukawa` (`'J/kg ... else m/s^2'`). Resolve to the "
        "forced-branch unit (or a tuple) if your GT builder parses `_return`.",
        "",
        "### F. Verified OK (not bugs)",
        "",
        "`degC` on `wet_bulb_temperature_estimate` and `dna_melting_temperature` is handled by the "
        "`convert_units` offset-unit path (works at call time). The `m^-1 -> rad/m` wavevector fix "
        "was applied only where the code/docstring use k *angularly* (sin(k.x) / dispersion), not to "
        "every `m^-1` (e.g. `jeans_instability_magnetized` `k_wave` kept `m^-1`) - flagged if you "
        "want a uniform convention.",
        "",
    ]
    return A


def main():
    ch = json.load(open(CH, encoding="utf-8"))
    groups = defaultdict(list)
    for c in ch:
        groups[cat(c)].append(c)

    nfn = len({c["function"] for c in ch})
    L = []
    L.append("# Unit Audit - Change Report")
    L.append("")
    L.append("**File:** `data/File/physics_functions_01-06-2026.py`")
    L.append("")
    L.append("**%d unit-declaration corrections across %d functions** (%d parameter units, %d return "
             "units) - all `@enforce_units` decorator metadata only, so computed values are unchanged. "
             "**PLUS 4 body-formula fixes (section A, applied on request)** that correct dimensionally "
             "wrong code and therefore DO change those 4 functions' numeric output. All 3128 functions "
             "still import, parse, and execute; 0 fraction-exponent mis-parses remain."
             % (len(ch), nfn,
                sum(1 for c in ch if c["kind"] == "param"),
                sum(1 for c in ch if c["kind"] == "return")))
    L.append("")
    L.append("**Method:** (a) deterministic parser checks - every declared unit string round-tripped "
             "through this module's own `convert_units` parser to catch mis-parses and unparseable units; "
             "(b) a multi-agent audit (dual independent finders per function + an adversarial verifier) "
             "checking each declared unit against the function's code-true usage AND its own docstring; "
             "(c) reconciliation - deterministic findings override where they overlap, and each side "
             "caught bugs the other missed.")
    L.append("")
    for k in sorted(groups):
        L.append("## %s  (%d)" % (k, len(groups[k])))
        L.append("")
        L.append("| function | target | old | new |")
        L.append("|---|---|---|---|")
        for c in sorted(groups[k], key=lambda x: x["function"]):
            L.append("| `%s` | `%s` | `%s` | `%s` |"
                     % (c["function"], c["target"], fmt(c["old"]), fmt(c["new"])))
        L.append("")
    L += body_fixes()
    L += advisories()
    open(OUT, "w", encoding="utf-8").write("\n".join(L))

    print("CATEGORIES:")
    for k in sorted(groups):
        print("  %-70s %d" % (k, len(groups[k])))
    print("report -> %s" % OUT)


if __name__ == "__main__":
    main()
