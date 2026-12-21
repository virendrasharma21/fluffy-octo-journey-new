"""Best-effort physical-unit conversion for grading.

The deterministic grader compares a model's *printed* number against the GT value.
A physically-correct answer expressed in a different but dimensionally-equivalent
unit (``6.725e7 erg`` vs ``6.725 J``; ``455.6 cm/s`` vs ``4.556 m/s``) would
otherwise be marked wrong purely on the scale mismatch. ``convert_value`` brings
the model's value into the GT's unit *before* the tolerance check.

Design: a small SI table keyed by unit string → ``(quantity, factor_to_SI)``.
Conversion is allowed ONLY between two units of the SAME quantity; anything
unknown or cross-dimensional returns ``None`` so the caller falls back to the raw
comparison (never a wrong "correction"). Affine temperature units (``degC`` /
``degF``) are handled separately. No third-party dependency (no ``pint``).
"""

from __future__ import annotations

import re

_EV = 1.602176634e-19  # J
_HARTREE = 4.3597447222071e-18  # J
_RY = 2.1798723611035e-18  # J

# unit string -> (quantity tag, multiplicative factor to the SI unit)
UNIT_TABLE: dict[str, tuple[str, float]] = {
    # energy (SI: J)
    "J": ("energy", 1.0), "kJ": ("energy", 1e3), "MJ": ("energy", 1e6),
    "mJ": ("energy", 1e-3), "GJ": ("energy", 1e9), "nJ": ("energy", 1e-9),
    "eV": ("energy", _EV), "meV": ("energy", _EV * 1e-3), "keV": ("energy", _EV * 1e3),
    "MeV": ("energy", _EV * 1e6), "GeV": ("energy", _EV * 1e9), "TeV": ("energy", _EV * 1e12),
    "erg": ("energy", 1e-7), "cal": ("energy", 4.184), "kcal": ("energy", 4184.0),
    "Wh": ("energy", 3600.0), "kWh": ("energy", 3.6e6),
    "Hartree": ("energy", _HARTREE), "Ry": ("energy", _RY),
    # length (SI: m)
    "m": ("length", 1.0), "km": ("length", 1e3), "cm": ("length", 1e-2),
    "mm": ("length", 1e-3), "um": ("length", 1e-6), "µm": ("length", 1e-6),
    "μm": ("length", 1e-6), "nm": ("length", 1e-9), "pm": ("length", 1e-12),
    "fm": ("length", 1e-15), "angstrom": ("length", 1e-10), "Å": ("length", 1e-10),
    "AU": ("length", 1.495978707e11), "ly": ("length", 9.4607304725808e15),
    "pc": ("length", 3.0856775814913673e16),
    # time (SI: s)
    "s": ("time", 1.0), "ms": ("time", 1e-3), "us": ("time", 1e-6),
    "µs": ("time", 1e-6), "ns": ("time", 1e-9), "ps": ("time", 1e-12),
    "min": ("time", 60.0), "h": ("time", 3600.0), "hr": ("time", 3600.0),
    "day": ("time", 86400.0), "yr": ("time", 3.15576e7),
    # mass (SI: kg)
    "kg": ("mass", 1.0), "g": ("mass", 1e-3), "mg": ("mass", 1e-6),
    "ug": ("mass", 1e-9), "t": ("mass", 1e3), "u": ("mass", 1.66053906660e-27),
    "amu": ("mass", 1.66053906660e-27),
    # velocity (SI: m/s)
    "m/s": ("velocity", 1.0), "km/s": ("velocity", 1e3), "cm/s": ("velocity", 1e-2),
    "mm/s": ("velocity", 1e-3), "km/h": ("velocity", 1.0 / 3.6),
    # pressure (SI: Pa)
    "Pa": ("pressure", 1.0), "kPa": ("pressure", 1e3), "MPa": ("pressure", 1e6),
    "GPa": ("pressure", 1e9), "hPa": ("pressure", 100.0), "mbar": ("pressure", 100.0),
    "bar": ("pressure", 1e5), "atm": ("pressure", 101325.0), "Torr": ("pressure", 133.322368),
    "mmHg": ("pressure", 133.322368), "psi": ("pressure", 6894.757293),
    # force (SI: N)
    "N": ("force", 1.0), "kN": ("force", 1e3), "MN": ("force", 1e6),
    "mN": ("force", 1e-3), "dyn": ("force", 1e-5),
    # power (SI: W)
    "W": ("power", 1.0), "kW": ("power", 1e3), "MW": ("power", 1e6),
    "GW": ("power", 1e9), "mW": ("power", 1e-3), "uW": ("power", 1e-6),
    # frequency / first-order rate (SI: Hz == s^-1) -- decay constants, rate constants, collision
    # and scattering rates, linewidths. The reciprocal spellings live HERE because Hz IS s^-1
    # exactly, so they are freely inter-convertible.
    #
    # Without these rows convert_value("min^-1" -> "s^-1") returned None: the `time` family below
    # converts a DURATION, and min^-1 -> s^-1 is a DIVISION by 60, not a multiplication. Measured on
    # the chemistry twin (enzyme_turnover_number, 2026-07-28): a turnover number quoted as
    # 4642 min^-1 against a stored 77.3796 s^-1 fell through to a raw compare, was graded 60x wrong,
    # and all 5 trials shipped as a false stump.
    #
    # ⚠ `rad/s`, `rpm` and `deg/s` are deliberately NOT in this family -- they stay under
    # `angular_velocity`. An angular frequency omega and an ordinary frequency nu differ by 2*pi, so
    # linking them would silently "convert" one into the other with a factor of 1 and turn a real
    # 2*pi error into a pass. That separation predates this change; keep it.
    "Hz": ("frequency", 1.0), "kHz": ("frequency", 1e3), "MHz": ("frequency", 1e6),
    "GHz": ("frequency", 1e9), "THz": ("frequency", 1e12),
    "mHz": ("frequency", 1e-3),
    "s^-1": ("frequency", 1.0), "1/s": ("frequency", 1.0), "sec^-1": ("frequency", 1.0),
    "ms^-1": ("frequency", 1e3), "1/ms": ("frequency", 1e3),
    "us^-1": ("frequency", 1e6), "1/us": ("frequency", 1e6),
    "µs^-1": ("frequency", 1e6), "1/µs": ("frequency", 1e6),
    "ns^-1": ("frequency", 1e9), "1/ns": ("frequency", 1e9),
    "ps^-1": ("frequency", 1e12), "1/ps": ("frequency", 1e12),
    "min^-1": ("frequency", 1.0 / 60.0), "1/min": ("frequency", 1.0 / 60.0),
    "h^-1": ("frequency", 1.0 / 3600.0), "1/h": ("frequency", 1.0 / 3600.0),
    "hr^-1": ("frequency", 1.0 / 3600.0), "1/hr": ("frequency", 1.0 / 3600.0),
    "day^-1": ("frequency", 1.0 / 86400.0), "1/day": ("frequency", 1.0 / 86400.0),
    "d^-1": ("frequency", 1.0 / 86400.0), "1/d": ("frequency", 1.0 / 86400.0),
    "yr^-1": ("frequency", 1.0 / 3.15576e7), "1/yr": ("frequency", 1.0 / 3.15576e7),
    # magnetic flux density (SI: T)
    "T": ("magnetic_flux_density", 1.0), "mT": ("magnetic_flux_density", 1e-3),
    "uT": ("magnetic_flux_density", 1e-6), "G": ("magnetic_flux_density", 1e-4),
    "gauss": ("magnetic_flux_density", 1e-4), "kG": ("magnetic_flux_density", 0.1),
    # plane angle (SI: rad)
    "rad": ("angle", 1.0), "mrad": ("angle", 1e-3), "deg": ("angle", 0.017453292519943295),
    "degree": ("angle", 0.017453292519943295),
    "arcmin": ("angle", 2.908882086657216e-4), "arcsec": ("angle", 4.84813681109536e-6),
    # angular velocity (SI: rad/s)
    "rad/s": ("angular_velocity", 1.0), "rpm": ("angular_velocity", 0.10471975511965977),
    "deg/s": ("angular_velocity", 0.017453292519943295),
    # electric charge (SI: C)
    "C": ("charge", 1.0), "mC": ("charge", 1e-3), "uC": ("charge", 1e-6),
    "nC": ("charge", 1e-9), "pC": ("charge", 1e-12),
    # wavenumber (SI: m^-1)
    "m^-1": ("wavenumber", 1.0), "1/m": ("wavenumber", 1.0),
    "cm^-1": ("wavenumber", 100.0), "1/cm": ("wavenumber", 100.0),
}

