#!/usr/bin/env python3
"""Phase F0 (physics): units / dimension / quantity-kind sidecar.

Imports the physics corpus and, for every public module-level function, reads
its ``@enforce_units`` ``.input_units`` / ``.return_unit`` and resolves each
declared unit to (SI factor, dim7, quantity_kind) using the corpus's OWN
``_unit_parse`` -- the single source of truth, never reimplemented. The result
(``data/physics/unit_metadata.json``) is consumed deterministically by the Go
physics parser (``-units``), Phase D, and decompose.

Design notes
------------
* Importing the module is SAFE: it reads decorator metadata and defines
  functions only; it never triggers the lazy ``_cooling_tables_grackle.npz``
  load (that happens on first call to a cooling function).
* ``quantity_kind`` is derived from the canonical SI **unit string** first
  (so ``J`` -> energy but ``N*m`` -> torque, ``Hz`` -> frequency but ``Bq`` ->
  activity, ``Gy`` -> absorbed_dose vs ``Sv`` -> equivalent_dose -- all of which
  are dimensionally degenerate), falling back to the dim7 vector, then ``other``
  [v2-fix C6].
* Undeclared params (the function is decorated but the author omitted a unit for
  an integer index / pure number) and undecorated functions get
  ``quantity_kind = "unit_unknown"`` [v2-fix C21]; downstream may refine.
* Offset units ``degC`` / ``degF`` are not parseable by ``_unit_parse`` (they are
  affine); they are special-cased to temperature with ``offset = true``.
* Functions listed in the corpus ``_COOLING_DEPENDENTS`` are tagged with
  ``requires_data_file`` = ``REQUIRED_DATA_FILES`` so the slicer/renderer know the
  external-table execution dependency [v2-fix C19].
"""
from __future__ import annotations

import argparse
import importlib.util
import inspect
import json
import re
import sys
import types
from pathlib import Path

# Quantity-kind override keyed on the *declared unit string* (normalized: spaces
# stripped, '*' kept). Resolves the dimensionally-degenerate cases that dim7
# alone cannot tell apart.
QUANTITY_BY_UNIT_STRING: dict[str, str] = {
    "N*m": "torque", "N m": "torque",
    "Bq": "activity", "Ci": "activity",
    "Gy": "absorbed_dose", "Sv": "equivalent_dose",
    "Hz": "frequency",
    "J*s": "action", "J s": "action",
    "eV": "energy", "erg": "energy", "cal": "energy", "kWh": "energy",
    "Hartree": "energy", "J": "energy",
    "rad": "angle", "deg": "angle", "arcmin": "angle", "arcsec": "angle",
    "mas": "angle",
    "sr": "solid_angle",
    "rad/s": "angular_velocity", "rpm": "angular_velocity",
    "W": "power", "Lsun": "power",
    "Jy": "spectral_flux_density",
    "K": "temperature",
    "T": "magnetic_flux_density", "G": "magnetic_flux_density",
    "Oe": "magnetic_field_h",
}

# Quantity-kind by dim7 = (m, kg, s, A, K, mol, rad). Exact match after rounding.
QUANTITY_BY_DIM7: dict[tuple, str] = {
    (0, 0, 0, 0, 0, 0, 0): "dimensionless",
    (1, 0, 0, 0, 0, 0, 0): "length",
    (2, 0, 0, 0, 0, 0, 0): "area",
    (3, 0, 0, 0, 0, 0, 0): "volume",
    (-1, 0, 0, 0, 0, 0, 0): "wavenumber",
    (0, 0, 1, 0, 0, 0, 0): "time",
    (0, 0, -1, 0, 0, 0, 0): "frequency",
    (0, 1, 0, 0, 0, 0, 0): "mass",
    (-3, 1, 0, 0, 0, 0, 0): "mass_density",
    (-2, 1, 0, 0, 0, 0, 0): "area_density",
    (-1, 1, 0, 0, 0, 0, 0): "linear_density",
    (1, 0, -1, 0, 0, 0, 0): "velocity",
    (1, 0, -2, 0, 0, 0, 0): "acceleration",
    (2, 0, -1, 0, 0, 0, 0): "kinematic_viscosity",
    (2, 0, -2, 0, 0, 0, 0): "specific_energy",
    (1, 1, -1, 0, 0, 0, 0): "momentum",
    (2, 1, -1, 0, 0, 0, 0): "angular_momentum",
    (1, 1, -2, 0, 0, 0, 0): "force",
    (2, 1, -2, 0, 0, 0, 0): "energy",
    (2, 1, -3, 0, 0, 0, 0): "power",
    (-1, 1, -2, 0, 0, 0, 0): "pressure",
    (-1, 1, -1, 0, 0, 0, 0): "dynamic_viscosity",
    (0, 0, 0, 0, 1, 0, 0): "temperature",
    (0, 0, 0, 1, 0, 0, 0): "current",
    (0, 0, 1, 1, 0, 0, 0): "charge",
    (2, 1, -3, -1, 0, 0, 0): "voltage",
    (1, 1, -3, -1, 0, 0, 0): "electric_field",
    (2, 1, -3, -2, 0, 0, 0): "resistance",
    (-2, -1, 3, 2, 0, 0, 0): "conductance",
    (-2, -1, 4, 2, 0, 0, 0): "capacitance",
    (2, 1, -2, -2, 0, 0, 0): "inductance",
    (2, 1, -2, -1, 0, 0, 0): "magnetic_flux",
    (0, 1, -2, -1, 0, 0, 0): "magnetic_flux_density",
    (-1, 0, 0, 1, 0, 0, 0): "magnetic_field_h",
    (0, 0, 0, 0, 0, 1, 0): "amount",
    (-3, 0, 0, 0, 0, 1, 0): "molar_concentration",
    (0, 0, 0, 0, 0, 0, 1): "angle",
    (0, 0, 0, 0, 0, 0, 2): "solid_angle",
    (0, 0, -1, 0, 0, 0, 1): "angular_velocity",
    (0, 0, -2, 0, 0, 0, 1): "angular_acceleration",
}

