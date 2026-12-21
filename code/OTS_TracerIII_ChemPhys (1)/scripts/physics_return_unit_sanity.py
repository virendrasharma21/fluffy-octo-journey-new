"""Check that each corpus function's DECLARED return unit is dimensionally possible for the
quantity its NAME says it computes.

WHY
---
`reptation_time` declares `@enforce_units(_return='J*s')`. A time is not an action, so the
declaration is impossible on its face — and it got that way because `k_B*T` was deleted from the
denominator to make the units appear to balance, which silently changes the physics. That defect
needs no domain knowledge to catch: the function name says "time", the unit says "J*s", and the two
cannot both be right.

This is the cheapest member of the group-D family in `plan_to_fix.md`. The related idea of
verifying each function against its own `# check:` comment turned out NOT to be implementable --
835 functions carry one but they are pedagogical prose ("recovers the standard lattice energy",
"within ~10%"), not test vectors -- so this name-vs-unit check is what remains mechanically
decidable today.

Deliberately high-precision, low-recall:
  * only NAME SUFFIXES that pin a dimension unambiguously are used (`_time`, `_energy`, `_mass`,
    ...), and only when the suffix is the last token, so `energy_density` is not read as an energy;
  * a unit is accepted if it matches ANY spelling in that dimension's allow-list, so a legitimate
    non-SI choice (MeV, yr, Angstrom) never trips it;
  * anything unrecognised is skipped, never reported. A false accusation here costs more than a
    miss, because the fix is to edit a correct function.

Usage:
    python scripts/physics_return_unit_sanity.py
"""
from __future__ import annotations

import ast
import io
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"

# suffix -> (human dimension, set of acceptable unit spellings)
DIM: dict[str, tuple[str, set[str]]] = {
    "time":       ("time",        {"s", "sec", "second", "seconds", "ms", "us", "ns", "ps", "fs",
                                   "min", "h", "hr", "day", "yr", "year", "years", "gyr", "myr", "kyr"}),
    "lifetime":   ("time",        {"s", "ms", "us", "ns", "ps", "fs", "yr", "year", "gyr", "myr", "kyr"}),
    "period":     ("time",        {"s", "ms", "us", "ns", "ps", "min", "h", "day", "yr", "year"}),
    "timescale":  ("time",        {"s", "yr", "year", "gyr", "myr", "kyr"}),
    "energy":     ("energy",      {"j", "ev", "kev", "mev", "gev", "tev", "erg", "ry", "hartree", "kj/mol"}),
    "mass":       ("mass",        {"kg", "g", "u", "amu", "mev/c^2", "gev/c^2", "m_sun", "msun"}),
    "length":     ("length",      {"m", "cm", "mm", "um", "nm", "pm", "fm", "km", "angstrom",
                                   "a", "au", "pc", "kpc", "mpc", "ly"}),
    "radius":     ("length",      {"m", "cm", "mm", "um", "nm", "pm", "fm", "km", "angstrom",
                                   "a", "au", "pc", "kpc", "mpc", "r_sun", "rsun"}),
    "wavelength": ("length",      {"m", "cm", "mm", "um", "nm", "pm", "angstrom", "a"}),
    "frequency":  ("frequency",   {"hz", "khz", "mhz", "ghz", "thz", "s^-1", "1/s", "rad/s"}),
    "velocity":   ("velocity",    {"m/s", "km/s", "cm/s", "m*s^-1", "m s^-1"}),
    "speed":      ("velocity",    {"m/s", "km/s", "cm/s", "m*s^-1", "m s^-1"}),
    "pressure":   ("pressure",    {"pa", "kpa", "mpa", "gpa", "bar", "atm", "torr", "mtorr", "psi"}),
    "temperature": ("temperature", {"k", "kelvin", "degc", "degf", "ev"}),
    "power":      ("power",       {"w", "kw", "mw", "gw", "erg/s", "l_sun", "lsun"}),
    "charge":     ("charge",      {"c", "e"}),
    "voltage":    ("voltage",     {"v", "mv", "kv", "uv"}),
}
# suffixes that look like a dimension word but are NOT (a density/ratio/index of that quantity)
_NOT_A_SUFFIX = ("density", "ratio", "index", "fraction", "coefficient", "number", "flux",
                 "rate", "gradient", "scale", "factor", "per")