# Affine temperature units handled outside the linear table.
_TEMP_TO_K = {
    "K": lambda v: v,
    "mK": lambda v: v * 1e-3,
    "degC": lambda v: v + 273.15, "°C": lambda v: v + 273.15, "celsius": lambda v: v + 273.15,
    "degF": lambda v: (v - 32.0) * 5.0 / 9.0 + 273.15, "°F": lambda v: (v - 32.0) * 5.0 / 9.0 + 273.15,
}
_K_TO_TEMP = {
    "K": lambda k: k,
    "mK": lambda k: k * 1e3,
    "degC": lambda k: k - 273.15, "°C": lambda k: k - 273.15, "celsius": lambda k: k - 273.15,
    "degF": lambda k: (k - 273.15) * 9.0 / 5.0 + 32.0, "°F": lambda k: (k - 273.15) * 9.0 / 5.0 + 32.0,
}


def _norm(u: str | None) -> str | None:
    if not u:
        return None
    s = u.strip()
    # strip a leading mathrm/text wrapper residue and surrounding braces/spaces
    s = s.replace("\\,", "").replace("{", "").replace("}", "").strip()
    return s or None


def convert_value(value: float | None, from_unit: str | None, to_unit: str | None) -> float | None:
    """Convert ``value`` from ``from_unit`` to ``to_unit``.

    Returns the converted float, or ``None`` when conversion is not possible
    (unknown unit on either side, or a cross-dimensional pair). ``None`` signals
    the caller to fall back to the raw comparison — a wrong "correction" is never
    emitted.
    """
    if value is None:
        return None
    fu, tu = _norm(from_unit), _norm(to_unit)
    if not fu or not tu:
        return None
    if fu == tu:
        return float(value)
    # affine temperature
    if fu in _TEMP_TO_K and tu in _K_TO_TEMP:
        try:
            return _K_TO_TEMP[tu](_TEMP_TO_K[fu](float(value)))
        except (TypeError, ValueError):
            return None
    a, b = UNIT_TABLE.get(fu), UNIT_TABLE.get(tu)
    if not a or not b or a[0] != b[0]:
        return None
    try:
        return float(value) * a[1] / b[1]
    except (TypeError, ValueError):
        return None


