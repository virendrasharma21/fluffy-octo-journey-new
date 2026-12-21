#!/usr/bin/env python3
"""Phase F0 (physics): symmetry / coordinate / reference-frame overlay tagger.

For each corpus function, infers a natural ``preferred_coordinate_system`` and
``symmetry_class`` from its domain + docstring cues + whether it uses the
coordinate-transform machinery, plus a ``solve_frame`` / ``report_frame`` pair
when the dynamics invite a frame change (center-of-mass, rest/proper,
co-rotating, comoving, freely-falling).

CRITICAL: this is a **LABELED OVERLAY**, NOT formula-verified [v2-fix C5/C7].
Every record carries ``overlay = true``, ``formula_verified = false`` and a
``provenance`` tag. Downstream the rubric may grade *recognised the symmetry /
chose the frame* only as an ``llm_judge`` / OVERLAY criterion; the *used the
frame* numbers are formula-checkable elsewhere. The deterministic graph core
(F/G/H) and formula-verified reward MUST NOT key on these heuristic fields.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import types
from pathlib import Path

PROVENANCE = "f0_symmetry_heuristic_v1"

_RE_DOMAIN = re.compile(r"domain:\s*\[(.+?)\]")
_RE_DYN_USES = re.compile(r"dynamical_uses:\s*\"(.*?)\"", re.DOTALL)
_RE_FUNCTION = re.compile(r"function:\s*\"(.*?)\"", re.DOTALL)

# coordinate-system cue -> weight. Scored over (function + dynamical_uses + name).
CYL_CUES = ("cylindrical", "azimuth", "solenoid", "coaxial", "toroid", "carousel",
            "rotating disk", "rotating disc", "pipe flow", "annul", "helical",
            "about an axis", "around an axis", "axial symmetry", "co-rotating",
            "vortex", "waveguide")
SPH_CUES = ("spherical", "isotropic", "central force", "central potential",
            "point charge", "point source", "point mass", "hydrogen atom",
            "schwarzschild", "multipole", "solid angle", "radial distribution",
            "spherically symmetric", "shell", "monopole", "coulomb potential")
CART_CUES = ("cartesian", "planar", "plane wave", "rectangular", "slab",
            "half-space", "one-dimensional", "1d ", "rectilinear", "translational",
            "infinite plane")

# coordinate-transform machinery function-name patterns (the 37 coord fns).
_RE_COORD_MACHINERY = re.compile(
    r"(cartesian_to_|_to_cartesian|_to_cylindrical|_to_spherical|jacobian_(cyl|sph)|"
    r"scale_factors_|lame_|velocity_(cylindrical|spherical)|acceleration_(cylindrical|spherical)|"
    r"basis_vectors_time_derivative|volume_element_)",
    re.IGNORECASE,
)

# solve-frame cue -> frame label (ordered; first match wins).
FRAME_CUES: list[tuple[tuple[str, ...], str]] = [
    (("center of mass", "centre of mass", "cm frame", "two-body", "two body",
      "reduced mass", "elastic collision", "inelastic collision"), "center_of_mass"),
    (("co-rotating", "corotating", "rotating frame", "coriolis", "centrifugal",
      "pseudo-force", "fictitious force"), "co_rotating"),
    (("rest frame", "proper time", "proper length", "instantaneous rest"), "rest"),
    (("freely falling", "free-fall frame", "local inertial", "equivalence principle"),
     "freely_falling"),
    (("comoving", "cosmological rest"), "comoving"),
]


def load_corpus(py_path: Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location("physics_corpus_sym", str(py_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module spec from {py_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["physics_corpus_sym"] = mod
    spec.loader.exec_module(mod)
    return mod


def _docfield(pat: re.Pattern, doc: str) -> str:
    m = pat.search(doc)
    return m.group(1) if m else ""


def _score(text: str, cues: tuple[str, ...]) -> int:
    t = text.lower()
    return sum(t.count(c) for c in cues)


def classify_function(name: str, doc: str) -> dict:
    domain = _docfield(_RE_DOMAIN, doc).lower()
    dyn = _docfield(_RE_DYN_USES, doc)
    func = _docfield(_RE_FUNCTION, doc)
    blob = " ".join((name.replace("_", " "), func, dyn)).lower()

    is_machinery = bool(_RE_COORD_MACHINERY.search(name))

    cyl, sph, cart = _score(blob, CYL_CUES), _score(blob, SPH_CUES), _score(blob, CART_CUES)
    # machinery names self-declare their coordinate system
    if "cylindrical" in name.lower():
        cyl += 5
    if "spherical" in name.lower():
        sph += 5

    if max(cyl, sph, cart) == 0:
        coord, sym, conf = "cartesian", "translational", "low"
    elif sph >= cyl and sph >= cart:
        coord, sym, conf = "spherical", "spherical", "medium" if sph > 1 else "low"
    elif cyl >= cart:
        coord, sym, conf = "cylindrical", "axial", "medium" if cyl > 1 else "low"
    else:
        coord, sym, conf = "cartesian", "translational", "low"

    solve_frame = "lab"
    for cues, label in FRAME_CUES:
        if any(c in blob for c in cues):
            solve_frame = label
            break

    return {
        "preferred_coordinate_system": coord,
        "symmetry_class": sym,
        "solve_frame": solve_frame,
        "report_frame": "lab",
        "preferred_reference_frame": None if solve_frame == "lab" else solve_frame,
        "is_coordinate_machinery": is_machinery,
        "confidence": conf,
        "overlay": True,
        "formula_verified": False,
        "provenance": PROVENANCE,
    }


def build(mod: types.ModuleType) -> dict:
    functions: dict[str, dict] = {}
    dist = {"cartesian": 0, "cylindrical": 0, "spherical": 0}
    n_machinery = 0
    n_frame = 0
    for name, obj in vars(mod).items():
        if name.startswith("_") or not isinstance(obj, types.FunctionType):
            continue
        if getattr(obj, "__module__", None) != mod.__name__:
            continue
        doc = obj.__doc__ or ""
        rec = classify_function(name, doc)
        functions[name] = rec
        dist[rec["preferred_coordinate_system"]] = dist.get(rec["preferred_coordinate_system"], 0) + 1
        if rec["is_coordinate_machinery"]:
            n_machinery += 1
        if rec["solve_frame"] != "lab":
            n_frame += 1
    return {
        "meta": {
            "schema": "symmetry_frame_metadata_v1",
            "provenance": PROVENANCE,
            "overlay": True,
            "formula_verified": False,
            "n_functions": len(functions),
            "coord_distribution": dist,
            "n_coordinate_machinery": n_machinery,
            "n_nonlab_solve_frame": n_frame,
            "note": "LABELED OVERLAY - heuristic, NOT formula-verified. Do not key "
                    "the deterministic graph core or formula reward on these fields.",
        },
        "functions": functions,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase F0 physics symmetry/coordinate/frame overlay tagger")
    ap.add_argument("--py", required=True, help="path to the physics corpus .py")
    ap.add_argument("--units", required=False, help="unit_metadata.json (unused; accepted for orchestrator parity)")
    ap.add_argument("--output", required=True, help="path to write symmetry_frame_metadata.json")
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
    print(f"  functions={m['n_functions']} coord_dist={m['coord_distribution']} "
          f"machinery={m['n_coordinate_machinery']} nonlab_frames={m['n_nonlab_solve_frame']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