TEMP_OFFSET_UNITS = {"degC", "degF"}

# Non-SI engineering units the corpus declares that are outside the linear SI
# dimensional system (logarithmic, counts, information). They are not
# dimensionally resolvable (ok=false) but get a meaningful quantity_kind.
NON_SI_KIND: dict[str, str] = {
    "dB": "logarithmic_level", "dBm": "logarithmic_level", "dBi": "logarithmic_level",
    "dB/km": "attenuation_rate", "dB/cm": "attenuation_rate",
    "e-": "count", "e-/s": "count_rate",
    "bit/s": "information_rate",
}

# A declared return unit may be CONDITIONAL on a boolean flag, e.g.
# "J/m^3 if return_total=False else (J/m^3, J)" -- a flag-dependent multi-output
# function (Cluster C). Capture the PRIMARY (default-branch) unit before " if ".
_RE_CONDITIONAL_UNIT = re.compile(r"^(.+?)\s+if\s+.+\s+else\s+.+$")

# Utility / non-equation functions to skip in the sidecar (the Go parser is the
# authority on what becomes a DKG equation; these are pure infrastructure).
SKIP_FUNCS = {"convert_units", "enforce_units"}


def load_corpus(py_path: Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location("physics_corpus", str(py_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module spec from {py_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["physics_corpus"] = mod
    spec.loader.exec_module(mod)
    return mod


def classify(unit_str: str | None, dim7: list[float] | None) -> str:
    u = (unit_str or "").strip()
    if u in QUANTITY_BY_UNIT_STRING:
        return QUANTITY_BY_UNIT_STRING[u]
    if dim7 is not None:
        key = tuple(int(round(x)) if abs(x - round(x)) < 1e-9 else round(x, 6) for x in dim7)
        if key in QUANTITY_BY_DIM7:
            return QUANTITY_BY_DIM7[key]
    if u in ("", "1", "dimensionless"):
        return "dimensionless"
    return "other"


def resolve_unit(mod: types.ModuleType, unit_str: str | None) -> dict | None:
    if unit_str is None:
        return None
    raw = unit_str.strip()
    u = raw
    conditional = False
    m = _RE_CONDITIONAL_UNIT.match(u)
    if m:
        u = m.group(1).strip()
        conditional = True

    base: dict = {"unit": u, "declared_unit": raw} if conditional else {"unit": u}

    if u in TEMP_OFFSET_UNITS:
        return {**base, "factor_si": None, "dim7": [0, 0, 0, 0, 1, 0, 0],
                "quantity_kind": "temperature", "ok": True, "offset": True}
    if u in NON_SI_KIND:
        return {**base, "factor_si": None, "dim7": None,
                "quantity_kind": NON_SI_KIND[u], "ok": False, "non_si": True}
    try:
        factor, dim = mod._unit_parse(u)  # noqa: SLF001 (corpus's own resolver)
        dim7 = [float(x) for x in dim]
        return {**base, "factor_si": float(factor), "dim7": dim7,
                "quantity_kind": classify(u, dim7), "ok": True}
    except Exception as exc:  # unknown / malformed unit atom
        return {**base, "factor_si": None, "dim7": None,
                "quantity_kind": "unit_unknown", "ok": False, "error": str(exc)}


def _unknown_param() -> dict:
    return {"unit": None, "factor_si": None, "dim7": None,
            "quantity_kind": "unit_unknown", "ok": False}


def build(mod: types.ModuleType) -> dict:
    required = list(getattr(mod, "REQUIRED_DATA_FILES", ()) or ())
    cooling = set(getattr(mod, "_COOLING_DEPENDENTS", ()) or ())

    functions: dict[str, dict] = {}
    n_decorated = 0
    n_unit_unknown_params = 0
    n_unresolved_units = 0

    for name, obj in vars(mod).items():
        if name.startswith("_") or name in SKIP_FUNCS:
            continue
        if not isinstance(obj, types.FunctionType):
            continue
        if getattr(obj, "__module__", None) != mod.__name__:
            continue

        input_units = getattr(obj, "input_units", None)
        return_unit = getattr(obj, "return_unit", None)
        decorated = input_units is not None
        if decorated:
            n_decorated += 1

        try:
            sig = inspect.signature(obj)
            pnames = [
                p.name for p in sig.parameters.values()
                if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)
                and p.name != "units"
            ]
        except (ValueError, TypeError):
            pnames = list(input_units.keys()) if input_units else []

        params: dict[str, dict] = {}
        for p in pnames:
            if input_units and p in input_units:
                r = resolve_unit(mod, input_units[p])
                params[p] = r
                if r and not r.get("ok"):
                    n_unresolved_units += 1
            else:
                params[p] = _unknown_param()
                n_unit_unknown_params += 1

        # `return_unit` (the decorator's _return) may be a unit STRING, a DICT
        # {key: unit} for a multi-output dict return, or a TUPLE (unit0, ...) for a
        # multi-output tuple return. The multi-output forms are normalised into a
        # per-output-path `return_units` map (the single source of truth that lets the
        # GT builder stamp each leaf with its OWN unit instead of broadcasting one unit
        # across mixed-dimension outputs). A declared None (boolean flag / label /
        # count) resolves to a null entry. The scalar `return_unit`/`return` JSON
        # fields stay STRING-typed: for a multi-output function they hold the single
        # HOMOGENEOUS unit when every non-null output shares it (so a homogeneous
        # tuple/vector result is still graded with its unit), else null.
        return_units: dict[str, dict | None] | None = None
        scalar_return_unit: str | None
        if isinstance(return_unit, dict):
            return_units = {}
            for k, u in return_unit.items():
                r = resolve_unit(mod, u) if u not in (None, "") else None
                return_units[str(k)] = r
                if r and not r.get("ok"):
                    n_unresolved_units += 1
        elif isinstance(return_unit, (list, tuple)):
            return_units = {}
            for i, u in enumerate(return_unit):
                r = resolve_unit(mod, u) if u not in (None, "") else None
                return_units[f"[{i}]"] = r
                if r and not r.get("ok"):
                    n_unresolved_units += 1
        if return_units is not None:
            # homogeneous-primary fallback: unique non-null unit shared by all outputs
            uniq = {r["unit"] for r in return_units.values() if r and r.get("unit")}
            scalar_return_unit = next(iter(uniq)) if len(uniq) == 1 else None
            ret = resolve_unit(mod, scalar_return_unit) if scalar_return_unit else None
        else:
            scalar_return_unit = return_unit  # plain string or None
            ret = resolve_unit(mod, return_unit)
            if ret and not ret.get("ok"):
                n_unresolved_units += 1

        functions[name] = {
            "decorated": decorated,
            "return_unit": scalar_return_unit,
            "return": ret,
            "return_units": return_units,
            "params": params,
            "requires_data_file": list(required) if name in cooling else [],
        }

    return {
        "meta": {
            "schema": "unit_metadata_v1",
            "source_module": mod.__name__,
            "n_functions": len(functions),
            "n_decorated": n_decorated,
            "n_undecorated": len(functions) - n_decorated,
            "n_unit_unknown_params": n_unit_unknown_params,
            "n_unresolved_units": n_unresolved_units,
            "required_data_files": required,
            "n_cooling_dependents": len(cooling),
        },
        "functions": functions,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase F0 physics unit/dimension/quantity-kind sidecar")
    ap.add_argument("--py", required=True, help="path to the physics corpus .py")
    ap.add_argument("--output", required=True, help="path to write unit_metadata.json")
    args = ap.parse_args()

    py_path = Path(args.py).resolve()
    if not py_path.exists():
        print(f"ERROR: physics corpus not found: {py_path}", file=sys.stderr)
        return 2

    mod = load_corpus(py_path)
    data = build(mod)

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    m = data["meta"]
    print(f"wrote {out_path}")
    print(f"  functions={m['n_functions']} decorated={m['n_decorated']} "
          f"undecorated={m['n_undecorated']}")
    print(f"  unit_unknown_params={m['n_unit_unknown_params']} "
          f"unresolved_units={m['n_unresolved_units']} "
          f"cooling_dependents={m['n_cooling_dependents']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
