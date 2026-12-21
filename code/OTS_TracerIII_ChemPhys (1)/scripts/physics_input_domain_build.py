"""Harvest `input_domain` blocks for the physics corpus (P0a).

WHY THIS EXISTS
---------------
`regime_gate.eval_predicates` evaluates a hard `condition_evaluable` against
`inputs_used`. The predicates in the DKG are written against the docstring
`param_name` (`Z`, `E_MeV`); `inputs_used` carries the lowercase `param_key`
(`z`, `e_mev`). The lookup raises NameError and the predicate is silently
skipped -- 1104 of 2201 hard preconditions (50.2%) never executed, in both the
GT gate and the fabricator's value-chooser cross-check.

Two further defects share the same root -- a *global* variable node standing in
for a *per-equation* parameter:

  * COLLISION. 14 equations map two distinct parameters onto one `param_key`
    and one `variable_id` (`bethe_bloch_approx` z=projectile charge and
    Z=absorber atomic number both -> `param_key='z'`, `var:z--dimensionless`).
    `fabricator.describe()` writes `spec[param_key] = ...`, so the second
    silently overwrites the first and ONE value is passed to BOTH parameters.

  * HOMONYM. 1183 variables are shared across 5892 (variable, equation) pairs,
    each carrying a single global `valid_range`: `var:t--temperature` serves 215
    equations, `var:m--mass` is capped at 1000 kg, and `var:z--dimensionless`
    applies a cosmological-redshift band (0..10, "typical galaxy/BAO surveys")
    to a nuclear atomic number. 0 of 11955 appearances carry a per-appearance
    `threshold` (chemistry's graph does).

`input_domain` -- ported from `chemistry_functions_10_06_2026.py` -- fixes all
three STRUCTURALLY rather than by patching the gate: it is keyed on the REAL
parameter name and lives on the FUNCTION, so there is exactly one namespace
(no casing gap, no collision) and bounds are inherently per-equation (no
homonym collapse). `dkg_chemistry_postprocess.py` R3 then projects it into
`implicit_constraints.condition_evaluable`, which is what the GT gate and the
value-chooser already read.

WHAT THIS SCRIPT DOES
---------------------
Deterministic harvest only -- no API key, no LLM. It emits what the repository
already knows and marks the rest as an explicit worklist, because a bound
invented here would reject real ground truth. Chemistry's rule is adopted
verbatim: two independent sources must agree before a predicate may reject GT.

  unit         <- @enforce_units decorator (3120/3143 functions; CODE-TRUE)
  return_unit  <- @enforce_units(_return=...)
  note         <- the `:param:` docstring text
  min/max      <- the variable node's valid_range, ONLY when that variable
                  serves exactly one equation. A shared variable emits
                  bounds_from='homonym-unresolved' with null bounds rather than
                  a band known to be wrong for this call site.
  sign         <- an existing single-variable hard predicate (`x > 0`)
  couplings    <- existing multi-variable hard predicates, kept verbatim: they
                  are ALREADY written in param_name space, so moving the
                  namespace to param_name makes all 1104 correct instead of
                  discarding them. The predicates were never wrong; the
                  namespace was.

Output is a JSON sidecar + a coverage report. Injection into the corpus
docstrings is P0b (`physics_input_domain_inject.py`); this step writes nothing
into the corpus.

Usage:
    python scripts/physics_input_domain_build.py [--corpus PATH] [--dkg PATH]
                                                 [--out PATH] [--report PATH]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from tracer_kb.rlvr_physics.physics_eval_bridge import QUANTITY_RANGES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DKG = ROOT / "data" / "graph" / "dkg_enriched_physics.json"
OUT = ROOT / "data" / "File" / "_physics_input_domain.json"
REPORT = ROOT / "data" / "File" / "_physics_input_domain_report.json"

# A parameter name we are willing to call integral without a second source.
# Deliberately narrow: a wrong `integer` flag makes the sampler draw a value the
# function cannot accept, which fails GT for a reason the prompt cannot express.
_INTEGER_NAMES = {"Z", "A", "N", "n_mode", "n_level", "n_quantum", "n_electrons",
                  "n_protons", "n_neutrons", "n_particles", "n_steps", "n_states"}
_INTEGER_NOTE = re.compile(r"\b(integer|quantum number|principal quantum|"
                           r"number of (?:particles|electrons|protons|neutrons|modes|states))\b",
                           re.I)

_SIGN_FROM_PRED = {">": "positive", ">=": "non_negative"}

# ── reviewer overrides (chemistry's REVIEWER_BOUNDS / REVIEWER_COUPLINGS pattern) ──
# Curated physics the corpus does not state and the graph cannot infer. Kept small and
# justified per entry, because a wrong hard predicate REJECTS VALID ground truth --
# chemistry's rule holds: two independent sources must agree before a predicate may
# reject GT. This is also the only sanctioned place for such a correction; hand-editing
# the graph is overwritten by the next postprocess run.

# Semi-empirical valley of stability, Z_v(A) = A / (1.98 + 0.0155*A^(2/3)), with a
# deliberately loose tolerance: a "does this nuclide exist at all" guard, not a nuclide
# table. Verified against real beta emitters H-3, C-14, O-20, Fe-59, Cs-137, Os-190 and
# U-238 (all pass) and against case_57's fabricated Z=9 / A=190 (rejected -- that is
# fluorine-190, roughly 150 neutrons past the drip line, which the corpus function
# happily evaluated because A shifts the answer only 0.3% across a 9.5x error).
_VALLEY = ("abs(Z - A/(1.98 + 0.0155*A**(2.0/3.0))) <= "
           "0.25*A/(1.98 + 0.0155*A**(2.0/3.0)) + 2")

_REVIEWER_COUPLINGS: dict[str, list[str]] = {
    # Only where (Z, A) name ONE nuclide that must physically exist.
    "beta_decay_spectrum_fermi":     [f"must hold: {_VALLEY}"],
    "fission_energy_release":        [f"must hold: {_VALLEY}"],
    "mirror_nuclei_mass_difference": [f"must hold: {_VALLEY}"],
    # DELIBERATELY EXCLUDED -- do not "complete the set" by adding these:
    #   semi_empirical_mass_formula, liquid_drop_fission_barrier
    #       Evaluating binding energy ACROSS the (Z, A) plane, unbound nuclei included,
    #       is precisely what they are for; the guard would break their purpose.
    #   bethe_bloch_approx, landau_energy_loss_most_probable,
    #   radiation_length_approximate, radiation_length_fn
    #       Z and A describe an ABSORBER MATERIAL (A is molar mass in g/mol), not a
    #       nuclide. Pattern-matching {Z, A} across all nine without reading what the
    #       parameters mean is the same shallow inference that produced case_57.
}

# Z / A are integer counts with hard physical ceilings, but their variable nodes are
# homonym-shared (var:z--dimensionless spans 88 equations carrying a COSMOLOGICAL
# REDSHIFT band of 0..10), so the graph cannot supply them.
_Z_HI = (118.0, "proton number; 118 is the heaviest synthesised element")
_A_HI = (300.0, "mass number; 300 is beyond the heaviest known nuclide")
_NUCLIDE_FNS = ("beta_decay_spectrum_fermi", "fission_energy_release",
                "mirror_nuclei_mass_difference", "semi_empirical_mass_formula",
                "liquid_drop_fission_barrier", "bethe_bloch_approx",
                "landau_energy_loss_most_probable", "radiation_length_approximate",
                "radiation_length_fn")
_REVIEWER_BOUNDS: dict[tuple[str, str], tuple[float, float, str]] = {}
for _fn in _NUCLIDE_FNS:
    # beta_decay_spectrum_fermi documents Z=0 as "disable the Coulomb correction"
    # (F=1, bare statistical shape), so 0 is a legal draw there and nowhere else.
    _z_lo = 0.0 if _fn == "beta_decay_spectrum_fermi" else 1.0
    _REVIEWER_BOUNDS[(_fn, "Z")] = (_z_lo, _Z_HI[0], _Z_HI[1])
    _REVIEWER_BOUNDS[(_fn, "A")] = (1.0, _A_HI[0], _A_HI[1])


# ─────────────────────────────────────────────────────────────── corpus parsing
def enforce_units_map(node: ast.FunctionDef) -> dict[str, str]:
    """The @enforce_units keyword mapping: param name -> code-true unit string."""
    for dec in node.decorator_list:
        if isinstance(dec, ast.Call) and getattr(dec.func, "id", "") == "enforce_units":
            out: dict[str, str] = {}
            for kw in dec.keywords:
                if kw.arg and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                    out[kw.arg] = kw.value.value
            return out
    return {}


def param_notes(doc: str) -> dict[str, str]:
    """`:param X: "..."` -> {X: text}. Values are quoted strings spanning one line."""
    notes: dict[str, str] = {}
    for m in re.finditer(r'^\s*:param\s+([A-Za-z_]\w*)\s*:\s*"?(.*?)"?\s*$', doc, re.M):
        notes[m.group(1)] = m.group(2).strip()
    return notes


def signature(node: ast.FunctionDef) -> list[tuple[str, Any]]:
    """(name, default) for every positional/keyword arg, in declaration order."""
    args = list(node.args.args) + list(node.args.kwonlyargs)
    defaults: list[Any] = [None] * (len(node.args.args) - len(node.args.defaults)) + \
                          list(node.args.defaults) + list(node.args.kw_defaults)
    out = []
    for i, a in enumerate(args):
        d = defaults[i] if i < len(defaults) else None
        val = d.value if isinstance(d, ast.Constant) else None
        out.append((a.arg, val))
    return out


# ─────────────────────────────────────────────────────────── predicate analysis
def identifiers(expr: str) -> set[str] | None:
    try:
        return {n.id for n in ast.walk(ast.parse(expr, mode="eval")) if isinstance(n, ast.Name)}
    except Exception:  # noqa: BLE001 -- unparseable predicate; caller drops it
        return None


# ── stated-limit extraction from the `:param:` prose ─────────────────────────────
# The docstring-enrichment pass left real physics in these descriptions: 53% of the 8841
# param docs state a limit, and the useful ones are UNIT-BEARING, frequently giving the
# code-true SI form alongside the practitioner's unit --
#   "typical metals 2-5 eV (~3.2e-19 to 8e-19 J)"   for a param whose @enforce_units is 'J'.
# Taking the first number pair would bind 2..5 to a joules parameter: wrong by 1e19. So a
# range is accepted ONLY when its trailing unit token matches the parameter's code-true
# unit (or the parameter is dimensionless and the range carries no unit). Ambiguity is
# resolved by skipping, never by guessing.
# Order matters: the bare-number branch would match the "10" of "10^28" and leave "^28"
# behind, silently turning 10^28-10^30 into the range 10..28. Power forms come first.
_NUM = (r"(?:[-+]?\d+(?:\.\d+)?\s*[xX*]\s*10\s*\^?\s*\{?[-+]?\d+\}?"
        r"|[-+]?10\s*(?:\^|\*\*)\s*\{?[-+]?\d+\}?"
        r"|[-+]?\d+(?:\.\d+)?[eE][-+]?\d+"
        r"|[-+]?\d+(?:\.\d+)?)")
_RANGE = re.compile(
    rf"({_NUM})\s*(?:to|–|—|-|−)\s*({_NUM})\s*([A-Za-zµΩ°%][A-Za-z0-9µΩ°/^*_.\-]*)?")
_DIMLESS = {"dimensionless", "", None, "1", "fraction", "ratio"}
# A dimensionless range is normally followed by ordinary prose, not a unit ("1.5-2.5 for
# most metals"). Treating that trailing word as a unit token is what made 293 stated ranges
# look unit-mismatched. These are the words that actually occur there; anything NOT in this
# list is still treated as a real unit, so a genuine unit can never be mistaken for prose.
_PROSE_AFTER_RANGE = {
    "for", "in", "of", "and", "or", "with", "at", "to", "the", "a", "an", "depending",
    "typical", "typically", "range", "ranges", "about", "roughly", "approximately",
    "per", "across", "over", "from", "than", "but", "while", "giving", "gives", "is",
    "are", "which", "that", "this", "these", "those", "when", "where", "if", "so",
    "hence", "thus", "e", "eg", "i", "ie", "cf", "see", "note", "here", "above", "below",
}


def _num(tok: str) -> float | None:
    t = tok.replace(" ", "").replace("{", "").replace("}", "")
    m = re.fullmatch(r"([-+]?[\d.]+)[xX*]10\^?([-+]?\d+)", t)
    if m:
        return float(m.group(1)) * 10.0 ** int(m.group(2))
    m = re.fullmatch(r"([-+]?)10(?:\^|\*\*)([-+]?\d+)", t)
    if m:
        return (-1.0 if m.group(1) == "-" else 1.0) * 10.0 ** int(m.group(2))
    try:
        return float(t)
    except ValueError:
        return None


def _unit_matches(tok: str | None, code_unit: str | None) -> bool:
    """Compare a prose unit token against the @enforce_units unit, ignoring case and the
    prose habits of pluralising or appending a clause ('J).' / 'K,' / 'm^2;')."""
    if code_unit in _DIMLESS:
        # No token at all, or ordinary prose continuing the sentence -- both mean "no unit".
        return tok is None or re.sub(r"[^A-Za-z]", "", tok).lower() in _PROSE_AFTER_RANGE
    if not tok or not code_unit:
        return False
    a = re.sub(r"[^A-Za-z0-9^*/_.-]", "", tok).rstrip("s").lower()
    b = re.sub(r"[^A-Za-z0-9^*/_.-]", "", code_unit).rstrip("s").lower()
    return bool(a) and (a == b or a.replace("**", "^") == b.replace("**", "^"))


def bounds_from_param_doc(text: str, code_unit: str | None) -> tuple[float, float, str] | None:
    """The stated range whose unit matches the code-true unit, or None if none/ambiguous."""
    if not text:
        return None
    hits: list[tuple[float, float, str]] = []
    for m in _RANGE.finditer(text):
        lo, hi = _num(m.group(1)), _num(m.group(2))
        if lo is None or hi is None or lo >= hi:
            continue
        if not all(map(math_isfinite, (lo, hi))):
            continue
        if _unit_matches(m.group(3), code_unit):
            hits.append((lo, hi, m.group(0).strip()))
    if not hits:
        return None
    if len(hits) == 1:
        return hits[0]
    # Several stated ranges for the same parameter (emissivity "0.02-0.1" for polished metal
    # AND "0.9-0.98" for a blackbody; a polarisation "0 to 1" conventionally, "-1 to +1"
    # generally). They are alternative regimes of the SAME parameter, so the band must be
    # their UNION -- the same rule that governs dynamical_uses: cover every use the corpus
    # names, and no more. Dropping to a generic floor instead would discard real physics.
    lo = min(h[0] for h in hits)
    hi = max(h[1] for h in hits)
    return lo, hi, " | ".join(h[2] for h in hits[:3])


def math_isfinite(x: float) -> bool:
    return x == x and x not in (float("inf"), float("-inf"))


class _RenameIds(ast.NodeTransformer):
    """Rewrite identifiers by an explicit map (never a string substitution: `Z` must not
    match inside `Z_eff`)."""

    def __init__(self, mapping: dict[str, str]) -> None:
        self.mapping = mapping

    def visit_Name(self, node: ast.Name) -> ast.Name:  # noqa: N802
        node.id = self.mapping.get(node.id, node.id)
        return node


def sign_from_predicate(expr: str, pname: str) -> str | None:
    """`x > 0` / `x >= 0` -> a sign flag, but ONLY for that exact parameter."""
    m = re.fullmatch(rf"\s*{re.escape(pname)}\s*(>=|>)\s*0(?:\.0*)?\s*", expr)
    return _SIGN_FROM_PRED.get(m.group(1)) if m else None


# ────────────────────────────────────────────────────────────────────── harvest
def build(corpus: Path, dkg_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    src = corpus.read_text(encoding="utf-8")
    tree = ast.parse(src)
    dkg = json.loads(dkg_path.read_text(encoding="utf-8"))

    eq_by_fn = {e["func_name"]: e for e in dkg["equations"] if e.get("func_name")}
    var_by_id = {v["node_id"]: v for v in dkg["variables"]}
    # How many DISTINCT equations each variable serves. >1 means its single global
    # valid_range cannot be trusted as this call site's band (the homonym defect).
    eq_span: dict[str, int] = {
        v["node_id"]: len({a.get("equation_id") for a in (v.get("appears_in") or [])})
        for v in dkg["variables"]
    }

    domains: dict[str, Any] = {}
    st: Counter[str] = Counter()
    worklist: dict[str, list[str]] = defaultdict(list)

    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        fname = node.name
        # Private helpers (_udim, _unit_eval, _safe_derivative, ...) are unit/derivative
        # infrastructure, not physics equations: absent from the DKG, no docstring to
        # carry a block, and nothing for a value-chooser to sample. Skipping them here
        # keeps corpus coverage at 100% of the real equations.
        if fname.startswith("_"):
            st["private_helpers_skipped"] += 1
            continue
        st["functions"] += 1
        doc = ast.get_docstring(node) or ""
        units = enforce_units_map(node)
        notes = param_notes(doc)
        eq = eq_by_fn.get(fname)

        # param_name -> variable_id, straight from the graph's own appearance rows
        var_of: dict[str, str] = {}
        if eq:
            for iv in (eq.get("input_variables") or []):
                pn = iv.get("param_name")
                if pn and iv.get("variable_id"):
                    var_of[pn] = iv["variable_id"]

        hard = [(ic.get("condition_evaluable") or "").strip()
                for ic in ((eq or {}).get("implicit_constraints") or [])
                if ic.get("binding") == "hard" and (ic.get("condition_evaluable") or "").strip()]

        params: dict[str, Any] = {}
        pnames = {p for p, _ in signature(node)}
        for pname, default in signature(node):
            st["params"] += 1
            spec: dict[str, Any] = {}

            unit = units.get(pname)
            if unit:
                spec["unit"] = unit
                st["unit_from_decorator"] += 1
            else:
                worklist["missing_unit"].append(f"{fname}.{pname}")

            # ── sign FIRST: the general-wide fallback below consumes it ──
            # The corpus's own hard predicates (`x > 0`) are independent of any bound, so
            # this can and must be resolved before the bounds are chosen. Deriving it
            # afterwards left `spec["sign"]` unset when the fallback read it, opening 19
            # declared-positive parameters at -1e30: a negative electron number density,
            # a negative spring constant, a negative mobility.
            for _expr in hard:
                _s = sign_from_predicate(_expr, pname)
                if _s:
                    spec["sign"] = _s
                    st["sign_from_predicate"] += 1
                    break

            # ── bounds: reviewer wins, else a variable this equation does not share ──
            rb = _REVIEWER_BOUNDS.get((fname, pname))
            vid = var_of.get(pname)
            vr = (var_by_id.get(vid) or {}).get("valid_range") if vid else None
            stated = bounds_from_param_doc(notes.get(pname) or "", unit)
            if rb:
                spec["min"], spec["max"] = rb[0], rb[1]
                spec["bounds_from"] = "reviewer"
                spec["bounds_note"] = rb[2]
                st["bounds_from_reviewer"] += 1
            elif stated:
                # Highest evidence available: the corpus author wrote this limit for THIS
                # parameter of THIS equation, in the unit the code consumes. It outranks the
                # variable node, whose range is global and frequently a homonym's.
                spec["min"], spec["max"] = stated[0], stated[1]
                spec["bounds_from"] = "param-doc"
                spec["bounds_note"] = f"stated in the parameter description: {stated[2]}"
                st["bounds_from_param_doc"] += 1
            elif vid and eq_span.get(vid, 0) > 1:
                spec["min"] = spec["max"] = None
                spec["bounds_from"] = "homonym-unresolved"
                spec["homonym_span"] = eq_span[vid]
                worklist["homonym_bounds"].append(f"{fname}.{pname} ({vid} in {eq_span[vid]} eqs)")
                st["bounds_homonym_blocked"] += 1
            elif isinstance(vr, dict) and vr.get("min") is not None and vr.get("max") is not None:
                spec["min"], spec["max"] = vr["min"], vr["max"]
                spec["bounds_from"] = "variable-node-exclusive"
                st["bounds_from_variable"] += 1
            else:
                spec["min"] = spec["max"] = None
                spec["bounds_from"] = "unresolved"
                worklist["missing_bounds"].append(f"{fname}.{pname}")
                st["bounds_missing"] += 1

            # ── quantity-kind FLOOR for anything still unbounded ──
            # Broad but PHYSICAL, and strictly better than what it replaces: leaving the
            # bound null makes the sampler fall back to the variable node's single global
            # valid_range, which for a homonym-shared variable is not merely wide but WRONG
            # -- atomic number Z inheriting `var:z--dimensionless`'s cosmological-redshift
            # band of 0..10. A correct wide band beats an incorrect narrow one. Labelled
            # distinctly so a later per-equation authoring pass (chemistry's
            # `bounds_from='per-equation'`, which is where 4178 of its 4411 bounds come
            # from) can tell a real band from this floor and overwrite it.
            if spec["min"] is None and vid:
                kind = (var_by_id.get(vid) or {}).get("economic_type")
                qr = QUANTITY_RANGES.get(kind or "")
                # QUANTITY_RANGES["dimensionless"] is (0, 10), which is simply false as a
                # physical statement: a relative permittivity is 11.7 for silicon and 80 for
                # water, a ferroelectric static permittivity reaches 1e4, a metal's is
                # NEGATIVE, a Reynolds number reaches 1e9 and a Lundquist number 1e14. Taken
                # literally it capped 660 parameters at 10 -- including the nuclear mass
                # number A, making the binding-energy curve unable to reach iron-56. Being
                # dimensionless says nothing about magnitude, so the honest floor is wide.
                if (kind or "").lower() == "dimensionless":
                    sgn0 = spec.get("sign")
                    qr = ((1e-12, 1e12) if sgn0 == "positive"
                          else (0.0, 1e12) if sgn0 == "non_negative" else (-1e12, 1e12))
                if qr and qr[0] < qr[1]:
                    spec["min"], spec["max"] = float(qr[0]), float(qr[1])
                    spec["bounds_from"] = "quantity-kind-floor"
                    spec.setdefault("note", f"broad physical band for quantity kind "
                                            f"{kind!r}; not a per-equation bound")
                    st["bounds_quantity_kind_floor"] += 1

            # ── last resort: a GENERAL equation gets a very wide, sign-respecting band ──
            # Some corpus entries are general relations or pure-math identities with no
            # quantity kind to anchor to (`unit_unknown` / `other`). Leaving them null sends
            # the sampler back to the variable node's global range -- the homonym trap. A
            # deliberately huge band is the honest statement "this is not physically
            # narrowed", and it still excludes the wrong SIGN, which is the one thing the
            # corpus does assert for many of them.
            # ORDERING: `sign` is determined ABOVE this point for exactly this reason. An
            # earlier revision computed the sign AFTER the bounds, so `spec.get("sign")`
            # was always None here and every general-wide band opened at -1e30 -- giving a
            # negative floor to 19 parameters the corpus explicitly declares positive
            # (a negative electron number density, a negative spring constant). If this
            # block is ever moved, move the sign determination with it.
            if spec["min"] is None:
                sgn = spec.get("sign")
                lo, hi = ((1e-30, 1e30) if sgn == "positive" else
                          (0.0, 1e30) if sgn == "non_negative" else (-1e30, 1e30))
                spec["min"], spec["max"] = lo, hi
                spec["bounds_from"] = "general-wide"
                spec.setdefault("note", "general/unanchored parameter; intentionally very "
                                        "wide bounds, sign respected")
                st["bounds_general_wide"] += 1

            # `note` is RANGE rationale (chemistry's usage), not the parameter description
            # -- the description already lives in the docstring and in the graph's
            # `local_description`. It must also stay short: the postprocess reads the block
            # with a single-line regex, so every note lands on one physical line.
            doc_note = notes.get(pname)
            if spec.get("bounds_note"):
                spec["note"] = spec.pop("bounds_note")
                st["note_from_reviewer"] += 1
            elif isinstance(vr, dict) and vr.get("range_note") and spec["bounds_from"] == "variable-node-exclusive":
                spec["note"] = str(vr["range_note"])[:200]
                st["note_from_range_note"] += 1
            elif spec["bounds_from"] == "homonym-unresolved":
                spec["note"] = (f"bounds unresolved: the variable node is shared by "
                                f"{spec['homonym_span']} equations, so its global range is not "
                                f"this call site's band")
                st["note_homonym_marker"] += 1
            elif doc_note:
                spec["note"] = re.split(r"(?<=[.;])\s", doc_note)[0][:200]
                st["note_from_docstring"] += 1

            # Bounds-derived sign is the weaker fallback and necessarily runs after the
            # bounds; it only applies where a predicate did not already settle it.
            if not spec.get("sign"):
                lo = spec.get("min")
                if isinstance(lo, (int, float)) and lo >= 0 and spec["bounds_from"] == "variable-node-exclusive":
                    spec["sign"] = "non_negative"
                    st["sign_from_bounds"] += 1

            if pname in _INTEGER_NAMES or (doc_note and _INTEGER_NOTE.search(doc_note)):
                spec["integer"] = True
                st["integer_flagged"] += 1

            if default is not None and not isinstance(default, bool):
                spec["default"] = default

            spec["role"] = "input"
            params[pname] = spec

        # ── couplings: existing MULTI-variable hard predicates, kept verbatim ──
        # They are already written in param_name space -- the very reason they never
        # evaluated against param_key inputs. Re-homing the namespace to param_name
        # makes them correct; discarding them would throw away real constraints.
        # A single-variable predicate is kept too UNLESS `sign` already captures it
        # exactly. `Z * 0.0072973525693 < 1.0` (alpha*Z < 1, the relativistic Fermi
        # function's domain of validity) is single-variable and is NOT a sign form --
        # dropping it would silently discard a real domain-of-validity constraint.
        # Only the exact `x > 0` / `x >= 0` forms are redundant with `sign`.
        sign_exprs = {e for p, s in params.items() if s.get("sign")
                      for e in hard if sign_from_predicate(e, p)}
        couplings: list[str] = []
        for expr in hard:
            ids = identifiers(expr)
            if ids is None:
                st["coupling_unparseable"] += 1
                continue
            free = {i for i in ids if i not in {"abs", "min", "max", "sqrt", "log", "log10",
                                                "exp", "sin", "cos", "tan", "pi", "e"}}
            if not free:
                continue                      # constant predicate, nothing to bind
            if expr in sign_exprs:
                st["coupling_redundant_with_sign"] += 1
                continue
            # Accept a predicate written in EITHER namespace and normalise to param_name.
            # `dkg_physics_input_domain_apply.py` rewrites the graph's predicates into
            # param_key space, so a re-harvest of an already-applied graph would otherwise
            # drop them all as "unknown name" -- the harvester must be idempotent with
            # respect to its own downstream step. Case-insensitive only where the match is
            # UNAMBIGUOUS: two params differing solely by case (bethe_bloch_approx z / Z)
            # must never be silently conflated.
            if not free <= pnames:
                lower = defaultdict(list)
                for n in pnames:
                    lower[n.lower()].append(n)
                back = {n: lower[n.lower()][0] for n in free
                        if n not in pnames and len(lower.get(n.lower(), [])) == 1}
                if not (free - set(back)) <= pnames:
                    worklist["coupling_names_off_signature"].append(f"{fname}: {expr}")
                    st["coupling_dropped_unknown_name"] += 1
                    continue
                expr = ast.unparse(_RenameIds(back).visit(ast.parse(expr, mode="eval")))
                st["coupling_renormalised_to_param_name"] += 1
            couplings.append(f"must hold: {expr}")
            st["coupling_kept"] += 1
            st["coupling_kept_single_var" if len(free) == 1 else "coupling_kept_cross_input"] += 1

        for rc in _REVIEWER_COUPLINGS.get(fname, []):
            if rc not in couplings:
                couplings.append(rc)
                st["coupling_from_reviewer"] += 1

        idom: dict[str, Any] = {
            "solves_for": None,
            "params": params,
            "return_unit": units.get("_return") or (eq or {}).get("return_unit"),
        }
        if couplings:
            idom["couplings"] = couplings
        domains[fname] = idom

    report = {
        "stats": dict(st),
        "worklist_counts": {k: len(v) for k, v in worklist.items()},
        "worklist": {k: v[:200] for k, v in worklist.items()},
    }
    return domains, report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=CORPUS)
    ap.add_argument("--dkg", type=Path, default=DKG)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--report", type=Path, default=REPORT)
    a = ap.parse_args()

    domains, report = build(a.corpus, a.dkg)

    # Every emitted block must round-trip through ast.literal_eval, because P0b
    # writes it into a docstring and the postprocess reads it back with exactly that.
    bad = []
    for fn, idom in domains.items():
        try:
            if ast.literal_eval(repr(idom)) != idom:
                bad.append(fn)
        except Exception as exc:  # noqa: BLE001
            bad.append(f"{fn}: {exc}")
    report["literal_eval_round_trip_failures"] = bad

    a.out.write_text(json.dumps(domains, indent=1, ensure_ascii=False), encoding="utf-8")
    a.report.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    s = report["stats"]
    print(f"functions            : {s.get('functions', 0)}")
    print(f"parameters           : {s.get('params', 0)}")
    print(f"  unit from decorator: {s.get('unit_from_decorator', 0)}")
    print(f"  note from docstring: {s.get('note_from_docstring', 0)}")
    print(f"  bounds trusted     : {s.get('bounds_from_variable', 0)}")
    print(f"  bounds homonym-blocked : {s.get('bounds_homonym_blocked', 0)}")
    print(f"  bounds unresolved  : {s.get('bounds_missing', 0)}")
    print(f"  sign (predicate/bounds): {s.get('sign_from_predicate', 0)}/{s.get('sign_from_bounds', 0)}")
    print(f"  integer flagged    : {s.get('integer_flagged', 0)}")
    print(f"couplings kept       : {s.get('coupling_kept', 0)}"
          f"   dropped(unknown name): {s.get('coupling_dropped_unknown_name', 0)}")
    print(f"round-trip failures  : {len(bad)}")
    print(f"\nwrote {a.out}\n      {a.report}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
