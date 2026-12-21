"""Sync the `input_domain` sidecar FROM the corpus .py (bad-physics-report FIX-1).

WHY THIS EXISTS
---------------
`regime_gate.check_input_domain_bands` -- the gate that rejects an input drawn outside
its own documented band -- does NOT read the corpus file. It reads the sidecar
`data/File/_physics_input_domain.json` (via `regime_gate._corpus_input_domain`). The two
drifted apart:

    corpus .py declares `input_domain:`      3081 functions
    sidecar entries carrying `params`        2922 functions
    declared in .py, absent/empty in sidecar  201 functions   <-- unprotected

For those 201 the lookup returns `{}`, the checker returns `[]`, and the case ships. A
missing entry is indistinguishable from a clean pass. Measured consequence (bad-physics
audit of 20,049 stumped cases):

    enz_angular_frequency  declares gamma_drude max = 5e14
    a shipped case ran it at          6.73e14        (1.35x outside)
    touschek_loss_rate     46 bad cases / 60 uses = 77%  -- the worst function in the report

Both sit in the blind spot. The bands are NOT missing from the repository -- they are in
the corpus docstrings, carrying the reviewed provenance (`quantity-kind-floor+reviewed`)
that `physics_input_domain_build.py` could not derive from the DKG alone. The corpus .py
is therefore the AUTHORITY here and this script projects it into the sidecar the gate
actually reads.

Relationship to the other two scripts (they are a pipeline, not alternatives):

    physics_input_domain_build.py    DKG + corpus  -> sidecar     (P0a, first derivation)
    physics_input_domain_inject.py   sidecar       -> corpus .py  (P0b, + human review)
    physics_input_domain_sync.py     corpus .py    -> sidecar     (THIS, closes the loop)

Run this after ANY edit to a corpus `input_domain:` block, otherwise the edit is inert:
the gate keeps reading the stale sidecar.

COVERAGE ASSERTION
------------------
Exits non-zero when a function declares `input_domain:` in the corpus but does not end up
in the sidecar with non-empty `params`. That is the check whose absence let the 201 sit
unnoticed -- a silent partial sync is the defect, not the symptom.

Usage:
    python scripts/physics_input_domain_sync.py [--corpus PATH] [--out PATH]
                                                [--check] [--quiet]

    --check   report drift and exit non-zero; write nothing (for CI / pre-run gating)
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CORPUS = REPO_ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DEFAULT_OUT = REPO_ROOT / "data" / "File" / "_physics_input_domain.json"
DEFAULT_BOUNDS_OUT = REPO_ROOT / "data" / "File" / "_physics_output_bounds.json"

# The FIRST explicit bracketed range stated in a `:return:` line is that return's own range.
# Anything later in the sentence is describing a PARAMETER, which is the trap this rule exists
# to avoid (bad-physics audit, FIX-2):
#     elliptic_integral_e  ":return: ... in the closed range [1, pi/2] ... as k_mod goes from 0 to 1"
#                          -> first bracket [1, pi/2]; a "0 to 1" match would wrongly cap it at 1
#     jacobi_elliptic_..   ":return: ... bounded in [-1, 1] for m in [0,1]"
#                          -> first bracket [-1, 1]; matching [0,1] would read the PARAMETER m
#                             (exactly the false positive the audit dismissed)
#     von_neumann_entropy  no bracket in :return: (its 0<=lambda<=1 is about eigenvalues)
_RETURN_BRACKET = re.compile(r"\[\s*(-?[0-9][0-9.eE+-]*)\s*,\s*([^\]]{1,12}?)\s*\]")
_UNIT_INTERVALS = {("0", "1"), ("0", "1.0"), ("0.0", "1.0"), ("-1", "1"), ("-1.0", "1.0")}

# return_unit -> metres per second per that unit. EXACT strings only: `m/s^2` (22 corpus
# accelerations), `kg*m/s` (8 momenta) and `km/s/Mpc` (2 Hubble rates) must never be read as
# speeds. Conditional units such as "J if return_group_velocity=False else m/s" are excluded
# outright -- the branch is not knowable from metadata.
_SPEED_UNITS = {"m/s": 1.0, "m s^-1": 1.0, "m*s^-1": 1.0, "m.s^-1": 1.0,
                "km/s": 1.0e3, "cm/s": 1.0e-2}


def harvest_corpus(corpus_path: Path
                   ) -> tuple[dict[str, dict[str, Any]], list[str], dict[str, int]]:
    """`({func_name: input_domain_dict}, unparseable, {func_name: arity})`.

    The block is a single-line Python dict literal in the docstring, so `literal_eval`
    parses it exactly -- no regex, no eval. A function whose block does not parse is
    returned in the second element rather than skipped silently: an unparseable block is
    the same failure mode as a missing one (the gate gets nothing) and must be visible.

    Arity is returned because it is what makes an empty `params` legible. 199 corpus
    functions declare `input_domain:` with `params: {}` and every one of them is a
    ZERO-ARGUMENT constant (`packing_fraction_fcc`, `lorenz_number`,
    `quantum_of_conductance`) -- nothing to bound, so empty is correct. Only a function
    that TAKES arguments and still has no params is a real coverage hole.
    """
    src = corpus_path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    out: dict[str, dict[str, Any]] = {}
    bad: list[str] = []
    arity: dict[str, int] = {}
    # MODULE-LEVEL defs only (`tree.body`, not `ast.walk`). Corpus functions nest local
    # helpers -- `integrand`, `rhs`, `jac`, `f`, `g` -- hundreds of times over, and walking
    # into them lets a nested one-arg `integrand(x)` overwrite the arity of anything sharing
    # its name. Only what the module actually exports can be a corpus function.
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        arity[node.name] = (len(node.args.args) + len(node.args.posonlyargs)
                            + len(node.args.kwonlyargs))
        doc = ast.get_docstring(node, clean=False) or ""
        raw = None
        for line in doc.splitlines():
            stripped = line.strip()
            if stripped.startswith("input_domain:"):
                raw = stripped[len("input_domain:"):].strip()
                break
        if raw is None:
            continue
        try:
            obj = ast.literal_eval(raw)
        except (ValueError, SyntaxError, MemoryError, RecursionError) as exc:
            bad.append(f"{node.name}: unparseable input_domain ({type(exc).__name__}: {exc})")
            continue
        if not isinstance(obj, dict):
            bad.append(f"{node.name}: input_domain is {type(obj).__name__}, expected dict")
            continue
        out[node.name] = obj
    return out, bad, arity


def harvest_output_bounds(corpus_path: Path, side: dict[str, Any]) -> dict[str, list[str]]:
    """Declarative output bounds for `regime_gate.check_output_plausibility` (FIX-2).

    Emits the two families that can be read off metadata the corpus already carries, so the
    output gate scales to the whole corpus instead of the 11 hand-listed function names that
    left 23 of the audit's 24 root-cause functions ungated:

      unit_interval -- dimensionless returns whose own documented range is [0,1] or [-1,1].
                       Enforced as |out| <= 1, which covers both signs and therefore needs no
                       ruling on whether a given quantity may go negative.
      speed         -- `{func: metres-per-second per output unit}`, for the |v| <= c cap. The
                       SCALE is carried, not just membership: faber_jackson_velocity_dispersion
                       returns km/s, so a bare `|out| > c` test in the function's own unit
                       would only fire above 3e8 km/s = 1000c and the audit's sigma>c case
                       would sail through. Exact unit matching also keeps `m/s^2` (22
                       accelerations) and `kg*m/s` (8 momenta) out of the speed family.

    Derived, not curated: re-running after a corpus edit re-derives both.
    """
    src = corpus_path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    unit_interval: list[str] = []
    speed: dict[str, float] = {}
    for node in tree.body:            # module-level only -- see harvest_corpus
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        ru = ((side.get(node.name) or {}).get("return_unit") or "").strip()
        scale = _SPEED_UNITS.get(ru)
        if scale is not None:
            speed[node.name] = scale
        if ru != "dimensionless":
            continue
        doc = ast.get_docstring(node, clean=False) or ""
        ret = next((l for l in doc.splitlines() if l.strip().startswith(":return:")), "")
        m = _RETURN_BRACKET.search(ret)
        if m and (m.group(1).strip(), m.group(2).strip()) in _UNIT_INTERVALS:
            unit_interval.append(node.name)
    return {"unit_interval": sorted(unit_interval), "speed": dict(sorted(speed.items()))}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--bounds-out", type=Path, default=DEFAULT_BOUNDS_OUT,
                    help="declarative output-bounds artifact for check_output_plausibility")
    ap.add_argument("--check", action="store_true",
                    help="report drift and exit non-zero; write nothing")
    ap.add_argument("--adopt-corpus", action="store_true",
                    help="also overwrite entries where the sidecar and corpus DISAGREE "
                         "(default: add missing only, and report conflicts as a worklist)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    def say(*a: object) -> None:
        if not args.quiet:
            print(*a)

    corpus, unparseable, arity = harvest_corpus(args.corpus)
    say(f"corpus functions declaring input_domain : {len(corpus)}")

    try:
        side: dict[str, Any] = json.loads(args.out.read_text(encoding="utf-8"))
    except FileNotFoundError:
        side = {}
    if not isinstance(side, dict):
        print(f"ERROR: {args.out} is not a JSON object", file=sys.stderr)
        return 2
    say(f"sidecar entries before                  : {len(side)}")

    def has_params(entry: Any) -> bool:
        return bool(isinstance(entry, dict) and entry.get("params"))

    # A zero-argument constant function has nothing to bound, so its empty `params` is
    # correct and must not be counted as an unprotected hole (199 of them in this corpus).
    bindable = [f for f in corpus if arity.get(f, 0) > 0]
    added = [f for f in bindable if has_params(corpus[f]) and not has_params(side.get(f))]
    hollow = [f for f in bindable if not has_params(corpus[f])]

    def _pkeys(entry: Any) -> set[str]:
        return set(((entry or {}).get("params") or {}))

    # A disagreement is only AMBIGUOUS -- a physics judgement call needing a human -- when both
    # sides describe the SAME parameters and differ on their bounds. When the parameter NAMES
    # differ, the sidecar is describing a signature the function no longer has: stale by
    # definition, and the corpus wins automatically. Measured: scalar_bubble_b0_finite carried
    # `q2_GeV2/m_GeV/mu_GeV` against a live `(p2, m1, m2, mu)`, so NOT ONE of its bounds was
    # enforceable -- check_input_domain_bands looked up p2/m1/m2/mu, found none of them, and
    # returned [] (a silent pass, the same failure class this sync exists to close).
    # Only a disagreement about the PARAMS themselves -- a band a human tightened or widened --
    # is ambiguous. A difference confined to `couplings` is not: couplings are added by
    # physics_promote_soft_predicates.py (FIX-5) and by hand, always as strictly more
    # enforcement over the same bands, so the corpus wins. Treating those as conflicts froze
    # 522 promotions out of the sidecar on the first run of this pipeline.
    def _differs(f: str) -> bool:
        return has_params(side.get(f)) and side[f] != corpus[f]

    stale = [f for f in corpus if _differs(f) and _pkeys(side[f]) != _pkeys(corpus[f])]
    changed = [f for f in corpus if _differs(f) and _pkeys(side[f]) == _pkeys(corpus[f])
               and side[f].get("params") != corpus[f].get("params")]
    couplings_only = [f for f in corpus if _differs(f) and _pkeys(side[f]) == _pkeys(corpus[f])
                      and side[f].get("params") == corpus[f].get("params")]

    if args.check:
        say(f"  of which take arguments (bindable)    : {len(bindable)}")
        say(f"unprotected (corpus has params, sidecar does not): {len(added)}")
        say(f"STALE signature (param names differ; corpus wins): {len(stale)}")
        for f in stale[:10]:
            say(f"    {f}")
        say(f"couplings-only diff (corpus wins)      : {len(couplings_only)}")
        say(f"bounds disagreement, same params       : {len(changed)}")
        if hollow:
            say(f"corpus declares NO params despite arity>0: {len(hollow)}")
        for f in (added[:10] + changed[:10]):
            say(f"    {f}")
        if unparseable:
            say(f"unparseable corpus blocks              : {len(unparseable)}")
            for b in unparseable[:10]:
                say(f"    {b}")
        # Only a MISSING entry is the defect this fix exists for: it silently disables the
        # gate. A CONFLICT is a bounds disagreement between two reviewed artefacts -- a
        # worklist for a physicist, not a build failure, and never auto-resolved (see below).
        drift = added or stale or couplings_only or unparseable
        say(f"\n{'DRIFT' if drift else 'IN SYNC'}: {len(added)} unprotected, {len(stale)} stale, "
            f"{len(couplings_only)} couplings-only, {len(changed)} conflicting")
        return 1 if drift else 0

    # MISSING -> add. Pure gain: the gate had no bounds at all for these, so any documented
    # band strictly increases protection and cannot reject ground truth that used to pass.
    for fname in added:
        side[fname] = corpus[fname]

    # STALE (parameter names no longer match the function) -> always adopt the corpus.
    for fname in stale:
        say(f"  stale sidecar signature -> adopting corpus: {fname} "
            f"({sorted(_pkeys(side[fname]))} -> {sorted(_pkeys(corpus[fname]))})")
        side[fname] = corpus[fname]

    # COUPLINGS-ONLY (same params, different predicate list) -> adopt the corpus.
    for fname in couplings_only:
        side[fname] = corpus[fname]

    # CONFLICT -> do NOT guess. Both artefacts carry reviewed provenance and the disagreement
    # can go either way physically: mosfet_body_effect has sidecar V_th0 min=0 ("this formula
    # is NMOS-only") against corpus min=-2 ("negative for pFET/depletion device"). Adopting
    # the corpus silently WIDENS a deliberately tightened band; preferring the tighter one
    # silently REVERTS a deliberate widening. Either way a script would be overwriting a
    # human's physics judgement with a merge rule. Report and let a physicist decide;
    # --adopt-corpus applies the corpus once that decision is made.
    if changed and args.adopt_corpus:
        for fname in changed:
            side[fname] = corpus[fname]

    # ---- coverage assertion: the check whose absence let 201 functions sit unprotected ----
    # Scoped to BINDABLE functions (arity > 0). A zero-argument constant with empty params
    # is correct, and asserting on it would make this gate cry wolf 199 times and be turned
    # off -- which is how the original hole survived.
    missing = [f for f in bindable if has_params(corpus[f]) and not has_params(side.get(f))]
    if missing or unparseable:
        print(f"\nFAIL: {len(missing)} bindable function(s) have corpus params that did not "
              f"reach the sidecar; {len(unparseable)} unparseable block(s).", file=sys.stderr)
        for f in missing[:20]:
            print(f"    not synced: {f}", file=sys.stderr)
        for b in unparseable[:20]:
            print(f"    {b}", file=sys.stderr)
        return 1

    args.out.write_text(json.dumps(side, indent=1, ensure_ascii=False, sort_keys=True),
                        encoding="utf-8")
    bounds = harvest_output_bounds(args.corpus, side)
    args.bounds_out.write_text(json.dumps(bounds, indent=1, ensure_ascii=False),
                               encoding="utf-8")
    say(f"output bounds written                   : {args.bounds_out.name} "
        f"({len(bounds['unit_interval'])} unit-interval, {len(bounds['speed'])} speed)")
    say(f"sidecar entries after                   : {len(side)}")
    say(f"  newly protected (bindable, were unbounded): {len(added)}")
    if hollow:
        say(f"  WORKLIST -- arity>0 but corpus declares no params: {len(hollow)}")
        for f in hollow[:10]:
            say(f"      {f} (arity={arity.get(f)})")
    if changed:
        verb = "adopted from corpus" if args.adopt_corpus else "CONFLICT -- left as-is"
        say(f"  bounds disagreements ({verb}): {len(changed)}")
        for f in changed:
            say(f"      {f}")
        if not args.adopt_corpus:
            say("      -> a physicist must pick a side; re-run with --adopt-corpus to take "
                "the corpus, or edit the corpus to match the sidecar")
    say(f"\nwrote {args.out}")
    say("coverage assertion PASSED: every corpus-declared input_domain is now in the sidecar")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