# Names where the dimension word is a MODIFIER (the source of a field, or an input) rather than
# the quantity returned. Without these the check is dominated by noise.
_MODIFIER_TAIL = ("point_charge", "sphere_charge", "cylinder_charge", "images_charge",
                  "_from_", "mixing_length", "uncertainty", "stopping_power",
                  "de_haas_van_alphen", "shubnikov_de_haas", "specific_speed")


def declared_return(node: ast.FunctionDef) -> str | None:
    for d in node.decorator_list:
        if isinstance(d, ast.Call) and getattr(d.func, "id", "") == "enforce_units":
            for kw in d.keywords:
                if kw.arg == "_return" and isinstance(kw.value, ast.Constant):
                    return kw.value.value
    return None


def norm(u: str) -> str:
    return re.sub(r"[\s]", "", (u or "")).lower()


def main() -> int:
    src = CORPUS.read_text(encoding="utf-8")
    checked = 0
    bad: list[tuple[str, str, str, str]] = []
    for n in ast.parse(src).body:
        if not isinstance(n, ast.FunctionDef) or n.name.startswith("_"):
            continue
        unit = declared_return(n)
        if not unit or norm(unit) in ("dimensionless", "", "1"):
            continue
        low = n.name.lower()
        tokens = low.split("_")
        last = tokens[-1]
        if last not in DIM or any(w in last for w in _NOT_A_SUFFIX):
            continue
        # The trailing token is only the RETURNED quantity when it is the head noun. In
        # `electric_field_point_charge` / `gauss_law_sphere_charge` the tail is part of the
        # SOURCE ("of a point charge"), and in `flow_rate_from_velocity` / `..._mixing_length`
        # it names an input. Skipping these is the difference between a usable check and noise.
        if any(m in low for m in _MODIFIER_TAIL):
            continue
        # "..._per_length" / "..._per_mole" states its own normalisation, so J/m is exactly right.
        if "_per_" in low:
            continue
        dim, allowed = DIM[last]
        checked += 1
        u = norm(unit)
        ok = {norm(a) for a in allowed}
        if u in ok:
            continue
        # A quotient whose NUMERATOR has the right dimension is the density / specific / molar
        # form of that quantity and is entirely legitimate: a domain-wall energy really is J/m^2,
        # a demagnetisation energy J/m^3, a lattice energy J/mol.
        head = u.split("/")[0].split("*")[0]
        if "/" in u and head in ok:
            continue
        # Particle physics quotes masses in energy units (c = 1) and astronomers quote angular
        # radii in radians; both are conventions, not errors.
        if dim == "mass" and u in {norm(a) for a in DIM["energy"][1]}:
            continue
        if dim == "length" and u in {"rad", "arcsec", "mas", "deg"}:
            continue
        # Specific (per-unit-mass) energy is quoted as m^2/s^2 throughout fluid dynamics and MHD --
        # turbulent kinetic energy and the Elsasser energies are always written that way.
        if dim == "energy" and u in {"m^2/s^2", "j/kg", "m^2*s^-2"}:
            continue
        if dim == "velocity" and u in {"rad/s", "rpm"}:
            continue
        bad.append((n.name, dim, unit, ", ".join(sorted(allowed))[:64]))

    print(f"functions whose name pins a dimension and that declare a return unit: {checked}")
    print(f"DIMENSIONALLY IMPOSSIBLE declarations: {len(bad)}\n")
    for name, dim, unit, allowed in bad:
        print(f"  {name[:44]:46s} name says {dim:11s} but _return={unit!r}")
        print(f"      acceptable: {allowed} ...")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