_UNIT_JUNK = re.compile(
    r"^(?:and|or|the|to|of|per|at|in|is|are|was|about|approx\w*|x|times|e|so|then|"
    r"significant|figures|sig|figs|s\.f|d\.p|kind|decimal|dimensionless|none|n/?a)$", re.I)
# A number followed by a unit token, on already-normalised text (see answer_unit_from_prose).
_NUM_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9.])[-+]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?\s+"
    r"([A-Za-zµΩ°%][A-Za-zµΩ°%0-9\^/·⋅.\-]{0,19})")
# Lines that state the final answer. Preferred over any other line, because a worked derivation is
# full of INPUT values with their own units (measured on the chemistry twin: the last number-unit
# pair in one response was an input concentration, not the answer's unit).
_FINAL_LINE_RE = re.compile(
    r"(?:\*\*)?(?:result|final answer|final|answer|therefore|hence|thus|so\s|[a-zA-Z_]\w*\s*=)\b",
    re.I)


def answer_unit_from_prose(ideal_md: str) -> str:
    """The unit the IDEAL RESPONSE states its final answer in.

    A third source of the answer's unit, needed because the first two can both be blank: the DKG
    supplies none (``build_gt_json`` emits no ``output_gt`` block) and the author-supplied
    ``answer_unit`` fallback can come back empty — which the report layer then renders as
    ``(unit: dimensionless)``, reading like a positive claim when it only means "blank". Meanwhile
    the prose says it plainly: *"**Result:** $77.38$ s^{-1}"*.

    Without a target unit ``convert_value`` cannot fire at all, and a correct answer in a different
    unit is graded wrong by the raw comparison. Two things this has to get right, both learned from
    real text:

    * **Normalise before matching.** The commonest form is ``$1.05$ \\times 10^{-34}\\,\\mathrm{J s}``
      — inline math, a closing ``$``, then the unit. A regex expecting the unit immediately after the
      digits matches nothing. And ``\\mathrm{s^{-1}}`` nests braces, so ``^{-1}`` must collapse to
      ``^-1`` BEFORE a non-nesting ``\\mathrm{...}`` unwrap, or the unit is lost entirely.
    * **Prefer a final-answer line.** A derivation quotes many INPUT values with units; taking the
      last number-unit pair anywhere picks up an input's unit instead of the answer's.

    Returns "" when nothing unit-shaped is found — never a guess.
    """
    t = ideal_md or ""
    t = re.sub(r"\\(?:left|right|displaystyle|,|;|:|!|quad|qquad)", " ", t)
    t = re.sub(r"\^\s*\{\s*(-?\d+)\s*\}", r"^\1", t)
    t = re.sub(r"\\(?:mathrm|text|mathsf|mathbf|rm)\s*\{([^{}]*)\}", r"\1", t)
    t = t.replace("$", " ").replace("**", " ").replace("\\cdot", "·").replace("~", " ")
    t = re.sub(r"[ \t]+", " ", t)

    lines = [ln for ln in t.splitlines() if ln.strip()]
    tail = lines[-14:]                       # the final answer is stated at the end
    finals = [ln for ln in tail if _FINAL_LINE_RE.search(ln)]

    def pick(candidate_lines: list[str]) -> str:
        best = ""
        for ln in candidate_lines:
            for m in _NUM_UNIT_RE.finditer(ln):
                raw = m.group(1).strip(" .,;·⋅")
                if not raw or _UNIT_JUNK.match(raw):
                    continue
                best = raw                   # last on the line wins
        return best

    return pick(finals) or pick(tail)
