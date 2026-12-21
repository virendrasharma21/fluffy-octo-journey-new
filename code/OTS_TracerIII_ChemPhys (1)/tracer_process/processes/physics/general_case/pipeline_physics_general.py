"""pipeline_physics_general.py -- general-case physics case generator (domain choice + case generation ONLY).

A trimmed fork of ``pipeline_alibaba_physics.py`` that keeps ONLY the parts up to (but NOT
including) the Qwen evaluation:

  1. pick a random PHYSICS domain (weighted by equation share) and one equation in it;
  2. write that single equation to ``stacks_dir/case_N.json`` (one equation per case);
  3. drive ``orchestrate_evaluation_physics.py`` **only up to and including** case generation:
        step 0 (flatten stack -> seeds.json)  ->  step 1 (step_1_generate);  then STOP.

Everything alibaba-specific is REMOVED: the prompt / ideal-response rephrase passes, the Qwen
stumping battery (examine), the sample / stumped_v3 aggregation, and the canonical-taxonomy
(physics_domains.xlsx) remap. There is no model-under-test and no scoring here. The output is
simply the authored factory cases (``prompt.md`` / ``ideal_response.md`` / ``ground_truth.json``
/ ...) under ``data/rlvr_physics/factory/<input>/<case>``.

ALL settings -- including the LLM that authors processes 0 and 1 -- come from
``config_pipeline_physics_general.json`` (next to this file; override with ``--config`` or
``$PHYSICS_GENERAL_CONFIG``). Nothing is hardcoded here: ``generation.model`` is REQUIRED in that
JSON and is injected into the eval pipeline's ``case_generation.model`` at runtime, so step 1
authors with the model named in the config.

Run::

    python tracer_process/processes/physics/general_case/pipeline_physics_general.py
    python tracer_process/processes/physics/general_case/pipeline_physics_general.py --config /path/to/other.json

Step 1 case authoring needs the provider key implied by ``generation.model`` (ANTHROPIC_API_KEY
for the default ``claude-opus-4-8``); step 0 (flatten) needs no key.
"""
from __future__ import annotations

from pathlib import Path
from time import time
import argparse
import contextlib
import importlib
import itertools
import os
import re
import tempfile
import sys
import json
import random
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from dataclasses import dataclass

import pandas as pd
from filelock import FileLock

# Make the repo root importable so `tracer_process.*` resolves whether this file is run as a
# module or by direct path. This file lives at
# .../tracer_process/processes/physics/general_case/<file>.py -> parents[4] = repo root.
# We also add the PHYSICS dir (parents[1]) so the sibling `_keyabort` module imports cleanly
# (the alibaba pipeline lives THERE and imports it the same way).
_THIS = Path(__file__).resolve()
_REPO_ROOT = _THIS.parents[4]
for _path_entry in (str(_REPO_ROOT), str(_REPO_ROOT / "python"), str(_THIS.parents[1])):
    if _path_entry not in sys.path:
        sys.path.insert(0, _path_entry)

from tracer_process.knowledge_graph.orchestrate_knowledge_graph_physics import cli_main as dkg_main
from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (
    EvaluationOrchestrator, _provider_env_var, required_env_vars,
)
from tracer_process.processes.physics.old_and_plans.equation_hardness import pick_hardest_equation
from tracer_process.processes.physics.domain_tagging import (   # domain/subdomain/tertiary tagging (§9)
    _resolve_domains_for_dir,
    _augment_summary_results,
    _augment_stumped_entry,
    graduate_level_for,   # PHD / GRAD for a physics domain string -- ONE table, tagging + seeding
)
import tracer_process.processes.physics._keyabort as ka  # fail-fast key/auth-error abort (qualified module import so static analysis resolves it; the physics dir is also on sys.path above for direct-run parity)

# The alibaba examine (model-STUMPING) engine is REUSED, not reimplemented. The WHOLE engine is
# chosen from the config by ONE key -- examine.engine_orchestrator -- naming the engine's single
# integration MODULE (its `orchestrator`), e.g. "alibaba_physics.orchestrator" or a full self-
# contained copy's "myengine.orchestrator". _predefinitions imports ONLY that module via
# _import_examine_engine() and reads the whole engine interface off it (the orchestrator re-exports
# whatever its submodules define), so the pipeline never knows the engine's internal file layout and
# swapping engines never touches the pipeline. (The physics dir + repo root are on sys.path above.)


# --------------------------------------------------------------------------- #
# Config -- the SINGLE source of truth (no model / knob is hardcoded below).
# --------------------------------------------------------------------------- #
_DEFAULT_CONFIG_PATH = _THIS.parent / "config_pipeline_physics_general.json"


def _load_general_config(path: str | Path | None = None) -> dict:
    """Load ``config_pipeline_physics_general.json`` (next to this file, or ``--config`` /
    ``$PHYSICS_GENERAL_CONFIG`` override)."""
    p = Path(path) if path else Path(os.environ.get("PHYSICS_GENERAL_CONFIG", _DEFAULT_CONFIG_PATH))
    if not p.exists():
        raise FileNotFoundError(f"General-case config not found: {p}")
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _resolve_path(value: str, *, default: Path) -> Path:
    """Resolve a config path: absolute kept as-is, relative taken against the repo root, empty -> default."""
    if not value:
        return default
    q = Path(value)
    return q if q.is_absolute() else (_REPO_ROOT / q)


def _load_dkg_index(cfg_dkg_path: str) -> tuple[dict, dict, dict, dict, dict]:
    """Load the physics DKG JSON (path from the DKG config) and index it.

    Returns ``(node_by_func, feeds_out, eq_by_id, var_by_id, envelope)``:
    node_by_func maps func_name -> node dict; feeds_out maps func_name -> the func_names its
    output y feeds into (feeds_out_to / y_as_x), used to grow the optional downstream chain;
    ``eq_by_id`` / ``var_by_id`` are node_id -> node, and ``envelope`` carries every OTHER
    top-level DKG key verbatim -- the last three exist so §11 can write a pruned per-stack graph
    without re-reading the 80.9 MB file in every worker. Costs ~2x the graph resident in the MAIN
    process once; the subprocesses are what this saves."""
    cfg = json.loads(Path(cfg_dkg_path).read_text(encoding="utf-8"))
    proj = cfg.get("project_root") or str(_REPO_ROOT)
    dkg_rel = cfg["artifacts"]["phase_I"]["dkg_enriched"]  # data/graph/dkg_enriched_physics.json
    dkg_json = Path(proj) / dkg_rel
    if not dkg_json.is_absolute() and not dkg_json.exists():
        dkg_json = _REPO_ROOT / dkg_rel
    dkg = json.loads(dkg_json.read_text(encoding="utf-8"))
    eq_nodes = dkg.get("equations") or []
    node_by_func = {n["func_name"]: n for n in eq_nodes if n.get("func_name")}
    feeds_out = {f: list(n.get("feeds_out_to") or []) for f, n in node_by_func.items()}
    eq_by_id = {n["node_id"]: n for n in eq_nodes if n.get("node_id")}
    var_by_id = {v["node_id"]: v for v in (dkg.get("variables") or []) if v.get("node_id")}
    envelope = {k: v for k, v in dkg.items() if k not in ("equations", "variables")}
    return node_by_func, feeds_out, eq_by_id, var_by_id, envelope


# The four coordinate-transform equations rlvr_physics injects for --require-coordinate-transform.
# They are NOT in the seeds, so a prune built only from the seeds would exclude them; every
# graph.node_data() lookup would then raise KeyError, every candidate would be skipped, and the flag
# would SILENTLY become a no-op (its own docstring calls that path "dropped if absent from the
# graph"). Imported rather than re-listed so the two cannot drift; included UNCONDITIONALLY -- four
# equations is a rounding error on a ~0.1 MB pruned file, and it decouples the prune from the flag.
try:
    from tracer_kb.rlvr_physics.pipeline import _COORD_XFORM_PREFERRED
except Exception:  # noqa: BLE001 - keep pruning usable if the import path ever moves
    _COORD_XFORM_PREFERRED = (
        "eq:spherical-to-cartesian", "eq:cartesian-to-spherical",
        "eq:cylindrical-to-cartesian", "eq:cartesian-to-cylindrical",
    )


def _seed_ids_from_seeds_file(seeds_file: Path, node_by_func: dict) -> list[str]:
    """The ``eq:`` node_ids named by a seeds file. Entries are already node_ids in practice; a
    bare func_name is also accepted so a seeds-format change degrades to a wider prune rather
    than silently disabling it."""
    try:
        data = json.loads(Path(seeds_file).read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []
    rows = data if isinstance(data, list) else (data.get("seeds") or data.get("equations") or [])
    out: list[str] = []
    for r in rows:
        v = r if isinstance(r, str) else (
            r.get("node_id") or r.get("equation_id") or r.get("func_name") or "")
        if not v:
            continue
        if str(v).startswith("eq:"):
            out.append(str(v))
        else:
            nd = node_by_func.get(str(v)) or {}
            if nd.get("node_id"):
                out.append(nd["node_id"])
    return out


def _prune_dkg(eq_ids, eq_by_id: dict, var_by_id: dict, envelope: dict, out_path: Path):
    """Write a per-stack DKG holding only ``eq_ids`` (+ the coordinate-transform four) and the
    variables they reference. Returns the path, or ``None`` on ANY failure -- the caller then
    passes nothing and the subprocess reads the full graph, so pruning can never break a run.

    GT-neutral: the generator resolves a seed to its equation node and that node's I/O variables,
    and nothing it does walks the graph globally, so a subgraph containing the closure of what a
    stack touches produces byte-identical ground truth (§11.3, §11.6)."""
    try:
        want = list(dict.fromkeys(list(eq_ids) + list(_COORD_XFORM_PREFERRED)))
        eqs = [eq_by_id[i] for i in want if i in eq_by_id]
        vids: list[str] = []
        for e in eqs:
            for iv in (e.get("input_variables") or []):
                if iv.get("variable_id"):
                    vids.append(iv["variable_id"])
            ov = (e.get("output_variable") or {}).get("variable_id")
            if ov:
                vids.append(ov)
        out = dict(envelope)
        out["equations"] = eqs
        out["variables"] = [var_by_id[v] for v in dict.fromkeys(vids) if v in var_by_id]
        tmp = Path(out_path).with_suffix(Path(out_path).suffix + ".tmp")
        tmp.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, out_path)      # atomic: a subprocess can never read a partial file
        return Path(out_path)
    except Exception:  # noqa: BLE001 - pruning is an optimisation, never a failure mode
        return None


def _downstream_chain(starts: list[str], feeds_out: dict, node_by_func: dict) -> list[str]:
    """All equations reachable downstream of ``starts`` via ``feeds_out_to`` (y_as_x: an equation's
    output y is the next equation's input x). Transitive, no cap; BFS order, excluding ``starts``."""
    seen = set(starts)
    out: list[str] = []
    dq = deque(starts)
    while dq:
        f = dq.popleft()
        for nb in feeds_out.get(f, []):
            if nb in node_by_func and nb not in seen:
                seen.add(nb)
                out.append(nb)
                dq.append(nb)
    return out


# --------------------------------------------------------------------------- #
# make_question_multistep -- routed y_as_x chain builder.
#
# The stack is a CHAIN converging on ONE sink: every non-sink equation's output is consumed
# as an input of a later equation (function composition), only the sink's output is consumed
# by nothing, and ONLY the sink is asked in prompt_md (graded on the final value only). The
# binding rule ("does this feeds_out_to edge actually carry a value?") is NOT re-implemented:
# the ENGINE's own router (tracer_kb.rlvr_physics.ground_truth.routed_links -- exact
# variable-id match, or an unambiguous same-quantity-kind input) is called through a minimal
# node_data() adapter, so the chain builder and the GT engine can never disagree about
# whether an edge binds. The generator then re-verifies the routing on the frozen GT
# (C-MULTISTEP gate) before any prose is written.
# --------------------------------------------------------------------------- #
try:
    from tracer_kb.rlvr_physics.ground_truth import routed_links as _routed_links
except Exception:  # noqa: BLE001 - validated at startup when make_question_multistep is on
    _routed_links = None
try:
    # The ENGINE's own executability predicate (implementations.python.code with a def) --
    # a chain member without executable code can never produce its GT step, so the builder
    # pre-filters with the same rule the engine drops by. Runtime failures (callable/array
    # args, regime rejections) still exist; the generator's C-MULTISTEP gate catches those.
    from tracer_kb.rlvr_physics.graph import _has_executable_python
except Exception:  # noqa: BLE001
    _has_executable_python = None


class _RoutedGraphView:
    """Minimal ``node_data()`` adapter over the raw DKG index dicts (equations + variables),
    just enough surface for ``routed_links`` to run against the pipeline's already-loaded
    index instead of a full ``DKGGraph``."""

    def __init__(self, eq_by_id: dict, var_by_id: dict) -> None:
        self._eq = eq_by_id
        self._var = var_by_id

    def node_data(self, node_id: str) -> dict:
        n = self._eq.get(node_id) or self._var.get(node_id)
        if n is None:
            raise KeyError(f"unknown node_id: {node_id!r}")
        return n


def _pk_vars(node: dict) -> dict[str, str]:
    """param_key -> variable_id for an equation node's declared inputs."""
    return {iv.get("param_key"): iv.get("variable_id", "")
            for iv in ((node or {}).get("input_variables") or []) if iv.get("param_key")}


def _chainable_output(node: dict) -> bool:
    """Pre-filter for chain members: a MULTI-OUTPUT equation returns several components, so
    its output can not route wholesale into a scalar param. Runtime verification on the
    frozen GT remains the authority; this only avoids picks that are doomed statically.

    Keyed on the explicit ``multi_output`` flag stamped by
    ``scripts/dkg_physics_postprocess.py``, NOT on the presence of a ``return_units`` map.
    Those are different facts: ``return_units`` says "we know each component's unit", and
    ~100 multi-output equations have no unit declaration at all, so keying candidacy on the
    unit map would let exactly the un-annotated multi-output functions through -- the worst
    possible subset -- while excluding well-annotated ones. (Before the flag existed this
    guard was silently VACUOUS: no DKG node carried ``return_units``, so every multi-output
    function was accepted as a plain-scalar chain member and the chain died later at GT.)
    Per-component routing of a multi-output leaf is a separate, explicitly-declared edge
    form; it does not go through this filter."""
    return not (node or {}).get("multi_output")


# Dimensionless aliases; a raw "" is UNKNOWN (unpopulated), never a dimensionless claim.
_DIMLESS_UNITS = {"1", "-", "dimensionless", "unitless", "none", "n/a", "ratio"}


def _norm_unit(u) -> str | None:
    """Whitespace/`·`/`*`-insensitive canonical unit form (sorted factor tokens), so
    ``'s^-1 m^-3' == 'm^-3 s^-1' == 'm^-3·s^-1'``; dimensionless aliases collapse to ``""``.
    ``None`` or an EMPTY string -> ``None`` (unknown -- callers must not read it as a
    dimensionless claim). MIRRORED by generate_rlvr_cases_physics._norm_unit -- keep in sync."""
    if u is None:
        return None
    s = str(u).strip().lower().replace("·", " ").replace("*", " ").replace("−", "-")
    if not s:
        return None
    if s in _DIMLESS_UNITS:
        return ""
    return " ".join(sorted(t for t in s.split() if t))


def _eq_output_unit(ctx, node: dict) -> str | None:
    """The unit of an equation's output: ``return_unit``, else the output variable's unit
    (the same ladder the GT engine binds units by)."""
    u = (node or {}).get("return_unit")
    if u:
        return u
    ov = (node or {}).get("output_variable") or {}
    vid = ov.get("variable_id")
    if vid and vid in ctx.var_by_id:
        u = ctx.var_by_id[vid].get("unit")
    return u or ov.get("unit")


def _eq_input_unit(ctx, node: dict, pk: str) -> str | None:
    """The unit of an equation's input ``pk``: the per-appearance ``input_variables[].unit``
    wins, else the variable node's unit (engine ladder, C2-5)."""
    for iv in (node or {}).get("input_variables") or []:
        if iv.get("param_key") == pk:
            u = iv.get("unit")
            if not u:
                vid = iv.get("variable_id")
                if vid and vid in ctx.var_by_id:
                    u = ctx.var_by_id[vid].get("unit")
            return u
    return None


def _routes_between(ctx, up_func: str, down_func: str) -> tuple[str, str] | None:
    """``(param_key, component_path)`` the ENGINE's router binds ``up``'s output to on ``down``,
    or ``None`` when the edge does not route (no exact variable-id match, no unambiguous
    same-kind input, no unambiguous component/param pair). ``component_path`` is ``""`` for an
    ordinary whole-output edge and a leaf path when ``up`` is multi-output and only that one
    component crosses the edge. Wraps ``routed_links`` on a two-node order so the binding rule
    is the engine's, verbatim."""
    if _routed_links is None:
        return None
    up = ctx.node_by_func.get(up_func) or {}
    down = ctx.node_by_func.get(down_func) or {}
    up_id, down_id = up.get("node_id"), down.get("node_id")
    if not up_id or not down_id:
        return None
    try:
        links = _routed_links(_RoutedGraphView(ctx.eq_by_id, ctx.var_by_id), [up_id, down_id])
    except Exception:  # noqa: BLE001 - an unroutable candidate is just skipped
        return None
    for src, pk, *_c in links.get(down_id, []):
        comp = str(_c[0]) if _c else ""
        if src != up_id or not pk:
            continue
        # DIMENSION GUARD: routed_links binds by variable-id / quantity-kind and is UNIT-BLIND
        # -- economic_type is coarse enough to bind a DENSITY (m^-3) into a PUMP RATE
        # (s^-1 m^-3): numerically routable, physically wrong, and the authoring model can only
        # paper over it with a "set to the numerical value of ..." bridge that audit C14/C16/C19
        # then rightly kills. A multistep edge must carry the SAME physical quantity: require
        # equal normalized units; when either side's unit is unresolvable, accept only an EXACT
        # variable-id match (same variable node -> same quantity by construction).
        # For a COMPONENT edge the upstream unit is that LEAF's, not the container's (a dict
        # output has no single unit, and a sibling leaf may be a different dimension).
        if comp:
            _ru = up.get("return_units") or {}
            _info = _ru.get(comp) if isinstance(_ru, dict) else None
            uu = _norm_unit((_info or {}).get("unit")) if isinstance(_info, dict) else None
        else:
            uu = _norm_unit(_eq_output_unit(ctx, up))
        du = _norm_unit(_eq_input_unit(ctx, down, pk))
        if uu is not None and du is not None:
            if uu != du:
                return None
        elif comp:
            # No exact-variable-id fallback exists per component: the DKG models ONE composite
            # output variable per equation, so an unresolvable leaf unit leaves nothing to
            # prove the quantities match. Refuse rather than route on a guess.
            return None
        else:
            out_var = (up.get("output_variable") or {}).get("variable_id")
            in_vars = {iv.get("param_key"): iv.get("variable_id")
                       for iv in down.get("input_variables") or []}
            if not out_var or in_vars.get(pk) != out_var:
                return None
        return pk, comp
    return None


def _build_multistep_chain(ctx, seed: str, domain_set: set[str]):
    """Build the make_question_multistep stack from ``seed``: a forward ROUTED y_as_x walk
    (random consumer per hop) to the sink, then opportunistic CONVERGING feeders -- other
    in-domain equations whose output routes into a chain member on an unclaimed param (the
    a+b=c shape) -- within ``ctx.multistep_cap`` total equations. Returns
    ``(equations, marker)`` with ``marker = {"sink", "cap", "edges": [[up, down, pk], ...]}``,
    or ``(None, None)`` when the seed has no viable routed chain (caller resamples).

    Two guards keep the shared ``working`` param namespace clean (the GT engine keys values by
    bare param name): a candidate is rejected when any of its input params (a) collides with a
    member's same-named param bound to a DIFFERENT variable, or (b) is a param another edge
    already routes; and each routed param must be consumed ONLY by its declared downstream
    member, so a routed value can never leak into an unrelated step."""
    def _usable(fn: str) -> bool:
        n = ctx.node_by_func.get(fn) or {}
        if not n:
            return False
        # A LOOKUP TABLE can never be a chain member: its output is tabulated reference data,
        # not a computed quantity, and it is refused at GT build.
        if n.get("lookup_table"):
            return False
        # A MULTI-OUTPUT equation IS usable now -- not as a whole-output source (it cannot feed
        # a scalar param wholesale, which is what _chainable_output rejects) but because ONE of
        # its named components can route, and because it is gradable as a sink through its
        # terminal component. Whether a route actually binds is _routes_between's call, and it
        # only ever offers a component edge for these; an equation with no viable route simply
        # yields no candidate.
        return _has_executable_python is None or _has_executable_python(n)

    node = ctx.node_by_func.get(seed) or {}
    if not node or not _usable(seed):
        return None, None
    cap = max(2, int(ctx.multistep_cap))
    members: list[str] = [seed]
    pk_vars: dict[str, str] = dict(_pk_vars(node))
    routed_pks: set[str] = set()
    edges: list[list[str]] = []

    def _pk_conflict(cand: str) -> bool:
        for pk, vid in _pk_vars(ctx.node_by_func.get(cand) or {}).items():
            if pk in routed_pks:
                return True                       # would consume a value another edge routes
            if pk in pk_vars and pk_vars[pk] != vid:
                return True                       # same param name, DIFFERENT variable
        return False

    def _absorb(cand: str) -> None:
        members.append(cand)
        for pk, vid in _pk_vars(ctx.node_by_func.get(cand) or {}).items():
            pk_vars.setdefault(pk, vid)

    # VERIFIED-EDGE GATE: only traverse (up, down) pairs the audit confirmed sound. Applied to the
    # forward walk AND the converging-feeder pass -- gating the seed alone is not enough, because
    # each hop picks randomly among candidates, so one unverified hop poisons the whole chain.
    _allow = ctx.multistep_edge_allow

    def _allowed(u: str, v: str) -> bool:
        return _allow is None or (u, v) in _allow

    # 1) Forward walk seed -> ... -> sink along ROUTED feeds_out_to edges, random pick per hop.
    cur = seed
    while len(members) < cap:
        cands: list[tuple[str, str, str]] = []
        for nb in ctx.feeds_out.get(cur, []):
            if (nb in ctx.node_by_func and nb in domain_set and nb not in members
                    and _allowed(cur, nb) and _usable(nb) and not _pk_conflict(nb)):
                route = _routes_between(ctx, cur, nb)
                pk, comp = route if route else ("", "")
                if (pk and pk not in routed_pks
                        and all(pk not in _pk_vars(ctx.node_by_func[m]) for m in members)):
                    cands.append((nb, pk, comp))
        if not cands:
            break
        nb, pk, comp = random.choice(cands)
        _absorb(nb)
        edges.append([cur, nb, pk, comp] if comp else [cur, nb, pk])
        routed_pks.add(pk)
        cur = nb
    if len(members) < 2:
        return None, None
    sink = cur

    # 2) Converging feeders (opportunistic; the a+b=c shape). A feeder u routes its output into
    #    an existing member d on a param no other member consumes; u's own inputs become fresh
    #    free givens. Single level -- feeders are roots, never recursively grown.
    if len(members) < cap:
        feeder_cands: list[tuple[str, str, str, str]] = []
        for d in list(members):
            d_pks = _pk_vars(ctx.node_by_func.get(d) or {})
            for u in ctx.feeds_in.get(d, []):
                if (u in ctx.node_by_func and u in domain_set and u not in members
                        and _allowed(u, d) and _usable(u) and not _pk_conflict(u)):
                    route = _routes_between(ctx, u, d)
                    pk, comp = route if route else ("", "")
                    if (pk and pk in d_pks and pk not in routed_pks
                            and all(pk not in _pk_vars(ctx.node_by_func[m])
                                    for m in members if m != d)):
                        feeder_cands.append((u, d, pk, comp))
        random.shuffle(feeder_cands)
        for u, d, pk, comp in feeder_cands:
            if len(members) >= cap:
                break
            if u in members or pk in routed_pks or _pk_conflict(u):
                continue
            _absorb(u)
            edges.append([u, d, pk, comp] if comp else [u, d, pk])
            routed_pks.add(pk)

    return members, {"sink": sink, "cap": cap, "edges": edges}


# --------------------------------------------------------------------------- #
# Local concurrency cap (replaces alibaba_physics._concurrency -- no alibaba dependency).
# One global semaphore bounds simultaneous generation (LLM) calls across all workers: each
# step_1_generate subprocess holds one slot while it runs, so N workers cannot peak into 429s.
# --------------------------------------------------------------------------- #
class _ResizableSemaphore:
    """A counting semaphore whose capacity can change WHILE calls are in flight.

    ``threading.Semaphore`` cannot do this, and swapping the global for a fresh one (what
    ``_set_max_concurrent`` used to do) is wrong in a subtle way: ``_model_call_slot`` snapshots
    the object, so a holder of the OLD semaphore releases the OLD object. Nobody is stranded, but
    for one case-duration TWO permit pools are live -- the old permits draining plus a full set of
    new ones -- so shrinking 10 -> 5 with 5 in flight still allows 10 concurrent. Resize twice and
    three generations of permits circulate.

    So capacity lives in ONE long-lived object and is read only at ``acquire()``:

    * **Shrink drains, it never cancels.** Calls already holding a slot are not notified and not
      interrupted -- finishing a case in flight beats throwing away the tokens already spent and
      leaving a partial case dir. ``_in_use`` may therefore legally EXCEED ``_cap`` right after a
      shrink; ``acquire`` tests ``>=`` so no NEW work starts until it drains. Each ``release``
      wakes exactly one waiter, so the pool converges on the new capacity one slot at a time.
    * **Growth wakes everyone** (``notify_all``), so raised capacity is taken up immediately.
    * ``close()`` releases every waiter and makes ``acquire()`` return ``False`` -- the HALT path.
      Without it a worker parked here would never reach ``_worker``'s ``stop_event`` check
      (it is at the TOP of the loop, outside the slot) and ``pool.shutdown(wait=True)`` would
      hang forever, because ThreadPoolExecutor threads are non-daemon and joined at exit. The
      ``wait(timeout=...)`` is a second belt: a waiter re-checks even if a notify is ever missed.
    """

    def __init__(self, capacity: int) -> None:
        self._cap = max(1, int(capacity))
        self._in_use = 0
        self._closed = False
        self._cv = threading.Condition()

    def set_capacity(self, n: int) -> int:
        """Set the new capacity (clamped to >= 1). Returns the value actually installed."""
        with self._cv:
            self._cap = max(1, int(n))
            self._cv.notify_all()          # capacity may have GROWN -> let waiters re-check
            return self._cap

    @property
    def capacity(self) -> int:
        with self._cv:
            return self._cap

    @property
    def in_use(self) -> int:
        with self._cv:
            return self._in_use

    def acquire(self) -> bool:
        """Block until a slot is free. Returns False iff the semaphore was closed (HALT)."""
        with self._cv:
            while self._in_use >= self._cap and not self._closed:
                self._cv.wait(timeout=1.0)
            if self._closed:
                return False
            self._in_use += 1
            return True

    def release(self) -> None:
        with self._cv:
            if self._in_use > 0:
                self._in_use -= 1
            self._cv.notify()              # hand the slot to exactly ONE waiter

    def close(self) -> None:
        with self._cv:
            self._closed = True
            self._cv.notify_all()


_MODEL_SEM: _ResizableSemaphore | None = None


def _set_max_concurrent(n: int) -> None:
    """Install the process-wide cap. ``n <= 0`` -> uncapped (slot becomes a no-op).

    Call ONCE at startup. To change the cap mid-run use ``_MODEL_SEM.set_capacity`` (via
    ``_KeyCapacity``) -- re-calling this would swap the object and reintroduce the two-permit-pool
    bug documented on :class:`_ResizableSemaphore`.
    """
    global _MODEL_SEM
    _MODEL_SEM = _ResizableSemaphore(n) if n and n > 0 else None


@contextlib.contextmanager
def _model_call_slot():
    """Hold one global model-call slot. Yields True when a slot was taken, False on HALT.

    Callers MUST check the yielded value: False means the run is stopping, so the work inside the
    block must not start (see the ``_RunHalted`` checkpoint in ``_run_iteration``).
    """
    sem = _MODEL_SEM
    if sem is None:
        yield True
        return
    got = sem.acquire()
    try:
        yield got
    finally:
        if got:
            sem.release()


# --------------------------------------------------------------------------- #
# Parallel-safe case-number allocation (atomic across threads AND separate OS processes).
# --------------------------------------------------------------------------- #
_ALLOC_TLOCK = threading.Lock()
# Next case number, remembered across allocations. At ~33k files the old iterdir()
# scan cost ~0.11 s INSIDE _ALLOC_TLOCK + FileLock, so every worker queued behind
# it and allocation serialized the whole pool -- a cost that grows with run age,
# which is why a restart never helped.
_ALLOC_NEXT_N: int | None = None


def _scan_max_case_n(stacks_dir: Path) -> int:
    """Highest existing ``case_N.json`` number in *stacks_dir* (0 when none)."""
    return max(
        (
            int(f.stem.split("_")[-1])
            for f in stacks_dir.iterdir()
            if f.suffix == ".json" and f.stem.startswith("case_")
            and f.stem.split("_")[-1].isdigit()
        ),
        default=0,
    )


def _allocate_stack(stacks_dir: Path, stack_obj: dict) -> Path:
    """Atomically claim the next free ``stacks_dir/case_N.json`` and write *stack_obj* into it,
    so no two workers (threads OR processes) can ever pick the same N.

    The claim and the write happen INSIDE both an in-process lock and a cross-process filelock,
    and the write is atomic (temp + os.replace), so the instant the lock releases the new
    ``case_N.json`` is already visible to the next scanner. Every downstream name (seeds file,
    factory dir) is a deterministic function of this N, so making this one integer atomic makes
    the whole derived tree collision-free.

    The directory is scanned ONCE to seed the counter; after that N is incremented in memory. If
    the target path already exists -- another PROCESS advanced N behind our back -- a single
    rescan resyncs. So the O(files) cost is paid once per process, not once per allocation, while
    the correctness guarantee is unchanged (the existence check is still inside both locks).
    """
    global _ALLOC_NEXT_N
    stacks_dir.mkdir(parents=True, exist_ok=True)
    with _ALLOC_TLOCK, FileLock(str(stacks_dir / ".alloc.lock")):
        if _ALLOC_NEXT_N is None:
            _ALLOC_NEXT_N = _scan_max_case_n(stacks_dir) + 1
        path = stacks_dir / f"case_{_ALLOC_NEXT_N}.json"
        if path.exists():                       # another process moved N -> resync (one scan)
            _ALLOC_NEXT_N = _scan_max_case_n(stacks_dir) + 1
            path = stacks_dir / f"case_{_ALLOC_NEXT_N}.json"
        _ALLOC_NEXT_N += 1
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(stack_obj, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    return path


# --------------------------------------------------------------------------- #
# Examine (model-stumping) helpers -- the alibaba stumping pass, reused. A produced case is put
# to the SUBJECT model for N trials; if it fails >= stump_min it is appended to the destination
# stumped JSON, and the run loops until that JSON holds target_stumps cases (the ONLY ending flag).
# --------------------------------------------------------------------------- #
_STUMP_COUNT_LOCK = threading.Lock()
_STUMP_COUNT_CACHE: tuple[int, int, int] | None = None   # (mtime_ns, size, count)


def _examine_notes(case_dir: Path) -> list[str]:
    """The examine engine's own per-question verdict lines, for the worker log (§7.7).

    The engine records its conclusion as a ``note`` string on each question in ``results.json`` --
    e.g. ``"[early-stop: 2/5 trials run] subject xai/grok-4.3 not stumped: 0/2 failures (need >= 2)."``
    -- and never prints it. Surfacing it here is what distinguishes "examined, subject passed" from
    "the examine did nothing", which are otherwise identical from the console. Best-effort: a missing
    or malformed file yields no lines rather than an error, because this is reporting, not control
    flow.
    """
    try:
        data = json.loads((case_dir / "results.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    out: list[str] = []
    for q in (data.get("questions") or []) if isinstance(data, dict) else []:
        if not isinstance(q, dict):
            continue
        note = str(q.get("note") or "").strip()
        if note:
            out.append(" ".join(note.split()))
    return out


def _gradeable_trials(case_dir: Path) -> int:
    """How many subject trials in this examined case actually completed and were GRADED.

    Reads ``graded_count`` (``schema.ModelExam``: ``n_trials - error_count``), the engine's own
    count of trials that were neither an API failure nor otherwise excluded. Best-effort: a
    missing or malformed file reads as 0, which is the conservative direction -- it can only make
    the starvation breaker below fire sooner, never later.
    """
    try:
        data = json.loads((case_dir / "results.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return 0
    total = 0
    for q in (data.get("questions") or []) if isinstance(data, dict) else []:
        if not isinstance(q, dict):
            continue
        for exam in [q.get("qwen"), *(q.get("others") or {}).values()]:
            if isinstance(exam, dict):
                try:
                    total += int(exam.get("graded_count") or 0)
                except (TypeError, ValueError):
                    pass
    return total


def _count_stumped(path: Path) -> int:
    """Number of cases currently in the destination stumped JSON (0 when absent/unreadable).

    MEMOIZED on ``(st_mtime_ns, st_size)``. This is called three times per worker
    iteration (loop top, inside ``_run_iteration``, loop bottom); at ~4k cases the
    file is ~63 MB, so each call spent ~0.8 s parsing JSON **while holding the
    GIL**. With a worker pool that saturates one core and starves everything else,
    and it worsens as the file grows -- the signature being a run that looks stuck
    in cold start and does not recover on restart, because the cost is on disk.

    Correctness rests on every append changing mtime AND size. It does: the append
    rewrites the whole file under a cross-process ``FileLock``. Size is part of the
    key, so even a same-second mtime is caught. The parse happens inside the lock
    so concurrent callers do not stampede on a miss.
    """
    global _STUMP_COUNT_CACHE
    p = Path(path)
    try:
        st = p.stat()
    except OSError:
        return 0
    key = (st.st_mtime_ns, st.st_size)

    with _STUMP_COUNT_LOCK:
        cached = _STUMP_COUNT_CACHE
        if cached is not None and (cached[0], cached[1]) == key:
            return cached[2]
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return 0
        count = len(data) if isinstance(data, list) else 0
        _STUMP_COUNT_CACHE = (key[0], key[1], count)
        return count


def _question_count(gt: dict) -> int:
    """How many distinct questions a generated case asks (1 = single-question).

    A case is single-question iff it has exactly one ground-truth step whose answer is a single
    scalar. ``> 1`` means multi-question: multiple steps, or a single multi-output step whose GT
    is a dict / vector (a ``components`` list). A frame/coordinate/regime declaration is prose,
    not a GT component, so it is never counted here. Mirrors the alibaba driver.

    EXCEPTION 1 -- make_question_multistep: a VERIFIED multistep case has >= 2 chained GT steps by
    design but REVEALS exactly one question (the chain's sink), enforced by the generator's
    C-MULTISTEP gate + audit before the case dir exists; it is graded on the sink's final value
    only, so it counts as single-question here.

    EXCEPTION 2 -- asked_component: a MULTI-OUTPUT equation (dict / vector / tensor / complex GT)
    freezes several components but asks exactly ONE of them -- the terminal deliverable -- with
    the siblings hidden as implicit waypoints (system-prompt §3b). The generator stamps the
    deterministic terminal choice in the marker, so this counter honours §3b instead of dropping
    the case for having more than one component."""
    ms = gt.get("multistep") or {}
    if ms.get("verified"):
        return 1
    if (gt.get("asked_component") or {}).get("verified"):
        return 1
    steps = gt.get("steps") or []
    if len(steps) != 1:
        return len(steps)
    og = steps[0].get("output_gt") or {}
    comps = og.get("components")
    if isinstance(comps, list) and comps:
        return len(comps)
    out = steps[0].get("output")
    if isinstance(out, dict):
        return max(2, len(out))
    return 1


def _import_examine_engine(engine_orchestrator: str) -> dict:
    """Load an examine ENGINE from its SINGLE integration module -- the engine's ``orchestrator``.

    ``engine_orchestrator`` is an importable dotted MODULE path (from ``examine.engine_orchestrator``
    in the config), e.g. ``"alibaba_physics.orchestrator"`` or a full self-contained copy's
    ``"myengine.orchestrator"``. The pipeline imports ONLY this one module and reads the
    whole engine interface off it -- so an engine is a black box behind its orchestrator, and how it
    splits code across submodules (template_export / openrouter / config / _concurrency / report /
    ...) is the ENGINE's own business, never the pipeline's. The pipeline no longer knows the
    alibaba layout (which symbol lives in which file); it only knows the orchestrator contract.

    THE ENGINE CONTRACT -- to add a NEW engine, create ``<yourpkg>/orchestrator.py`` that EXPOSES
    (defines, or re-exports from its submodules) ALL of the names below, then set
    ``examine.engine_orchestrator = "<yourpkg>.orchestrator"``:

      run_orchestration(case_dir, out_root, *, author_with_llm, ...) -> summary
          (``judge_roles`` still exists on the engine but is RETIRED and defaults to () -- the
           driver no longer passes it; §8)
          Drive the model-STUMPING battery over ONE generated case dir: split it into
          single-question items, run the SUBJECT for N trials, grade each, emit samples + report.
          The pipeline calls this once per produced case.
      append_case_from_folder(case_dir_or_json, stumped_path, *, min_stumped) -> dict | None
          Atomically append a stumped case to the destination stumped JSON iff it cleared the
          SUBJECT STUMP GATE (subject failed >= min_stumped trials); returns the append result
          or None. Cross-process safe -- the run loops until stumped.json holds
          run.target_stumps. The engine still ACCEPTS ``verdict_sink`` / ``examined``, but both
          post-stump lanes are retired (§8, §10) so the driver passes neither: nothing
          adjudicates a stump any more, and legitimacy is enforced upstream at GT build and by
          the C-series audits.
      Step1bRoutineClient
          Examiner client CLASS: ``.complete(role, messages, *, temperature, max_tokens, seed)``
          plus a ``.cfg``; calls each model through the eval's provider-aware dispatch (a slug
          routes to its native provider by prefix).
      CappedModelClient
          Wrapper enforcing the global concurrent-model-call cap around the examiner client.
      set_max_concurrent(n: int) -> None
          Install the process-wide cap on simultaneous model calls (<= 0 disables it).
      load_config() -> AppConfig
          Build the engine's config object: ``.roles`` (role name -> RoleConfig) + thresholds etc.
      RoleConfig
          Per-role config type (role, slug, reasoning_effort, thinking, temperature, max_tokens);
          the pipeline adds the subject + judge roles with it.
      _call_opus(system, user, *, max_tokens) -> str | None   [OPTIONAL]
          The engine's grading/rescue LLM entrypoint (model read from $ALIBABA_LLM_MODEL); returns
          text, or None on failure. Powers final-answer extraction, the unit-equivalence rescue, and
          the pipeline's judge PREFLIGHT. Optional: if absent, the preflight reports it can't verify
          the LLM judge.

    Returns those symbols in a dict (``call_opus`` = the optional ``_call_opus`` or None). Raises
    ``ValueError`` if the module can't be imported or is missing any REQUIRED name (all but
    ``_call_opus``)."""
    try:
        mod = importlib.import_module(engine_orchestrator)
    except Exception as exc:  # noqa: BLE001 - surface a clear config error
        raise ValueError(
            f"examine.engine_orchestrator={engine_orchestrator!r} could not be imported -- expected "
            f"an importable '<engine_package>.orchestrator' module path "
            f"({type(exc).__name__}: {exc})."
        ) from exc
    required = (
        "run_orchestration", "append_case_from_folder", "Step1bRoutineClient",
        "CappedModelClient", "set_max_concurrent", "load_config", "RoleConfig",
    )
    missing = [n for n in required if not hasattr(mod, n)]
    if missing:
        raise ValueError(
            f"examine engine orchestrator {engine_orchestrator!r} is not a COMPLETE engine: it does "
            f"not expose {', '.join(missing)}. Its orchestrator module must expose the full engine "
            f"interface (see _import_examine_engine's docstring for the contract)."
        )
    return {
        "run_orchestration": mod.run_orchestration,
        "append_case_from_folder": mod.append_case_from_folder,
        # OPTIONAL: lets the driver examine BEFORE taking the stumped-JSON locks (C3).
        # Absent on an older engine -> the append examines inline, as before.
        "Step1bRoutineClient": mod.Step1bRoutineClient,
        "CappedModelClient": mod.CappedModelClient,
        "set_max_concurrent": mod.set_max_concurrent,
        "load_config": mod.load_config,
        "RoleConfig": mod.RoleConfig,
        # Optional grading/rescue LLM entrypoint -- used by the pipeline to PREFLIGHT the judge.
        # None if the engine's orchestrator does not re-export it (preflight then reports that).
        "call_opus": getattr(mod, "_call_opus", None),
    }


def _expand_key_pool(providers: list, *, max_n: int = 16) -> list[dict]:
    """Normalize a ``providers`` list into the flat ``[{model, key_env}, ...]`` a pool rotates over.

    **Wildcard.** A ``key_env`` ending in ``*`` expands to every numbered sibling
    ACTUALLY SET in the environment -- ``OPENROUTER_API_KEY``, ``_2``, ``_3`` …
    up to *max_n*. Unset numbers are skipped, so the pool never holds a key that
    cannot be used. Adding an account becomes ``export OPENROUTER_API_KEY_3``.
    If a wildcard expands to nothing, ONE bare name is kept so a misconfigured
    run is reported by the pool probe instead of silently degrading to no pool.

    **NO weight.** Every pool is an EVEN ``1/n`` split over its ``n`` DISTINCT keys, so
    ``len(pool)`` is the key count and ``alive/len(pool)`` is true surviving capacity --
    which is exactly what ``_preflight_key_pools`` scales ``max_concurrent_model_calls``
    by. A ``weight`` repeated an entry, so a pool of ``{A, w2} + {B, w1}`` had
    ``len(pool) == 3`` for 2 keys and losing A cost 2/3 rather than 1/2. Supporting both
    would mean carrying two different denominators; the ratio wins. A ``weight`` key left
    in a config is IGNORED (not an error -- it was valid until now and was always 1).
    """
    out: list[dict] = []
    for p in providers:
        if not isinstance(p, dict) or not p.get("model") or not p.get("key_env"):
            continue
        model = str(p["model"])
        raw_env = str(p["key_env"]).strip()

        if raw_env.endswith("*"):
            base = raw_env[:-1]
            envs = [e for e in
                    ([base] + [f"{base}_{i}" for i in range(2, max_n + 1)])
                    if os.environ.get(e)]
            if not envs:
                envs = [base]      # keep one so preflight reports a missing key, not an empty pool
        else:
            # §7.3: presence-filter LITERAL names too, not just the `*` wildcard form. The docstring
            # promises "the list never contains a key that cannot be used", but that only held for
            # the wildcard branch -- a config listing OPENROUTER_API_KEY_2 explicitly (which is how
            # every pool here is written) published a pool advertising a key that was not set, so the
            # startup banner claimed 2x the throughput and 2x the failover headroom the run actually
            # had. One name is kept when nothing is set, so preflight still fails loudly rather than
            # the pool silently becoming empty.
            envs = [raw_env] if os.environ.get(raw_env) else []
            if not envs:
                envs = [raw_env] if not any(
                    os.environ.get(str(e.get("key_env") or "")) for e in (providers or [])
                ) else []

        # One entry per DISTINCT (model, key_env) -- de-duplicated, so a config that lists the same
        # key twice (or a wildcard that overlaps a literal name) cannot inflate the denominator the
        # surviving-key ratio is computed against.
        for env in envs:
            if not any(o["model"] == model and o["key_env"] == env for o in out):
                out.append({"model": model, "key_env": env})
    return out


# --------------------------------------------------------------------------- #
# KEY-POOL CAPACITY -- probe every key, scale concurrency to what survives, HALT at zero.
#
# The problem this solves: the pipeline had no notion of how much key capacity it actually had.
# One dead key in a pool either aborted the whole run (the old per-role preflights raised on ANY
# failure, including a 429 on a healthy key) or was retried forever, and the worker count never
# reflected reality. Found live 2026-07-29: ALIBABA_OR_API_KEY authenticated fine -- GET
# /api/v1/key answered HTTP 200 with limit_remaining ~999 -- while EVERY completion returned
# HTTP 402 "Insufficient credits". That figure is the key's weekly SPEND CAP, not money, which is
# why an auth-only check is useless and the probe below issues a real completion.
#
# Two modes, and exactly ONE test chooses between them (_KeyCapacity.bench):
#   min_ratio >  0  -> DRAIN: resize the concurrency cap; work in flight is never cancelled.
#   min_ratio == 0  -> HALT:  stop everything at once. A worker that keeps going against a
#                             keyless stage produces case dirs full of auth errors and
#                             `_(no response)_` bodies -- garbage that cleanup_unfinished deletes
#                             anyway, after wasting the wall-clock and risking a false stump.
# --------------------------------------------------------------------------- #

class _RunHalted(Exception):
    """The run is stopping (HALT); abandon this iteration without treating it as a case failure."""


@dataclass
class _PoolStage:
    """One key pool + its verdicts. ``pool`` is the EXPANDED list: one entry per distinct key."""

    name: str                     # human label, used in the report and the HALT reason
    pool: list[dict]              # [{model, key_env}, ...]
    probe_budget: int             # max_tokens the probe requests (see _preflight_key_pools)
    boolean: bool = False         # True -> ratio is 0 or 1, never a fraction
    enabled: bool = True          # False -> contributes NO ratio (excluded, never counted as 0)
    inherited: str = ""           # non-empty when this pool was inherited from another stage
    dead: set = None              # key_envs found dead (probe or mid-run bench)
    detail: dict = None           # key_env -> why it is dead / what the probe saw

    def __post_init__(self) -> None:
        if self.dead is None:
            self.dead = set()
        if self.detail is None:
            self.detail = {}

    def alive(self) -> list[dict]:
        return [e for e in self.pool if e["key_env"] not in self.dead]

    def ratio(self) -> float | None:
        """``None`` when this stage has no say (disabled, or no pool configured).

        ``None`` is NOT 0.0: a disabled examiner must not halt the run, while an ENABLED examiner
        with every key dead must.
        """
        if not self.enabled or not self.pool:
            return None
        n_alive = len(self.alive())
        if n_alive == 0:
            return 0.0
        return 1.0 if self.boolean else min(1.0, n_alive / len(self.pool))


def _probe_call(model: str, api_key: str, max_tokens: int) -> str:
    """One real completion on an EXPLICIT key. Returns the reply text (possibly empty).

    Two entrypoints, mirroring ``case_examiner.call_model``: the repo's ``scripts/`` directory has
    no ``__init__.py``, so a regular ``scripts`` package in site-packages can shadow it and make
    path 1 raise ``ModuleNotFoundError`` regardless of ``sys.path``. Path 2 lives under a real
    package and routes the same slugs through the same router. Deliberately NOT the engine's
    client: the engine is swappable (``examine.engine_orchestrator``), so the pipeline must be able
    to probe its own pools without it.
    """
    try:
        from scripts.generate_rlvr_cases_physics import _call_llm  # type: ignore

        return _call_llm("You are terse.", "Reply with exactly: OK",
                         model=model, max_tokens=max_tokens,
                         purpose="pool_probe", api_key=api_key) or ""
    except ImportError:
        pass
    from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (  # type: ignore
        _get_response_from_prompt,
    )
    res = _get_response_from_prompt(
        model, [{"role": "user", "content": "Reply with exactly: OK"}],
        system_prompt="You are terse.", max_tokens=max_tokens,
        purpose="pool_probe", api_key=api_key,
    ) or {}
    return str(res.get("text") or "")


def _probe_one_key(model: str, key_env: str, max_tokens: int) -> tuple[str, str]:
    """``("alive"|"dead", detail)`` for one ``(model, key_env)``.

    Classification follows ``_keyabort.classify_key_error``, and the bias is deliberate: **never
    shrink a pool on an ambiguous signal.**

    * ``dead``      -> dead. 401/403, and (since the 402 fix) out-of-credit too.
    * ``throttled`` -> **ALIVE.** A 429 proves the credential authenticates; it is capacity
                       pressure, and the pools already back off on it. Treating it as dead is the
                       mistake that motivated deleting the old preflights.
    * ``other``     -> one retry, then ALIVE with the detail recorded as a warning. A timeout or a
                       5xx says nothing about the key.
    * EMPTY reply twice -> dead, with the over-cap diagnosis. This is the one thing the old
      ``_preflight_subject`` caught that nothing else can: a provider reports an over-cap
      ``max_tokens`` as a blank reply, a blank subject reply is KEPT as a true stump, so the run
      fills stumped.json with false 5/5 stumps on a healthy key with a clean log. Reporting it as
      "dead" routes it through the same zero-live-keys stop instead of inventing a third verdict.
    """
    api_key = os.environ.get(key_env, "")
    if not api_key:
        return "dead", f"{key_env} is not set in the environment"

    def _why(exc: Exception) -> str:
        """One compact line. Providers answer with a whole JSON body (OpenRouter's 402 carries a
        message, a code, a limit_source AND a remedy_hint), and a raw slice of that ends mid-word in
        the middle of the HARD-STOP message. Prefer the human ``message`` field when there is one."""
        raw = " ".join(str(exc).split())
        m = re.search(r'"message"\s*:\s*"([^"]{3,240})"', raw)
        msg = m.group(1) if m else raw
        status = re.search(r"HTTP (\d{3})", raw)
        head = f"HTTP {status.group(1)} " if status else ""
        return f"{head}{msg[:200]}" + ("..." if len(msg) > 200 else "")

    detail = ""
    empties = 0
    for _attempt in range(2):
        try:
            txt = _probe_call(model, api_key, max_tokens)
        except Exception as exc:  # noqa: BLE001 - the classifier decides what it means
            kind = ka.classify_key_error(exc)
            detail = _why(exc)
            if kind == "dead":
                return "dead", detail
            if kind == "throttled":
                return "alive", f"throttled -- key authenticates ({detail})"
            continue                      # "other": retry once, then accept as alive
        if (txt or "").strip():
            return "alive", ""
        empties += 1
        detail = (f"EMPTY reply at max_tokens={max_tokens} -- how a provider reports an OVER-CAP "
                  f"budget; every trial would come back blank and be kept as a stump")
    if empties >= 2:
        return "dead", detail
    return "alive", detail or "unverified (transient failures, key not proven dead)"


def _preflight_key_pools(stages: list, *, configured: int,
                         verbose: bool = True) -> tuple[int, float]:
    """Probe EVERY key of EVERY enabled pool; return ``(scaled_max_concurrent, min_ratio)``.

    Raises ``ValueError`` iff some enabled stage has ZERO live keys -- the ONLY startup stop
    (R2). A partly-dead pool is normal and never fatal: the dead entries are simply removed from
    the stage's pool by the caller before it is exported, and concurrency is scaled down.

    One probe per unique ``(model, key_env)``, run in parallel. Deduping matters here: with
    generation, grading and judge all on ``deepseek/deepseek-v4-pro`` over the same two OpenRouter
    keys, the naive per-stage loop would issue 6 probes for 2 keys and could even reach
    contradictory verdicts. When two stages share a key at different budgets the probe uses the
    LARGER one -- it is the stricter test and subsumes the smaller.
    """
    budgets: dict[tuple[str, str], int] = {}
    for st in stages:
        if not st.enabled:
            continue
        for e in st.pool:
            k = (e["model"], e["key_env"])
            budgets[k] = max(budgets.get(k, 0), st.probe_budget)

    verdicts: dict[tuple[str, str], tuple[str, str]] = {}
    if budgets:
        items = sorted(budgets.items())
        with ThreadPoolExecutor(max_workers=min(8, len(items))) as tp:
            futs = {tp.submit(_probe_one_key, m, k, b): (m, k) for (m, k), b in items}
            for fut, ident in futs.items():
                try:
                    verdicts[ident] = fut.result()
                except Exception as exc:  # noqa: BLE001 - a probe crash must not be read as dead
                    verdicts[ident] = ("alive", f"probe crashed: {type(exc).__name__}: {exc}")

    for st in stages:
        for e in st.pool:
            state, why = verdicts.get((e["model"], e["key_env"]), ("alive", "not probed"))
            if state == "dead":
                st.dead.add(e["key_env"])
            if why:
                st.detail[e["key_env"]] = why

    if verbose:
        print("  [keys] pool probe:")
        for st in stages:
            r = st.ratio()
            if r is None:
                print(f"    {st.name:<15} -- no pool / disabled (excluded from the min)")
                continue
            tag = " boolean" if st.boolean else ""
            src = f" (inherited from {st.inherited})" if st.inherited else ""
            print(f"    {st.name:<15} {len(st.alive())}/{len(st.pool)} live  "
                  f"ratio={r:.2f}{tag}{src}")
            for e in st.pool:
                mark = "DEAD" if e["key_env"] in st.dead else "ok  "
                note = st.detail.get(e["key_env"], "")
                if mark == "DEAD" or note:
                    print(f"      {mark} {e['key_env']}"
                          + (f" -- {note}" if note else ""))

    empty = [st for st in stages if st.ratio() == 0.0]
    if empty:
        st = empty[0]
        why = "; ".join(f"{e['key_env']}: {st.detail.get(e['key_env'], 'dead')}"
                        for e in st.pool) or "no keys configured"
        raise ValueError(
            f"no working {st.name}: 0 of {len(st.pool)} key(s) live ({why}). "
            f"Every other stage may be fine -- this one has nothing left to route to, so the run "
            f"would emit garbage. Add credits / fix the key, add another providers[] entry, or "
            f"disable the stage."
        )

    ratios = [r for r in (st.ratio() for st in stages) if r is not None]
    min_ratio = min(ratios) if ratios else 1.0
    # floor, then clamp to >= 1: _set_max_concurrent(0) installs NO semaphore at all
    # (`n and n > 0 else None`), so an unclamped floor would REMOVE the cap instead of tightening
    # it -- the exact opposite of the intent.
    scaled = max(1, int(configured * min_ratio))
    if verbose:
        if scaled != configured:
            print(f"  [keys] min ratio {min_ratio:.2f} -> max_concurrent_model_calls "
                  f"{configured} -> {scaled}")
        else:
            print(f"  [keys] all pools at full capacity -> max_concurrent_model_calls {configured}")
    return scaled, min_ratio


class _KeyCapacity:
    """Live key counts shared by every worker, and the one branch that acts on a key death.

    A key benched here is benched for EVERY stage that references it -- a key dead for one role is
    dead for all, which is already how the engine's client treats its subject/judge pools.
    """

    def __init__(self, stages: list, *, configured: int, sem, on_halt) -> None:
        self._stages = list(stages)
        self._configured = int(configured)
        self._sem = sem
        self._on_halt = on_halt
        self._lock = threading.Lock()

    def min_ratio(self) -> float:
        ratios = [r for r in (st.ratio() for st in self._stages) if r is not None]
        return min(ratios) if ratios else 1.0

    def bench(self, key_env: str, reason: str = "") -> str:
        """Mark ``key_env`` dead everywhere. Returns ``"halt"``, ``"drain"`` or ``"noop"``."""
        with self._lock:
            touched = False
            for st in self._stages:
                if any(e["key_env"] == key_env for e in st.pool) and key_env not in st.dead:
                    st.dead.add(key_env)
                    st.detail[key_env] = reason or "benched mid-run"
                    touched = True
            if not touched:
                return "noop"
            mr = self.min_ratio()
            if mr == 0.0:
                dead_stage = next((st.name for st in self._stages if st.ratio() == 0.0), "?")
                self._on_halt(f"no working {dead_stage} -- last key {key_env} died: {reason}")
                return "halt"
            if self._sem is not None:
                new = self._sem.set_capacity(max(1, int(self._configured * mr)))
                print(f"  [keys] {key_env} benched ({reason}); min ratio {mr:.2f} -> "
                      f"max_concurrent_model_calls now {new} (draining, nothing cancelled)")
            return "drain"


def _build_examine_cfg(examine: dict, eval_cfg_path: str, load_config, RoleConfig):
    """Translate the config's ``examine`` block into an alibaba ``AppConfig``.

    Returns ``(cfg, author_with_llm)``: the ``qwen`` role slug is set to ``examine.subject_model``
    (pinned to ``subject_max_tokens``); authoring is deterministic unless ``examine.authoring_model``
    is set. The SOLVABILITY-JUDGE LANE IS RETIRED (§8) -- no ``judge{i}`` roles are built and
    ``examine.judge_models`` is no longer read; the subject stump gate is the only gate.
    Adapted from ``pipeline_alibaba_physics._build_alibaba_cfg`` but driven by THIS config."""
    subject_model = str(examine.get("subject_model", "alibaba/qwen3.7-max-thinking"))
    subject_max_tokens = int(examine.get("subject_max_tokens", 131072))
    authoring_model = examine.get("authoring_model") or None

    cfg = load_config()
    # Grading tolerance (the "1% error rule"): a subject trial is CORRECT iff percent_error <=
    # tol_pct. Tighter (smaller) -> the subject is stumped more easily. Config-driven; default 1%.
    try:
        cfg.thresholds.tol_pct = float(examine.get("tol_pct", cfg.thresholds.tol_pct))
    except (AttributeError, TypeError, ValueError):
        pass
    # Integer grading toggle: True (default) grades integer-kind GTs STRICTLY (exact nearest
    # integer); False grades them by the SAME tol_pct percentage rule as decimals (so a flag to
    # "use only the % diff"). Threaded via cfg.thresholds.integer_grading -> is_correct.
    try:
        cfg.thresholds.integer_grading = bool(
            examine.get("integer_grading", getattr(cfg.thresholds, "integer_grading", True)))
    except (AttributeError, TypeError, ValueError):
        pass
    # Subject-only EARLY-STOP: after the first `after` trials, if the subject was stumped in
    # <= `max_stumps` of them, ABANDON the case -- the remaining trials are never launched (so
    # their API cost is saved; an in-flight LLM call can't be cancelled, hence the un-run-them
    # approach). Threaded onto cfg.thresholds so it flows engine-side via run_case -> examine_question
    # with NO change to run_orchestration's signature. Disabled when enabled=false or after<=0.
    _early = examine.get("early_stop", {}) or {}
    try:
        cfg.thresholds.early_stop_enabled = bool(_early.get(
            "enabled", getattr(cfg.thresholds, "early_stop_enabled", False)))
        cfg.thresholds.early_stop_after = int(_early.get(
            "after", getattr(cfg.thresholds, "early_stop_after", 2)))
        cfg.thresholds.early_stop_max_stumps = int(_early.get(
            "max_stumps", getattr(cfg.thresholds, "early_stop_max_stumps", 0)))
    except (AttributeError, TypeError, ValueError):
        pass
    if "qwen" in cfg.roles:
        cfg.roles["qwen"].slug = subject_model
    else:
        cfg.roles["qwen"] = RoleConfig(
            role="qwen", slug=subject_model,
            reasoning_effort="high", thinking=True, temperature=0.9, max_tokens=subject_max_tokens,
        )
    author_with_llm = bool(authoring_model)
    if author_with_llm and "authoring" in cfg.roles:
        cfg.roles["authoring"].slug = str(authoring_model)

    try:
        _resp = json.loads(Path(eval_cfg_path).read_text(encoding="utf-8")).get("response_generation", {})
        _subj_max = int(_resp.get("max_tokens", 0))
        _subj_temp = _resp.get("temperature")
    except Exception:  # noqa: BLE001 - keep the role defaults
        _subj_max, _subj_temp = 0, None
    # (the judge max_tokens mirror went with the lane; the SUBJECT temperature mirror stays)
    if _subj_temp is not None and "qwen" in cfg.roles:
        cfg.roles["qwen"].temperature = float(_subj_temp)
    if "qwen" in cfg.roles:  # subject output budget pinned (a thinking subject needs headroom)
        cfg.roles["qwen"].max_tokens = subject_max_tokens
    return cfg, author_with_llm


# --------------------------------------------------------------------------- #
# Worker helpers (lifted out of main()). The generation loop's shared config,
# mutable run-state, and sync primitives are bundled into _RunCtx so these can
# live at module scope (not closures) and be exercised in isolation.
# --------------------------------------------------------------------------- #
@dataclass
class _RunCtx:
    """All state the worker helpers below need, threaded through as one context."""
    # --- resolved config (immutable for the run) ---
    cfg_dkg_path: str
    select_hardest: bool
    use_llm_hardness: bool
    hardness_top_k: int
    gm_random: bool
    group_mates_fixed: int | None
    max_group_mates: int
    include_downstream_chain: bool
    multistep_prob: float
    multistep_cap: int
    # Verified allowlist (y_as_x audit, git/fix_y_as_x.md section 15). ``multistep_seeds`` are the
    # functions proven to START a sound chain -- the multistep lane draws its seed from HERE
    # instead of sampling a domain first. ``multistep_edge_allow`` is the set of (up, down) pairs
    # the walk may traverse; BOTH gates are needed, because a good seed followed by a random hop
    # onto an unverified edge still yields a poisoned chain (measured: 71% of ungated chains).
    # ``None``/empty allow-set = gate disabled (legacy unfiltered behaviour).
    multistep_seeds: list[str]
    multistep_edge_allow: set[tuple[str, str]] | None
    # EDC-LEVEL SEED SCOPE (domain_tagging.level). "" = no scoping (the domain-then-equation draw);
    # "PHD" / "GRAD" = every seed is drawn UNIFORMLY from that level's pool and the domain is
    # DERIVED from the seed. ``level_funcs`` is that pool as a list (random.choice needs a
    # sequence), ``level_set`` the same names as a set (membership tests: the multistep allowlist
    # filter and the chain's domain fence). Both are None when scoping is off.
    seed_level: str
    level_funcs: list[str] | None
    level_set: set[str] | None
    target_cases: int
    loop_max_workers: int
    use_stressors_prob: float
    use_diversion_prob: float
    use_fact_anchors: bool
    use_image_prob: float
    coord_prob: float
    frame_prob: float
    units_mix: str
    phys_constants_state: bool
    round_order_to_state: bool
    textbook_only: bool
    add_audits: bool
    domain_tagging: bool
    eq_by_id: dict
    var_by_id: dict
    dkg_envelope: dict
    prune_dkg: bool
    # --- objects built during setup ---
    pipe: object
    stacks_dir: Path
    seeds_dir_abs: Path
    node_by_func: dict
    feeds_out: dict
    feeds_in: dict                # reverse of feeds_out (down_func -> [up_funcs]); chain feeders
    domains_df: object
    # --- shared mutable run-state ---
    domain_funcs_cache: dict
    used_seeds: set
    stats: dict
    iter_counter: object
    # --- synchronization ---
    select_lock: object
    counts_lock: object
    print_lock: object
    stop_event: object
    key_abort: object
    halt: object                  # _halt(reason) -> stop the whole run NOW (R9)
    capacity: object              # _KeyCapacity: bench a key -> DRAIN or HALT
    # --- examine (model-stumping; alibaba engine) ---
    target_stumps: int
    stumped_path: Path
    examine_out_root: Path
    exam_mode: str
    exam_trials: int
    exam_max_workers: int
    exam_stump_min: int
    alibaba_cfg: object
    author_with_llm: bool
    exam_client: object
    append_stump_fn: object
    examine_run_fn: object
    stump_thread_lock: object
    # --- validation-starvation breaker (changes_vm_2 OPEN RISK part 2) ---
    # Generation and validation run on DIFFERENT providers with NO backpressure between them:
    # generation spends OUR metered OpenRouter credit, the subject lane runs on free client keys.
    # If the subject lane stops answering for ANY reason -- revoked key, provider outage,
    # deprecated model slug, region block, a mass-moderation change -- then every iteration
    # generates a case (spending credit), fails to validate it, and never appends a stump. The
    # target is never reached, the loop never ends, and run_physics_supervised.sh relaunches on
    # any non-zero exit with NO credit check by design. Credit drains to zero producing cases
    # that can never be validated.
    #
    # Benching used to stop this by accident: the pool exhausted, is_key_error matched, the run
    # halted. Classifying moderation refusals as non-fatal (_keyabort._REFUSAL_MARKERS) correctly
    # removes that accident -- so the deliberate replacement has to exist, and it must key on the
    # OUTCOME rather than on key state. "Are cases being validated" is the invariant the run
    # actually cares about, and it fires identically for every cause above, none of which any
    # classifier can tell apart. 0 disables.
    max_unvalidated_streak: int
    unvalidated_streak: list          # single-element mutable counter, guarded by counts_lock


def _scope(rel: str, project_name: str) -> str:
    """Project-scope a base output dir: ``<rel>/<project_name>`` (or ``rel`` if no project)."""
    return f"{rel.rstrip('/')}/{project_name}" if project_name else rel


def _emit(lines: list[str], print_lock) -> None:
    """Flush one iteration's log lines as a single block so worker outputs don't interleave."""
    with print_lock:
        print("\n".join(lines))


# --------------------------------------------------------------------------- #
# EDC level (domain_tagging.level): PHD / GRAD seed pools
#
# The level of an equation is a pure function of its DOMAIN -- the SAME table the
# `graduate_level` tagging key is emitted from (domain_tagging.graduate_level_for), imported
# rather than re-listed so the level a case is SELECTED for and the level it is TAGGED with can
# never disagree. Corpus split today: 1012 PHD / 2107 GRAD over the 3119 DKG equations.
# --------------------------------------------------------------------------- #
_EDC_LEVELS = ("PHD", "GRAD")
_EDC_ALL = ("", "all", "any", "both", "none", "off")   # accepted spellings of "no scoping"


def _node_domain_str(node: dict) -> str:
    """A DKG equation node's domain as ONE comma-joined string.

    The DKG stores ``domain`` as a LIST (``["Condensed Matter Physics", "Topological Matter"]``);
    ``graduate_level_for`` takes the comma-joined form the corpus/tagging layer uses and takes the
    MAXIMUM level across the parts. Joining here is what keeps the two representations aligned."""
    dom = (node or {}).get("domain")
    if isinstance(dom, (list, tuple, set)):
        return ", ".join(str(d).strip() for d in dom if str(d).strip())
    return str(dom or "").strip()


def _build_level_pool(node_by_func: dict, level: str, keep_domains: list[str]) -> list[str]:
    """Every DKG function whose domain grades to ``level``, honouring ``equation_selection.domains``.

    The domain scope is applied with the SAME substring rule the DKG listing uses
    (``list --domain X`` matches ``x.lower() in eq["domain"].lower()``), so a kept domain of
    "Quantum Physics" pulls in the "Quantum Physics, Computational Physics" nodes exactly as the
    unscoped lane would. An empty ``keep_domains`` means no domain restriction. Sorted, so the pool
    -- and therefore a seeded run -- is reproducible."""
    out: list[str] = []
    keep = [k.lower() for k in keep_domains]
    for func, node in node_by_func.items():
        dom = _node_domain_str(node)
        if graduate_level_for(dom) != level:
            continue
        if keep and not any(k in dom.lower() for k in keep):
            continue
        out.append(func)
    return sorted(out)


def _select_level_seed(ctx: _RunCtx):
    """The EDC-level lane: draw a seed UNIFORMLY from the PHD (or GRAD) pool.

    NO DOMAIN PRE-SELECTION -- same shape as the multistep lane. The normal lane samples a DOMAIN
    first (weighted by its equation share) and then an equation inside it; here the pool IS the
    unit of selection, so every equation of the requested level is equally likely and the domain is
    DERIVED from the seed. The two are not equivalent: the domain-first draw is uniform over
    equations only because the domain weights are equation shares, and it cannot express "PHD only"
    at all, since a domain is wholly one level or the other.

    Returns ``(seed, domain, funcs, rationale)`` where ``funcs`` is the domain fence for the
    optional downstream chain: same-domain AND same-level, so a chained stack can never pull a
    GRAD equation into a PHD case through one of the 29 multi-domain nodes. ``None`` when the pool
    is empty (checked at startup, so this is a guard). Caller holds ``select_lock``."""
    pool = ctx.level_funcs or []
    if not pool:
        return None
    if ctx.select_hardest:
        # Same knob as the normal lane, but the candidate set is the WHOLE level pool rather than
        # one domain -- "hardest PHD equation in the corpus", not "hardest in a sampled domain".
        seed, rationale = pick_hardest_equation(
            list(pool), ctx.node_by_func,
            exclude=ctx.used_seeds, use_llm=ctx.use_llm_hardness, top_k=ctx.hardness_top_k,
        )
        rationale["method"] = f"hardest({ctx.seed_level} pool)"
    else:
        avail = [f for f in pool if f not in ctx.used_seeds] or list(pool)
        seed = random.choice(avail)
        rationale = {
            "method": f"random({ctx.seed_level} pool)", "chosen": seed, "chosen_score": 0.0,
            "n_candidates": len(avail), "deterministic_top": [],
        }
    rationale["edc_level"] = ctx.seed_level
    rationale["domain_derived_from_seed"] = True
    node = ctx.node_by_func.get(seed) or {}
    doms = {str(d).strip() for d in (node.get("domain") or []) if str(d).strip()}
    if doms:
        domain = sorted(doms)[0]
        fence = {f for f, n in ctx.node_by_func.items()
                 if doms & {str(d).strip() for d in (n.get("domain") or [])}}
        funcs = sorted(fence & (ctx.level_set or fence))
    else:                                   # untagged seed: no domain fence beyond the level pool
        domain, funcs = "", list(pool)
    return seed, domain, funcs, rationale


def _select_multistep_stack(ctx: _RunCtx):
    """The multistep lane: draw a seed from the VERIFIED allowlist and build its chain.

    NO DOMAIN PRE-SELECTION. The old flow sampled a domain and then hunted for a seed with a
    viable chain inside it, which mostly failed -- only ~130 of 3119 functions can start a
    physically sound chain, so a domain draw usually contained none. Here the seed is drawn
    uniformly from those 130 (``ctx.multistep_seeds``) and the domain is DERIVED from it. Chain
    coherence is preserved for free: the allowlist holds only same-domain edges, so a walk gated
    on it cannot leave the seed's domain.

    ``domain_set`` is computed from ``node_by_func`` (every function sharing >=1 domain with the
    seed) rather than via a ``dkg_main`` listing -- no subprocess, and it cannot disagree with the
    allowlist about what "same domain" means.

    Returns ``(domain, "", equations, rationale)``, or ``None`` when no allowlisted seed yields a
    chain -- the caller then falls through to the normal domain-then-seed lane, so a thin
    allowlist costs multistep cases rather than whole iterations. Caller holds ``select_lock``."""
    seeds = list(ctx.multistep_seeds or ())
    if not seeds:
        return None
    # Prefer unused seeds, then FALL BACK to already-used ones inside the same call. A plain
    # `unused or seeds` fallback starves the lane: ~9 of the 130 allowlisted seeds cannot actually
    # build (pk-name conflicts), so once the buildable ones are all used, `unused` is still
    # non-empty -- it just holds the unbuildable remainder -- and every later iteration would be
    # skipped. Concatenating instead means seed REUSE (a duplicate case) rather than starvation.
    fresh = [s for s in seeds if s not in ctx.used_seeds]
    stale = [s for s in seeds if s in ctx.used_seeds]
    random.shuffle(fresh)
    random.shuffle(stale)
    for seed in (fresh + stale)[:12]:           # bounded: 12 allowlisted seeds per iteration
        node = ctx.node_by_func.get(seed)
        if not node:
            continue
        seed_domains = set(node.get("domain") or [])
        if seed_domains:
            domain_set = {f for f, n in ctx.node_by_func.items()
                          if seed_domains & set(n.get("domain") or [])}
            domain = sorted(seed_domains)[0]
        else:                                   # untagged seed: no domain fence to apply
            domain_set, domain = set(ctx.node_by_func), ""
        # EDC-level scope: the walk stays inside the requested level too. ctx.multistep_seeds is
        # already filtered to the level at startup, so this only fences the HOPS -- needed because
        # a multi-domain node can bridge PHD and GRAD (e.g. "Condensed Matter Physics,
        # Topological Matter" shares a domain with plain condensed-matter GRAD equations).
        if ctx.level_set is not None:
            domain_set &= ctx.level_set
        equations, marker = _build_multistep_chain(ctx, seed, domain_set)
        if not equations:
            continue
        ctx.used_seeds.add(seed)
        rationale = {
            "method": "random(verified multistep allowlist)", "chosen": seed, "chosen_score": 0.0,
            "n_candidates": len(seeds), "deterministic_top": [], "seed": seed,
            "domain_derived_from_seed": True,
            "group_mates": [], "n_equations": len(equations), "multistep": marker,
        }
        return domain, "", equations, rationale
    return None


def _select_domain_and_stack(ctx: _RunCtx):
    """Pick a weighted-random domain and a seed equation, then build a (possibly multi-equation)
    stack: add up to ``group_mates`` OTHER equations from ONE of the seed's dynamical-problem
    groups ("random" -> 1..max_group_mates, or a fixed int, clamped to the group), and -- when
    include_downstream_chain -- each chosen equation's downstream y_as_x chain (feeds_out_to,
    transitive), domain-filtered so it cannot cross domains. Serialized (numpy/pandas .sample +
    used_seeds are not thread-safe). Returns ``(domain, problem, equations, rationale)``;
    ``equations`` is ``[]`` (and rationale None) when the domain has no usable equation.

    make_question_multistep is a PER-CASE PROBABILITY drawn here. A firing draw takes the
    multistep lane, which BYPASSES domain pre-selection: the seed comes from the verified
    allowlist and the domain is DERIVED from it (see ``_select_multistep_stack``). Any other
    case takes the normal domain-then-seed path below, unchanged.

    ``domain_tagging.level`` (PHD / GRAD) likewise REPLACES the domain draw with a uniform draw
    over that level's pool (``_select_level_seed``); "all" keeps the domain-then-equation path.
    The scope is applied to EVERY equation that enters the stack -- seed, group-mates and chain --
    not only the seed, so a level-scoped case is homogeneous by construction."""
    with ctx.select_lock:
        # PER-CASE multistep draw, taken BEFORE the domain sample because a firing draw replaces
        # it. Falls through to the normal lane when no allowlisted seed yields a chain, so a
        # thin allowlist degrades to fewer multistep cases rather than to skipped iterations.
        if ctx.multistep_prob > 0.0 and random.random() < ctx.multistep_prob:
            _ms = _select_multistep_stack(ctx)
            if _ms is not None:
                return _ms
            if ctx.multistep_prob >= 1.0:
                # p == 1.0 is the legacy `true`: the run is meant to be ENTIRELY multistep, so a
                # failed selection skips the iteration rather than silently emitting a
                # non-multistep case. (Measured build rate on the current allowlist is 100%, so
                # this is a guard, not a path taken in practice.)
                return "", "", [], None

        if ctx.seed_level:
            # EDC-LEVEL LANE (domain_tagging.level = PHD / GRAD). Replaces the domain draw:
            # the seed comes uniformly from the level pool and the domain follows from it.
            _lv = _select_level_seed(ctx)
            if _lv is None:
                return "", "", [], None
            seed, domain, funcs, rationale = _lv
        else:
            domain = ctx.domains_df.sample(n=1, weights="probability").iloc[0]["domain"]
            funcs = ctx.domain_funcs_cache.get(domain)
            if funcs is None:
                eqs = dkg_main(argv=["--config", ctx.cfg_dkg_path, "list", "--domain", domain])
                funcs = [f for f in pd.DataFrame(eqs).func_name.to_list() if f in ctx.node_by_func]
                ctx.domain_funcs_cache[domain] = funcs
            if not funcs:
                return domain, "", [], None  # keep the chosen domain for the skip log
            if ctx.select_hardest:
                # NB: with use_llm_hardness this calls the LLM while holding select_lock,
                # serializing selection across workers; tolerable because the default is
                # the fast random path below.
                seed, rationale = pick_hardest_equation(
                    funcs, ctx.node_by_func,
                    exclude=ctx.used_seeds, use_llm=ctx.use_llm_hardness, top_k=ctx.hardness_top_k,
                )
            else:
                avail = [f for f in funcs if f not in ctx.used_seeds] or funcs
                seed = random.choice(avail)
                rationale = {
                    "method": "random(domain)", "chosen": seed, "chosen_score": 0.0,
                    "n_candidates": len(avail), "deterministic_top": [],
                }
        rationale["seed"] = seed
        ctx.used_seeds.add(seed)

        # Dynamical-problem group-mates: add group_mates OTHER equations from ONE of the seed's
        # problem groups (a compound multi-equation case). A group-less seed -> just the seed.
        group = ctx.node_by_func[seed].get("dynamical_problem_other_group_members") or {}
        problem = ""
        sampled: list[str] = []
        if group and (ctx.gm_random or ctx.group_mates_fixed > 0):
            problem = random.choice(list(group.keys()))
            members = group.get(problem) or []
            others = [m for m in members if m != seed and m in ctx.node_by_func]
            if ctx.level_set is not None:
                # A dynamical-problem group is NOT domain-fenced, so under an EDC-level scope it is
                # the one path that could drag an off-level equation into the stack. Fence it.
                others = [m for m in others if m in ctx.level_set]
            k = min(random.randint(1, ctx.max_group_mates) if ctx.gm_random else ctx.group_mates_fixed,
                    len(others))
            sampled = random.sample(others, k) if k > 0 else []
        chosen = list(dict.fromkeys([seed, *sampled]))

        # Optional downstream y_as_x chain, then domain-filter (the chain must not cross domains).
        if ctx.include_downstream_chain:
            equations = list(dict.fromkeys(
                [*chosen, *_downstream_chain(chosen, ctx.feeds_out, ctx.node_by_func)]))
            domain_set = set(funcs)
            equations = [f for f in equations if f in domain_set]
        else:
            equations = chosen

        rationale["group_mates"] = sampled
        rationale["n_equations"] = len(equations)
        return domain, problem, equations, rationale


def _run_iteration(worker_id: int, iteration: int, ctx: _RunCtx) -> None:
    with ctx.counts_lock:
        ctx.stats["iterations"] += 1
    have = _count_stumped(ctx.stumped_path)
    log: list[str] = [
        f"\n===== [w{worker_id}] iter {iteration} | stumped {have}/{ctx.target_stumps} ====="
    ]
    start = time()

    domain, problem, equations, rationale = _select_domain_and_stack(ctx)
    if not equations:
        log.append(f"  (no usable equations in {domain}; skipping)")
        with ctx.counts_lock:
            ctx.stats["skipped"] += 1
        _emit(log, ctx.print_lock)
        return
    log.append(f"  domain={domain} | seed [{rationale['method']}, "
               f"score={rationale['chosen_score']}]: {rationale['seed']}")
    log.append(f"  dynamical_problem: {problem or '(none)'} | "
               f"+{len(rationale['group_mates'])} group-mate(s): {rationale['group_mates']} | "
               f"stack = {len(equations)} equation(s)")

    # Atomically claim the next case_N.json (cross thread + cross process).
    stack_obj = {"domain": domain, "dynamical_problem": problem, "equations": equations}
    _ms_marker = (rationale or {}).get("multistep")
    if _ms_marker:
        # The routed-chain contract travels stack -> seeds (step 0 carries it) -> generator
        # (--multistep reads it, verifies the routing on the frozen GT, stamps ground_truth.json).
        stack_obj["multistep"] = _ms_marker
        log.append(f"  multistep chain: sink={_ms_marker.get('sink')} | "
                   f"edges={[' -> '.join(e[:2]) for e in _ms_marker.get('edges', [])]}")
    stack_path = _allocate_stack(ctx.stacks_dir, stack_obj)
    log.append(f"  stack -> {stack_path.name}")

    # Per-case difficulty draws. Stressors and figures are INDEPENDENT Bernoulli draws (each
    # its OWN random.random()): on when its draw < the configured probability, so both / one /
    # neither may fire on a case.
    use_stressors = random.random() < ctx.use_stressors_prob
    use_diversion = random.random() < ctx.use_diversion_prob
    use_image = random.random() < ctx.use_image_prob
    # INDEPENDENT draws, one per gate -- they are not mutually exclusive and may both fire.
    # They used to share a single r with an if/elif, which made the second gate unreachable
    # whenever the first probability was 1.0: every r in [0,1) satisfied `r < 1.0`, so
    # require_frame_change_prob was dead config and no case ever requested a frame change.
    require_coordinate_transform = random.random() < ctx.coord_prob
    require_frame_change = random.random() < ctx.frame_prob

    # Drive orchestrate_evaluation_physics: step 0 -> step 1, then STOP. step_0_flatten writes
    # seeds to the project-scoped cfg["seeds_dir"] we set above; mirror that path here so cleanup
    # works if step 0 fails before returning.
    seeds_file = ctx.seeds_dir_abs / f"{stack_path.stem}_seeds.json"
    try:
        seeds_file = ctx.pipe.step_0_flatten(stack_path)
        # Hold one global model-call slot for the whole case-generation subprocess (it issues
        # generation-LLM calls the in-process semaphore cannot otherwise see), so total
        # concurrent generation calls stay under max_concurrent_model_calls.
        with _model_call_slot() as _got_slot:
            # HALT checkpoint. A closed slot means the run is stopping (the semaphore releases every
            # parked worker rather than letting it wait forever); a tripped abort means a stage has
            # no live keys. Either way, starting a generation here would spend a subprocess on dead
            # keys and write a case dir full of auth errors.
            if not _got_slot or ctx.key_abort.is_set():
                raise _RunHalted("run halted -- generation not started")
            # §11: prune the DKG to this stack. Whole lifetime is the call below, so it is
            # deleted in the `finally` rather than tracked through cleanup.
            _pruned = None
            if ctx.prune_dkg:
                _pruned = _prune_dkg(
                    _seed_ids_from_seeds_file(seeds_file, ctx.node_by_func),
                    ctx.eq_by_id, ctx.var_by_id, ctx.dkg_envelope,
                    seeds_file.with_name(f"{seeds_file.stem}_dkg.json"))
                if _pruned is None:
                    log.append("    !! DKG prune skipped -> using the full graph")
            try:
                factory = ctx.pipe.step_1_generate(
                    seeds_file,
                    dkg_path=_pruned,          # None -> the orchestrator uses the full graph
                        combined=True,
                    use_stressors=use_stressors,
                    use_diversion=use_diversion,
                    use_fact_anchors=ctx.use_fact_anchors,
                    multistep=bool(_ms_marker),
                    units_mix=ctx.units_mix,
                    require_coordinate_transform=require_coordinate_transform,
                    require_frame_change=require_frame_change,
                    use_image=use_image,
                    phys_constants_state=ctx.phys_constants_state,
                    round_order_to_state=ctx.round_order_to_state,
                    textbook_only=ctx.textbook_only,
                    add_audits=ctx.add_audits,
                )
            finally:
                # The pruned graph exists only for the call above.
                if _pruned is not None:
                    Path(_pruned).unlink(missing_ok=True)
    except _RunHalted as exc:
        # NOT a case failure: the run is stopping, so this stack/seed pair was never attempted.
        # Cleaned up so cleanup_unfinished has nothing partial to find, and NOT counted in
        # stats["failed"] -- otherwise a halt would look like a wave of generation failures.
        log.append(f"  {exc} (deleting stack + seeds)")
        stack_path.unlink(missing_ok=True)
        seeds_file.unlink(missing_ok=True)
        _emit(log, ctx.print_lock)
        return
    except Exception as exc:  # noqa: BLE001 - one bad slice must not kill the worker
        # A key error that ESCAPES the generation call means the pool was already exhausted --
        # `_pooled_generate` benches a dead key and retries the same call on the next live one, and
        # only re-raises when none remain. So this is the zero-live-keys condition: HALT.
        if ka.is_key_error(str(exc)):
            ctx.halt(f"key/auth error (generation): {exc}")
            log.append("  !!! KEY/AUTH ERROR (generation) -> HALTING run")
        log.append(f"  !!! case generation failed for {stack_path.stem}: {exc} "
                   f"(deleting stack + seeds)")
        stack_path.unlink(missing_ok=True)
        seeds_file.unlink(missing_ok=True)
        with ctx.counts_lock:
            ctx.stats["failed"] += 1
        _emit(log, ctx.print_lock)
        return

    produced = [
        d for d in sorted(factory.iterdir())
        if d.is_dir()
        and (d / "prompt.md").exists()
        and (d / "ideal_response.md").exists()
        and (d / "ground_truth.json").exists()
    ] if factory.exists() else []
    with ctx.counts_lock:
        ctx.stats["generated"] += len(produced)
        now = ctx.stats["generated"]
    log.append(f"  step 1 produced {len(produced)} case dir(s) under {factory.name} "
               f"(generated {now})")

    # ---- examine (model-stumping) -------------------------------------------------------
    # Put each produced SINGLE-question case to the subject model (Qwen by config) for the alibaba
    # stumping battery; append to the destination stumped JSON only when the subject fails
    # >= exam_stump_min of exam_trials (append_case_from_folder enforces the gate). Multi-question
    # cases are dropped, not examined, mirroring the alibaba driver. The run loops until
    # stumped.json holds target_stumps cases.
    for case_dir in produced:
        # HALT checkpoint, per case dir: abandon the rest of the batch instead of examining it
        # against a keyless stage (every trial would error and the case would be discarded anyway).
        if ctx.key_abort.is_set():
            log.append(f"  run halted -- {case_dir.name} and any remaining dirs not examined")
            break
        try:
            _gt = json.loads((case_dir / "ground_truth.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            _gt = {}
        if _question_count(_gt) != 1:
            log.append(f"  SKIP {case_dir.name} (multi-question) -> subject not examined")
            continue
        try:
            summary = ctx.examine_run_fn(
                case_dir / "prompt.md", case_dir / "ideal_response.md",
                case_dir / "ground_truth.json", ctx.examine_out_root,
                mode=ctx.exam_mode, trials=ctx.exam_trials, max_workers=ctx.exam_max_workers,
                cfg=ctx.alibaba_cfg, exam_client=ctx.exam_client,
                author_with_llm=ctx.author_with_llm,
            )
        except Exception as exc:  # noqa: BLE001 - one bad case must not kill the worker
            if ka.is_key_error(str(exc)):
                ctx.halt(f"key/auth error (examine): {exc}")
                log.append("  !!! KEY/AUTH ERROR (examine) -> HALTING run")
            log.append(f"  !!! examine failed for {case_dir.name}: {exc!r}")
            continue
        # §9: tag every results.json in this summary with domain / subdomain / tertiary_domain.
        # Never fatal -- tagging is a slice field, not part of the GT or scoring contract.
        if ctx.domain_tagging:
            try:
                _augment_summary_results(summary)
            except Exception as exc:  # noqa: BLE001
                log.append(f"    !! domain tagging (results.json) failed: {exc!r}")

        # Append each examined sub-dir to the unified stumped JSON, serialized across threads AND
        # processes (append_case_from_folder appends ONLY if the subject stumped >= exam_stump_min).
        # VALIDATION-STARVATION BREAKER (part 2). Tally how many subject trials this examine
        # actually GRADED. Counted per examined case, before any stump/append logic, so it
        # measures the validation lane itself and is unaffected by whether the subject happened
        # to be stumped.
        _graded_here = sum(_gradeable_trials(Path(d)) for d in summary.get("dirs", []))
        if ctx.max_unvalidated_streak > 0:
            with ctx.counts_lock:
                if _graded_here > 0:
                    # ANY gradeable trial means validation is working. Reset, so ordinary
                    # scattered moderation refusals or a one-off provider blip never accumulate.
                    ctx.unvalidated_streak[0] = 0
                else:
                    ctx.unvalidated_streak[0] += 1
                    _streak = ctx.unvalidated_streak[0]
                    if _streak >= ctx.max_unvalidated_streak:
                        ctx.halt(
                            f"validation starvation: {_streak} consecutive examined case(s) "
                            f"produced ZERO gradeable subject trials. Generation is spending "
                            f"metered credit on cases that are never validated and never "
                            f"appended, so the stump target can never be reached. Check the "
                            f"subject lane (key validity, provider status, model slug "
                            f"{ctx.alibaba_cfg and getattr(ctx.alibaba_cfg, 'subject_model', '?')!r}). "
                            f"Tune with run.max_unvalidated_streak (0 disables).")
                        log.append(f"  !!! VALIDATION STARVATION ({_streak} cases, 0 graded "
                                   f"trials) -> HALTING run before more credit is spent")
                    elif _streak > 1:
                        log.append(f"  !! no gradeable subject trials ({_streak}/"
                                   f"{ctx.max_unvalidated_streak} before halt)")

        for d in summary.get("dirs", []):
            case_json = Path(d) / f"{Path(d).name}.json"
            # §9.5: resolve the domains BEFORE taking the stumped-file lock -- the canonical remap
            # may issue an LLM call, and inside the cross-process FileLock that serializes every
            # worker behind one case. Skipped entirely when tagging is off, so the false path costs
            # nothing (the LLM call lives here).
            _sub_d = _tert_d = ""
            if ctx.domain_tagging:
                try:
                    _sub_d, _tert_d = _resolve_domains_for_dir(Path(d))
                except Exception as exc:  # noqa: BLE001
                    log.append(f"    !! domain resolve failed for {Path(d).name}: {exc!r}")
                    _sub_d = _tert_d = ""
            # §7.7: say what the examine CONCLUDED, even when the answer is "nothing".
            # The engine builds its verdict as a `note` STRING (examine.py, "subject ... not
            # stumped: 0/2 failures") which lands in results.json and never on stdout, and the block
            # below only logs SKIP / failures / stumps / rejections. So a case the subject answered
            # correctly produced no line at all, and "examined and passed" was indistinguishable from
            # "the examine silently did nothing" -- the exact hazard this examiner exists to close,
            # reproduced one layer up for the subject.
            for _note in _examine_notes(Path(d)):
                log.append(f"    {_note}")

            # §10: the post-stump CASE EXAMINER ran here, before the locks. Both post-stump lanes
            # are retired -- the subject stump gate is now the only gate.
            if ctx.key_abort.is_set():
                # Do not take the cross-process lock during a halt: main() is about to run
                # cleanup_unfinished, and a worker still writing here is exactly the delete-vs-write
                # race the bounded grace period exists to avoid.
                log.append(f"    run halted -- {Path(d).name} not appended")
                break
            try:
                with ctx.stump_thread_lock, FileLock(str(ctx.stumped_path) + ".lock"):
                    appended = ctx.append_stump_fn(
                        case_json, ctx.stumped_path, min_stumped=ctx.exam_stump_min)
                    # SAME file, SAME read-modify-write -> SAME locks. This call used to sit in
                    # the block BELOW, holding neither the thread lock nor the FileLock, and on
                    # 2026-08-05 its unlocked whole-file rewrite raced the locked append and
                    # erased 124 of that run's 192 entries. The LLM-capable half
                    # (_resolve_domains_for_dir) already ran at the top of this loop, outside the
                    # lock, so nothing in here issues a network call. Both sibling call sites in
                    # pipeline_alibaba_physics always had this right; this is their shape.
                    if appended is not None and ctx.domain_tagging:
                        try:
                            # case_dir -> the PHD/GRAD tag is read off the RAW corpus domain, not
                            # off _sub_d (which canonical_remap may have rewritten). Cached corpus
                            # lookup only -- no network call inside the lock.
                            _augment_stumped_entry(
                                ctx.stumped_path, appended["id"], _sub_d, _tert_d,
                                case_dir=Path(d))
                        except Exception as exc:  # noqa: BLE001
                            if getattr(exc, "unified_store_corrupt", False):
                                raise
                            # A domain tag is a slice field, not GT: never lose the append over it.
                            log.append(f"    !! domain tagging (stumped) failed: {exc!r}")
            except Exception as exc:  # noqa: BLE001 - append must not kill the worker
                # The append used to swallow key errors; a dead key surfacing here must
                # still trip the run-wide abort.
                if ka.is_key_error(str(exc)):
                    ctx.halt(f"key/auth error (stump append): {exc}")
                    log.append("  !!! KEY/AUTH ERROR (stump append) -> HALTING run")
                # A corrupt unified store is RUN-fatal, not case-fatal. The store has been
                # quarantined, so merely continuing means the next append starts a fresh array at
                # id=1 and silently orphans everything written so far -- exactly the failure this
                # detection exists to stop. Checked by MARKER ATTRIBUTE rather than by importing
                # the exception: the examine engine is selected dynamically by config and the
                # pipeline must never know its file layout (see _import_examine_engine).
                elif getattr(exc, "unified_store_corrupt", False):
                    ctx.halt(f"corrupt unified stumped store: {exc}")
                    log.append("  !!! CORRUPT STUMPED STORE -> HALTING run (no case data is "
                               "lost; rebuild the set from the case dirs)")
                log.append(f"    !! stump append failed for {Path(d).name}: {exc!r}")
                appended = None

            if appended is not None:
                with ctx.counts_lock:
                    ctx.stats["stumped"] += 1
                    # HIGH-WATER MARK of the file's own length, as reported by the writer that
                    # holds the lock. stats["stumped"] counts append CALLS and may legitimately
                    # exceed the file length (re-examining a case_id UPDATES in place without
                    # growing it), so on its own it cannot witness loss -- which is how a
                    # 192-vs-68 discrepancy shipped unnoticed. A live count BELOW this mark means
                    # entries that were demonstrably written are gone. See _stump_loss.
                    _tot = int(appended.get("total") or 0)
                    if _tot > int(ctx.stats.get("stumped_high_water") or 0):
                        ctx.stats["stumped_high_water"] = _tot
                log.append(f"    stumped: {appended['action']} id={appended['id']} "
                           f"(total {appended['total']}) <- {Path(d).name}")

    elapsed = time() - start
    minutes, seconds = divmod(elapsed, 60)
    log.append(f"  [w{worker_id}] {stack_path.stem} done in {int(minutes)}m {seconds:.1f}s")
    _emit(log, ctx.print_lock)


def _stump_loss(ctx: _RunCtx) -> int:
    """Entries the unified stumped file has LOST since the last append, else 0.

    Compares the live count against the writer-reported HIGH-WATER MARK, not against
    ``stats["stumped"]``: an append that updates an existing ``case_id`` in place bumps the call
    counter without growing the file, so a call-count comparison false-positives on any re-run.

    Cheap enough to sit in the hot loop -- the loop already calls ``_count_stumped`` twice per
    iteration for its stop condition, and that is memoized on ``(mtime_ns, size)``. Placing the
    check here rather than only at exit is the whole point: on 2026-08-05 the loss happened at
    ~16:43 and the run continued for another 53 minutes of API spend before printing two numbers
    that disagreed by 124, with nothing comparing them. A corrupt file lands here too --
    ``_count_stumped`` reports 0 for JSON it cannot parse."""
    with ctx.counts_lock:
        mark = int(ctx.stats.get("stumped_high_water") or 0)
    return max(0, mark - _count_stumped(ctx.stumped_path))


def _halt_on_stump_loss(ctx: _RunCtx) -> bool:
    """Halt the run if the unified file has shrunk. True when it has (caller should stop).

    RUN-fatal on purpose. Every stumped case is complete in its own dir, so nothing is
    unrecoverable -- but continuing appends onto a file that just lost entries, and the longer it
    runs the more the shipped set diverges from the run's real yield."""
    lost = _stump_loss(ctx)
    if not lost:
        return False
    ctx.halt(f"unified stumped file lost {lost} entrie(s) -- it shrank below the "
             f"{int(ctx.stats.get('stumped_high_water') or 0)} entries already written. "
             f"No case data is lost; rebuild the set from the case dirs.")
    return True


def _worker(worker_id: int, ctx: _RunCtx) -> None:
    # Generate + examine cases until the destination stumped JSON holds `target_stumps` stumped
    # cases (the ONLY ending flag; mirrors the alibaba driver's _count_stumped loop). Up to
    # ~loop_max_workers iterations may already be in flight when the target is crossed, so the
    # final count can overshoot by roughly the worker count -- those extra stumped cases are
    # still valid output and are kept.
    while not ctx.stop_event.is_set():
        if _halt_on_stump_loss(ctx):
            break
        if _count_stumped(ctx.stumped_path) >= ctx.target_stumps:
            ctx.stop_event.set()
            break
        iteration = next(ctx.iter_counter)
        try:
            _run_iteration(worker_id, iteration, ctx)
        except Exception:  # noqa: BLE001 - a crashed iteration must not kill the worker
            with ctx.print_lock:
                print(f"[w{worker_id}] iteration {iteration} crashed:\n{traceback.format_exc()}")
        if _halt_on_stump_loss(ctx):
            break
        if _count_stumped(ctx.stumped_path) >= ctx.target_stumps:
            ctx.stop_event.set()
            break


def _predefinitions(argv: list[str] | None = None) -> _RunCtx:
    """All pre-worker setup, returned as one run context: parse args, load + resolve the config,
    build the generation pipeline (model / provider key / project scoping / env), load the DKG
    index + domain table, print the run banner, and pack the shared config + run-state + sync
    primitives into a _RunCtx for the worker pool."""
    parser = argparse.ArgumentParser(
        prog="pipeline_physics_general",
        description="General-case physics case generator: pick a domain + equation, then run "
                    "orchestrate_evaluation_physics step 0 (flatten) + step 1 (generate). "
                    "No alibaba / Qwen / rephrase / scoring.",
    )
    parser.add_argument(
        "--config", "-c", default=None,
        help="Path to config_pipeline_physics_general.json "
             "(default: next to this file, or $PHYSICS_GENERAL_CONFIG).",
    )
    args = parser.parse_args(argv)

    # Windows consoles default to cp1252; physics prompts carry unicode (a x 10^n, Greek
    # letters, etc.), so force UTF-8 on stdout/stderr to avoid UnicodeEncodeError.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    # Load the repo .env into os.environ so provider keys (OPENROUTER / ALIBABA / GROK / GEMINI /
    # ANTHROPIC) reach BOTH the generation subprocess AND the examine's DIRECT os.environ reads
    # (_get_response_from_prompt / _preflight_api). Parsed HERE by hand -- NO python-dotenv dependency
    # (it may be absent, in which case config.py's load_dotenv is a silent no-op). Shell-set vars WIN:
    # an existing os.environ entry is never overridden.
    _env_file = _REPO_ROOT / ".env"
    if _env_file.exists():
        try:
            for _line in _env_file.read_text(encoding="utf-8").splitlines():
                _line = _line.strip()
                if not _line or _line.startswith("#") or "=" not in _line:
                    continue
                _k, _v = _line.split("=", 1)
                _k = _k.strip()
                if _k and _k not in os.environ:
                    os.environ[_k] = _v.strip().strip('"').strip("'")
        except OSError:
            pass

    cfg = _load_general_config(args.config)

    # ---- Resolve config (the single source of truth; nothing hardcoded) --------------------
    gen = cfg.get("generation", {})
    gen_model = str(gen.get("model", "")).strip()
    if not gen_model:
        raise ValueError(
            "config_pipeline_physics_general.json: generation.model is REQUIRED -- it is the LLM "
            "that authors processes 0 and 1. Set it in the config; it is never hardcoded here."
        )
    # Audit / verification sub-model inside generation. Empty -> same as the author model, so the
    # whole run uses ONE provider (e.g. all-DeepSeek-via-OpenRouter needs only OPENROUTER_API_KEY).
    audit_model = str(gen.get("audit_model", "")).strip() or gen_model

    run = cfg.get("run", {})
    target_cases = int(run.get("target_cases", 1000))
    loop_max_workers = int(run.get("loop_max_workers", 50))
    max_concurrent = int(run.get("max_concurrent_model_calls", loop_max_workers * 5))

    eqsel = cfg.get("equation_selection", {})
    select_hardest = bool(eqsel.get("select_hardest_equation", False))
    use_llm_hardness = bool(eqsel.get("use_llm_hardness", True))
    hardness_top_k = int(eqsel.get("hardness_llm_top_k", 12))
    # Multi-equation stacks: add group-mates from the seed's dynamical-problem group. "random" ->
    # a random count in [1, max_group_mates] (like the source driver's random.randint(1,5)); an
    # int N -> exactly N (clamped to what the group has); 0 -> seed only.
    _group_mates = eqsel.get("group_mates", "random")
    _gm_random = isinstance(_group_mates, str) and _group_mates.strip().lower() == "random"
    group_mates_fixed = None if _gm_random else int(_group_mates)
    max_group_mates = int(eqsel.get("max_group_mates", 5))
    include_downstream_chain = bool(eqsel.get("include_downstream_chain", False))

    # make_question_multistep: PER-CASE PROBABILITY (legacy booleans accepted -- true==1.0,
    # false==0.0). When a case's draw fires, its stack becomes a routed y_as_x chain converging on
    # ONE sink; only the sink is asked and graded (final value only). FAIL-FAST validation, not
    # silent coupling: the include_downstream_chain / group_mates=0 pairing is required only at
    # probability 1.0 (a wholly multistep run -- the legacy `true`); at a fractional probability
    # the NON-multistep cases legitimately use those knobs and the multistep lane never reaches
    # the group-mate code, so the two modes coexist. The router import is required at any p > 0.
    _ms_raw = eqsel.get("make_question_multistep", False)
    if isinstance(_ms_raw, bool):
        multistep_prob = 1.0 if _ms_raw else 0.0
    else:
        try:
            multistep_prob = float(_ms_raw)
        except (TypeError, ValueError):
            raise ValueError(
                f"equation_selection.make_question_multistep must be a probability in [0,1] or a "
                f"bool (got {_ms_raw!r})") from None
    if not 0.0 <= multistep_prob <= 1.0:
        raise ValueError(
            f"equation_selection.make_question_multistep must lie in [0,1] (got {multistep_prob})")
    multistep_cap = int(eqsel.get("multistep_max_equations", 3))
    # VERIFIED ALLOWLIST (y_as_x audit, git/fix_y_as_x.md section 15): the seeds proven to start a
    # physically sound chain, plus the edges the walk may traverse. Of the 435 y_as_x couples the
    # router can bind only ~40% are semantically sound, so an ungated walk shipped a broken edge in
    # 71% of chains (8.3% clean at 3 hops). Gating the seed AND every hop makes a multistep case
    # clean by construction.
    multistep_seeds: list[str] = []
    multistep_edge_allow: set[tuple[str, str]] | None = None
    if multistep_prob > 0.0:
        _ms_problems: list[str] = []
        if multistep_prob >= 1.0:
            if not include_downstream_chain:
                _ms_problems.append("equation_selection.include_downstream_chain must be true "
                                    "when make_question_multistep == 1.0")
            if _gm_random or (group_mates_fixed or 0) != 0:
                _ms_problems.append(
                    f"equation_selection.group_mates must be 0 (got {_group_mates!r}) when "
                    f"make_question_multistep == 1.0 -- a group-mate is not y_as_x of the chain "
                    f"and would add a disconnected extra question")
        if multistep_cap < 2:
            _ms_problems.append(
                f"equation_selection.multistep_max_equations must be >= 2 (got {multistep_cap})")
        if _routed_links is None:
            _ms_problems.append(
                "tracer_kb.rlvr_physics.ground_truth.routed_links failed to import -- the chain "
                "builder mirrors the engine's routing and cannot run without it")
        _allow_rel = str(eqsel.get("multistep_verified_edges", "")).strip()
        if _allow_rel:
            _allow_p = Path(_allow_rel)
            if not _allow_p.is_absolute():
                _base = Path(args.config) if args.config else Path(_DEFAULT_CONFIG_PATH)
                _allow_p = _base.resolve().parent / _allow_rel
            if not _allow_p.exists():
                _ms_problems.append(
                    f"equation_selection.multistep_verified_edges not found: {_allow_p}")
            else:
                _allow = json.loads(_allow_p.read_text(encoding="utf-8"))
                multistep_seeds = [str(s) for s in (_allow.get("seeds") or [])]
                multistep_edge_allow = {
                    (str(e.get("up")), str(e.get("down")))
                    for e in (_allow.get("edges") or []) if e.get("up") and e.get("down")}
                if not multistep_seeds or not multistep_edge_allow:
                    _ms_problems.append(
                        f"{_allow_p} carries no seeds/edges -- it must hold the verified "
                        f"multistep allowlist")
        else:
            print("  WARN: equation_selection.multistep_verified_edges is empty -- multistep "
                  "chains are UNGATED; ~71% of chains then carry a semantically broken edge "
                  "(see git/fix_y_as_x.md)")
        if _ms_problems:
            raise ValueError(
                "make_question_multistep prerequisites not met: " + "; ".join(_ms_problems))

    opts = cfg.get("case_options", {})
    textbook_only = bool(opts.get("textbook_only", True))
    use_stressors_prob = float(opts.get("use_stressors_prob", 0.0))
    use_diversion_prob = float(opts.get("use_diversion_prob", 0.0))
    # STRUCTURAL boolean, not a per-case probability: it changes how INPUTS are fabricated
    # (a tabulated value replaces a sampled one), and it only has any effect on the handful
    # of slices whose equations carry a curated table binding, so a probability on top would
    # just make an already-rare lane rarer.
    use_fact_anchors = bool(opts.get("use_fact_anchors", False))
    use_image_prob = float(opts.get("use_image_prob", 0.0))
    phys_constants_state = bool(opts.get("phys_constants_state", True))
    round_order_to_state = bool(opts.get("round_order_to_state", True))
    units_mix = str(opts.get("units_mix", "off"))
    # Responsible-AI audit trail (case_options.add_audits): when true, record + attach every
    # audit/check/fix output (organized by round + step) to each stumped case in stumped.json +
    # results.json. Exported so BOTH the examine engine (main process) and every step_1_generate
    # subprocess (inherits os.environ) see it. Gated end-to-end (--add-audits + ALIBABA_ADD_AUDITS).
    add_audits = bool(opts.get("add_audits", False))
    os.environ["ALIBABA_ADD_AUDITS"] = "1" if add_audits else "0"

    # §9: domain / subdomain / tertiary_domain tagging of results.json + the stumped entries.
    # Default TRUE -- it was unconditional before this block existed (a client submission
    # requirement, and the module is shared verbatim with the alibaba driver), so `false` is the
    # deliberate opt-out, not the default.
    # §11: per-stack DKG prune. Each generation SUBPROCESS re-parses the whole graph; handing it
    # only the equations its stack touches cuts that from ~81 MB to ~0.1 MB per call.
    prune_dkg = bool((cfg.get("dkg_prune") or {}).get("enabled", True))

    _dtag = cfg.get("domain_tagging") or {}
    domain_tagging = bool(_dtag.get("enabled", True))
    # ENV PRECEDENCE IS THE OPPOSITE OF §10.4: an operator's shell export WINS. Only seed the var
    # from config when it is unset, so `ALIBABA_DOMAIN_CANONICAL=0 python pipeline...` still
    # disables the remap for a one-off run without editing the config.
    if os.environ.get("ALIBABA_DOMAIN_CANONICAL") is None:
        os.environ["ALIBABA_DOMAIN_CANONICAL"] =             "1" if bool(_dtag.get("canonical_remap", True)) else "0"
    # domain_tagging.edc_level -> emit `graduate_level` (PHD / GRAD) alongside the domain keys.
    # Same env precedence as above: an operator export wins over the config for a one-off run.
    # Defaults to FALSE -- the key is additive to a delivered schema, so a run has to ask for it.
    if os.environ.get("ALIBABA_DOMAIN_EDC_LEVEL") is None:
        os.environ["ALIBABA_DOMAIN_EDC_LEVEL"] = "1" if bool(_dtag.get("edc_level", False)) else "0"
    # domain_tagging.level -> SEED SCOPE by EDC level. "all" (default) = unchanged behaviour (a
    # weighted domain draw, then an equation inside it). "PHD" / "GRAD" = draw every seed uniformly
    # from that level's pool instead, so a whole run is homogeneous in level. INDEPENDENT of
    # edc_level above: that one only decides whether the `graduate_level` KEY is written to the
    # output; this one decides which equations are USED. Same level table for both, so a run
    # scoped to PHD tags PHD.
    _lvl_raw = str(_dtag.get("level", "all") or "").strip()
    if _lvl_raw.lower() in _EDC_ALL:
        seed_level = ""
    else:
        _hit = [lv for lv in _EDC_LEVELS if lv.lower() == _lvl_raw.lower()]
        if not _hit:
            raise ValueError(
                f"domain_tagging.level must be one of PHD / GRAD / all (got {_lvl_raw!r})")
        seed_level = _hit[0]
    coord_prob = float(opts.get("require_coordinate_transform_prob", 0.15))
    frame_prob = float(opts.get("require_frame_change_prob", 0.15))

    # ---- examine (model-stumping) -- the alibaba stumping pass wired into the loop ----------
    examine = cfg.get("examine", {})
    target_stumps = int(run.get("target_stumps", target_cases))
    exam_mode = str(examine.get("mode", "examine"))
    exam_trials = int(examine.get("trials", 5))
    exam_max_workers = int(examine.get("max_workers", 5))
    exam_stump_min = int(examine.get("stump_min", 3))
    exam_tol_pct = float(examine.get("tol_pct", 1.0))
    exam_rephrase = bool(examine.get("rephrase", False))
    exam_latexify = bool(examine.get("latexify", False))
    # The examine ENGINE is selected by ONE config key -- examine.engine_orchestrator -- naming the
    # engine's single integration MODULE (its `orchestrator` file), e.g. "alibaba_physics.orchestrator"
    # or a full self-contained copy's "myengine.orchestrator". The pipeline imports ONLY
    # that module and reads the whole engine interface off it (the orchestrator re-exports whatever its
    # submodules define), so swapping engines never touches the pipeline and the pipeline never knows
    # the engine's internal file layout. See _import_examine_engine for the exact contract.
    engine_orchestrator = (str(examine.get("engine_orchestrator", "alibaba_physics.orchestrator")).strip()
                           or "alibaba_physics.orchestrator")
    _eng = _import_examine_engine(engine_orchestrator)  # raises ValueError (with the contract) on failure
    append_stump_fn = _eng["append_case_from_folder"]
    examine_run_fn = _eng["run_orchestration"]
    # Question-rephrase / ideal-strip pass inside the examine (the alibaba orchestrator reads the
    # ALIBABA_REPHRASE env var, set here from the config; needs an ANTHROPIC/OPENROUTER key to run
    # live, else it is a silent no-op).
    os.environ["ALIBABA_REPHRASE"] = "1" if exam_rephrase else "0"
    # LaTeX format pass (Unicode/Markdown math -> LaTeX) inside the SAME engine orchestrator,
    # right after the rephrase; the orchestrator reads ALIBABA_LATEXIFY, set here from the
    # config. Needs an ANTHROPIC/OPENROUTER key to run live, else a silent no-op.
    os.environ["ALIBABA_LATEXIFY"] = "1" if exam_latexify else "0"
    # Config-drive the examine's HELPER/grading LLM (final-answer extraction + the unit-equivalence
    # rescue + latexify/enrichment -- everything the engine's template_export._call_opus does): read
    # at call time from this env var, so NO opus model is hardcoded in the engine package.
    exam_grading_model = str(examine.get("grading_model", "deepseek/deepseek-v4-pro")).strip()
    os.environ["ALIBABA_LLM_MODEL"] = exam_grading_model
    # NO per-ROLE startup probes. Four of them used to run here -- grading judge, judge_models,
    # subject and case examiner -- each pinging ONE key for its role and raising ValueError on any
    # failure. They are superseded by the single POOL probe further down (`_preflight_key_pools`),
    # which is strictly better on both axes: it probes EVERY key rather than one, and it stops the
    # run only when a stage has NOTHING left (a partly-dead pool now benches the dead keys and
    # scales concurrency instead). It keeps the one thing that mattered -- the subject pinged at its
    # REAL max_tokens, because an over-cap budget returns blank on every trial and a blank subject
    # reply is kept as a true stump -- and drops what hurt: two of the four had NO 429 tolerance
    # whatsoever (the judge probe went through `_call_opus`, which swallows every exception and
    # returns None; the examiner probe used single-shot `_call`, not `_call_retrying`) and both
    # reported a plain rate limit as "a missing or invalid provider key".

    # POST-STUMP CASE EXAMINER -- REMOVED (§10). It was the last gate before a case reached the
    # stumped JSON, and it earned its keep when ~60% of stumped candidates carried a prompt or
    # ideal-response defect. After the equations-file correction (corpus audit 2026-07-30: GT-ok
    # 1325 -> 1359, wrong constants 589 -> 0, answer-leaks 1296 -> 0) that defect class is largely
    # gone, so what remained of its output was FALSE REJECTIONS of sound cases -- at two
    # multi-minute LLM calls per candidate. Together with the solvability-judge lane (§8) it goes,
    # leaving the SUBJECT STUMP GATE as the only gate; legitimacy is enforced upstream by the
    # GT-build gates and the C-series audits (C34 in particular catches the defect class the
    # examiner found). If stump quality regresses the fix is another deterministic gate or another
    # C-check -- NOT a resurrected examiner.
    #
    # Deleting the exports is not enough. The driver loads the repo .env into os.environ at
    # startup and the engine calls ExaminerConfig.from_env() on EVERY append, so one stale
    # ALIBABA_CASE_EXAMINER=1 in a shell or .env would silently re-arm the lane for a whole run,
    # with no config key left to explain the rejections. Hard-clear it. Six vars are popped though
    # this driver only ever set four: the list mirrors what from_env READS, and popping an unset
    # var is a no-op.
    for _ce_env in ("ALIBABA_CASE_EXAMINER_MODEL", "ALIBABA_CASE_EXAMINER_MAX_TOKENS",
                    "ALIBABA_CASE_EXAMINER_ATTEMPTS", "ALIBABA_CASE_EXAMINER_TOL_PCT",
                    "ALIBABA_CASE_EXAMINER_REPORT", "ALIBABA_CASE_EXAMINER_POOL"):
        os.environ.pop(_ce_env, None)
    os.environ["ALIBABA_CASE_EXAMINER"] = "0"

    paths = cfg.get("paths", {})
    _tp = _THIS.parents[3]  # tracer_process
    cfg_dkg_path = str(_resolve_path(
        paths.get("config_dkg", ""),
        default=_tp / "knowledge_graph" / "config_knowledge_graph_physics.json"))
    # Case-GENERATION backend config. Steps 0 (flatten) + 1 (generate) are implemented inside
    # orchestrate_evaluation_physics.py (EvaluationOrchestrator), which is configured by this file:
    # it supplies factory_dir, the generate-script path, the physics GT corpus, the DKG paths, the
    # retriever health URL, etc. This pipeline invokes ONLY steps 0-1 and never the evaluation steps
    # (1b respond / 2 score / 3 assemble) or their eval-only config sections. Located internally by
    # default (not surfaced in the general config); override with paths.generation_backend_config.
    gen_backend_cfg_path = str(_resolve_path(
        paths.get("generation_backend_config", ""),
        default=_tp / "evaluation_cases_creation" / "config_evaluation_physics.json"))
    # Project scoping: every per-run output goes under <base>/<project_name>. project_name is a
    # top-level config key (e.g. "alibaba_1"); empty -> no project subfolder (legacy flat layout).
    project_name = str(cfg.get("project_name", "")).strip()
    _stacks_rel = paths.get("stacks_dir", "") or "tracer_process/stacks_dir"
    _seeds_rel = paths.get("seeds_dir", "") or "tracer_process/seeds_dir"
    _cases_rel = paths.get("cases_root", "") or "data/rlvr_physics"

    stacks_dir = _resolve_path(_scope(_stacks_rel, project_name), default=_tp / "stacks_dir")   # abs Path for _allocate_stack
    seeds_dir_rel = _scope(_seeds_rel, project_name)                                         # repo-rel str -> cfg["seeds_dir"]
    seeds_dir_abs = _resolve_path(seeds_dir_rel, default=_tp / "seeds_dir")       # abs Path for pre-seed cleanup
    factory_rel = _scope(_cases_rel, project_name) if project_name else ""                      # "" -> keep backend default

    # Project output root: <output_project_dir>/<project_name>/. The examine's per-case split dirs
    # go under .../cases/ and the destination stumped JSON at the project root. The run loops until
    # that JSON holds target_stumps cases (resume-by-default: an existing file is continued, not
    # wiped). output_project_dir defaults to "outputs_physics".
    #
    # THE FILENAME CARRIES THE EDC LEVEL -- stumped_physics_all / _phd / _grad .json. A level-scoped
    # run is a DIFFERENT deliverable, not more of the same corpus, so the level belongs in the name
    # rather than only in each entry's `graduate_level` key: three runs can then share one
    # project_name without their stumps merging into one file, and the target_stumps counter is
    # per-level (100 PHD stumps means 100 PHD stumps, not 100 of whatever came out). The legacy
    # name was a bare "stumped.json"; an existing one is NOT adopted silently -- see the notice
    # emitted below -- because a mixed-level corpus quietly continuing as a PHD run is exactly the
    # confusion the split is meant to prevent.
    _out_rel = paths.get("output_project_dir", "") or "outputs_physics"
    _out_proj_root = _resolve_path(_scope(_out_rel, project_name), default=_REPO_ROOT / "outputs_physics")
    examine_out_root = _out_proj_root / "cases"
    examine_out_root.mkdir(parents=True, exist_ok=True)
    stumped_path = _out_proj_root / f"stumped_physics_{(seed_level or 'all').lower()}.json"
    _legacy_stumped = _out_proj_root / "stumped.json"
    if _legacy_stumped.exists() and not stumped_path.exists():
        print(f"  NOTE: a legacy {_legacy_stumped.name} ({_count_stumped(_legacy_stumped)} entries) "
              f"sits in this project dir but is NOT continued -- this run writes "
              f"{stumped_path.name}. To carry it over, stop the run and rename it:")
        print(f"        mv {_legacy_stumped} {stumped_path}")

    # ---- Build the generation pipeline and INJECT the generation model from THIS json ------
    orch = EvaluationOrchestrator(gen_backend_cfg_path)
    pipe = orch.pipeline
    # The LLM for processes 0+1 comes from THIS config, overriding config_evaluation_physics.json's
    # case_generation.model. step_1_generate passes it to generate_rlvr_cases_physics.py as --model.
    pipe.cfg["case_generation"]["model"] = gen_model

    # Project-scope the generation outputs (in memory; the shared backend config on disk is untouched):
    #   seeds  -> <seeds_dir>/<project>/case_N_seeds.json   (step_0_flatten reads cfg["seeds_dir"])
    #   cases  -> <cases_root>/<project>/...                (step_1_generate reads cfg["factory_dir"])
    #   stacks -> <stacks_dir>/<project>/case_N.json        (written directly by this pipeline below)
    pipe.cfg["seeds_dir"] = seeds_dir_rel
    if factory_rel:
        pipe.cfg["factory_dir"] = factory_rel

    # The provider key follows the model string via the SHARED router (tracer_kb.llm_providers, the
    # SAME table used by the generation call, the examine dispatch, and the preflight -- they can
    # never diverge). Native lanes: claude*/anthropic/* -> ANTHROPIC_API_KEY; google/|gemini ->
    # GEMINI_API_KEY; alibaba/|dashscope/ -> ALIBABA_API_KEY; xai/|grok -> GROK_API_KEY; deepseek1p/
    # -> DEEPSEEK_API_KEY; openai1p/ -> OPENAI_API_KEY; azure/|copilot/ -> AZURE_OPENAI_API_KEY
    # (+ENDPOINT); bedrock/ -> AWS (region+creds); moonshot/|kimi -> MOONSHOT_API_KEY; ling1p/ ->
    # LING_API_KEY(+LING_BASE_URL). Any OTHER "<vendor>/<slug>" (deepseek/, openai/, qwen/, ...) ->
    # OpenRouter -> OPENROUTER_API_KEY. Override the step-1 key gate + preflight target IN MEMORY
    # only -- config_evaluation_physics.json on disk is shared with the alibaba pipeline, untouched.
    provider_key = _provider_env_var(gen_model)  # primary key (for the banner line below)
    # Gate on EVERY env var the provider needs (Azure also needs its endpoint; Bedrock a region), not
    # just the primary key, so a partial provider config fails fast here, not at the first live call.
    _gen_required = required_env_vars(gen_model) or [provider_key]
    pipe.cfg.setdefault("api", {}).setdefault("required_env_vars", {})["step_1"] = _gen_required

    # Route the generation subprocess's author + audit/verify sub-calls to the configured model(s).
    # generate_rlvr_cases_physics.py resolves DEFAULT_MODEL / AUDIT_MODEL from these env vars at import
    # time, and the subprocess step_1_generate launches inherits this environment. (The author is ALSO
    # passed explicitly as --model; RCGS_DEFAULT_MODEL additionally covers sub-judges that default to
    # it, e.g. the coherence judge, so no call falls back to an Anthropic-only slug.)
    os.environ["RCGS_DEFAULT_MODEL"] = gen_model
    os.environ["RCGS_AUDIT_MODEL"] = audit_model

    # Generation KEY POOL (generation.providers): round-robin every generation call EVENLY across
    # the listed keys (each {model, key_env}), with per-key failover. Passed to the generation
    # SUBPROCESSES via RCGS_GEN_POOL; the dead-key state is shared across them by a run-scoped file
    # (RCGS_GEN_POOL_DEAD) so a dead key is skipped everywhere, not re-tried once per stack. A list
    # with < 2 entries disables the split (generation uses generation.model directly).
    gen_providers = gen.get("providers") or []
    gen_pool = _expand_key_pool(gen_providers)
    # The run-scoped dead-key FILE is created here (not in the export block) because it is shared by
    # every generator-side pool -- generation AND grading -- so a key dead for one is dead for both,
    # across every step_1 subprocess. Cleared at the start of each run.
    _dead_file = os.path.join(tempfile.gettempdir(),
                              f"gen_pool_dead_{project_name or 'default'}.txt")
    for _p in (_dead_file, _dead_file + ".lock"):     # start each run with a CLEAN dead-key file
        try:
            if os.path.exists(_p):
                os.remove(_p)
        except OSError:
            pass

    # Examine SUBJECT KEY POOL (examine.subject_providers): the examine analogue of the generation
    # providers pool above -- split the SUBJECT model's trials round-robin EVENLY across the listed
    # keys (each {model, key_env}), with per-key failover, so the examined model runs on 2+ keys
    # (double throughput, half the 429 pressure per key). The examine runs IN-PROCESS (not a
    # subprocess), so the pool is passed to the engine's Step1bRoutineClient via RCGS_SUBJECT_POOL
    # (JSON) and the rotation + dead-key failover live in that client, thread-safe across the trial
    # pool (no cross-process dead file needed, unlike RCGS_GEN_POOL). A key that returns an
    # auth/quota/hard-rate error is dropped and the trial retries on the next live key; when the
    # pool runs out of live keys the key error propagates and the run STOPS. A list with < 2 entries
    # disables the split (the subject then uses examine.subject_model directly). Set BEFORE the exam
    # client is built below (Step1bRoutineClient reads this env at construction).
    subj_providers = examine.get("subject_providers") or []
    subj_pool = _expand_key_pool(subj_providers)

    # GRADING KEY POOL (examine.grading_providers): the grading judge is the HIGHEST-VOLUME LLM
    # role in the run -- it grades EVERY trial of EVERY case (final-answer extraction + the
    # unit-equivalence rescue, via the engine's template_export._call_opus) -- and it had NO pool at
    # all. It reached keys through _call_llm, which pooled a call ONLY when the slug equalled the
    # GENERATION model, so it inherited generation's failover purely because grading_model and
    # generation.model happen to be the same string here; changing either silently dropped grading
    # to one unprotected key. The old fallback INHERITED judge_providers when this list was empty;
    # the judge lane is retired (§8) so there is nothing left to inherit from -- an EMPTY list now
    # means grading runs on ONE UNPROTECTED KEY, for the highest-volume role in the run. Set
    # examine.grading_providers explicitly.
    grading_providers = examine.get("grading_providers") or []
    grading_pool = [dict(e, model=exam_grading_model) for e in _expand_key_pool(grading_providers)]

    # ---- PROBE every key of every pool, THEN export ------------------------------------------
    # Nothing above published a pool: a dead key must never reach the engine, and the concurrency
    # cap has to be scaled before the worker pool starts. Stages are probed at the budget that
    # matters for each: BIG only where a blank reply is silently destructive (an over-cap
    # max_tokens comes back EMPTY, and a blank subject reply is kept as a true stump -> false 5/5
    # stumps; a blank examiner reply makes the examiner fail OPEN and wave every case through).
    # Generation / grading / judge are probed SMALL on purpose: their real per-call budgets are set
    # inside the generator and the engine's role config, so requesting a big number here would risk
    # reporting a healthy key as dead on a model whose cap we do not actually know.
    # The abort primitives are built HERE, before the probe, because _KeyCapacity's HALT path needs
    # them: a key that dies mid-run must be able to trip the abort, close the concurrency semaphore
    # and kill in-flight generation from inside a worker thread.
    stop_event = threading.Event()
    key_abort = ka.KeyAbort()         # tripped on any worker's key/auth error -> abort
    _halt_print_lock = threading.Lock()

    def _halt(reason: str) -> None:
        """Stop the ENTIRE run now (R9): a stage has no working key left.

        Deliberately different from the DRAIN path. A shrink lets work in flight finish, because the
        surviving keys still work. With zero live keys the opposite is true: every further call
        fails, so a worker that carries on writes a case dir full of auth errors and
        ``_(no response)_`` bodies -- garbage ``cleanup_unfinished`` then deletes -- after burning up
        to the 3600s step-1 timeout.

        Four layers, because Python threads cannot be killed:
          1. ``trip`` + ``stop_event`` -- no worker starts new work (checked at the top of the loop
             and at every phase boundary inside an iteration);
          2. ``close()`` the semaphore -- releases anyone PARKED waiting for a slot, who would
             otherwise never reach a ``stop_event`` check and would hang ``pool.shutdown(wait=True)``
             forever (ThreadPoolExecutor threads are non-daemon and joined at exit);
          3. tree-kill every live generation subprocess -- the long pole;
          4. the caller (``main``) gives workers a bounded grace period, then cleans up and forces
             exit.

        The honest limit: an HTTP request already in the air cannot be aborted from another thread.
        It is ABANDONED -- the worker hits a checkpoint the moment it returns and never uses the
        result -- so no further output is produced either way.
        """
        first = key_abort.trip(reason)
        stop_event.set()
        if _MODEL_SEM is not None:
            _MODEL_SEM.close()
        killed = 0
        try:
            from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (  # type: ignore
                kill_live_children,
            )
            killed = kill_live_children()
        except Exception:  # noqa: BLE001 - never let the halt path itself raise
            pass
        if first:
            with _halt_print_lock:
                print("\n" + "!" * 78)
                print(f"HALT -- {reason}")
                print(f"  no new work will start; {killed} in-flight generation subprocess(es) "
                      f"killed;")
                print("  workers abandon their current case at the next checkpoint.")
                print("!" * 78, flush=True)

    _stages = [
        _PoolStage("generation", gen_pool, probe_budget=256,
                   enabled=bool(gen_pool)),
        _PoolStage("grading judge", grading_pool, probe_budget=256,
                   enabled=exam_mode == "examine" and bool(grading_pool)),
        _PoolStage("subject", subj_pool, probe_budget=int(examine.get("subject_max_tokens",
                                                                     131072) or 131072),
                   enabled=exam_mode == "examine" and bool(subj_pool)),
    ]
    _configured_max_concurrent = max_concurrent      # kept for mid-run re-derivation (see _KeyCapacity)
    max_concurrent, _min_key_ratio = _preflight_key_pools(_stages, configured=max_concurrent)

    # Export the SURVIVORS only. A pool of >= 1 live entry is bound (see the §7.2 note above).
    gen_pool, grading_pool, subj_pool = (st.alive() for st in _stages)
    for _env, _pool in (("RCGS_GEN_POOL", gen_pool), ("RCGS_GRADING_POOL", grading_pool),
                        ("RCGS_SUBJECT_POOL", subj_pool)):
        if _pool:
            os.environ[_env] = json.dumps(_pool)
        else:
            os.environ.pop(_env, None)
    # Both retired lanes had their own pool env. openrouter.py still honours RCGS_JUDGE_POOL for
    # every non-subject role, so a stale value from a shell or .env would silently re-key work that
    # no longer exists -- pop it rather than merely stopping the export.
    os.environ.pop("RCGS_JUDGE_POOL", None)
    if gen_pool or grading_pool:
        os.environ["RCGS_GEN_POOL_DEAD"] = _dead_file
        # Also RECORD the keys the probe just benched. Removing them from the exported pool is what
        # actually routes around them, but the dead file is the channel every generation subprocess
        # and the per-case preflight consult independently -- so a key found dead at startup must
        # not have to be re-discovered (and re-charged) by each of them.
        _dead_now = sorted({k for st in _stages for k in st.dead})
        if _dead_now:
            try:
                with FileLock(_dead_file + ".lock", timeout=10):
                    with open(_dead_file, "w", encoding="utf-8") as _fh:
                        _fh.write("\n".join(_dead_now) + "\n")
            except Exception:  # noqa: BLE001 - best effort; the exported pools already exclude them
                pass
    else:
        os.environ.pop("RCGS_GEN_POOL_DEAD", None)

    _set_max_concurrent(max_concurrent)
    # Shared live-key state for the whole run. Every mid-run key death goes through
    # `capacity.bench(...)`, whose single `min_ratio == 0` test picks DRAIN (resize, nothing
    # cancelled) or HALT (stop everything). `configured` is the ORIGINAL config number, not the
    # already-scaled one, so a second key death re-derives the cap from the config rather than
    # compounding two reductions.
    capacity = _KeyCapacity(_stages, configured=_configured_max_concurrent,
                            sem=_MODEL_SEM, on_halt=_halt)

    # Examine (subject/judges/authoring) AppConfig + capped subject client. The subject is chosen
    # in the config's `examine` block: `alibaba/*` routes via ALIBABA_API_KEY, any other
    # `<provider>/<slug>` via OPENROUTER_API_KEY. set_max_concurrent bounds the examine trials.
    alibaba_cfg, author_with_llm = _build_examine_cfg(
        examine, gen_backend_cfg_path, _eng["load_config"], _eng["RoleConfig"])
    # The engine's cap is set ONCE, from the already-scaled number. Only the pipeline-side semaphore
    # is resizable mid-run: the engine's examine pressure is already bounded by its own pools (dead
    # keys benched, live keys rotated), and making a second module's global resizable would double
    # the blast radius for marginal gain.
    _eng["set_max_concurrent"](max_concurrent)
    exam_client = _eng["CappedModelClient"](_eng["Step1bRoutineClient"](alibaba_cfg))

    node_by_func, feeds_out, eq_by_id, var_by_id, dkg_envelope = _load_dkg_index(cfg_dkg_path)
    # Domain table loaded ONCE (per-domain equation lists cached on first use).
    domains_df = dkg_main(argv=["--config", cfg_dkg_path, "domains"])
    # Domain selection scope: a non-empty equation_selection.domains LIST restricts selection to
    # those domains (still weighted by equation share within the subset); an empty list -> RANDOM
    # over ALL domains (the current default). Unknown names are dropped; if none match, fail fast.
    _domains_list = [str(d).strip() for d in (eqsel.get("domains") or []) if str(d).strip()]
    _keep: list[str] = []
    if _domains_list:
        _all_domains = set(domains_df["domain"].astype(str))
        _keep = [d for d in _domains_list if d in _all_domains]
        _unknown = [d for d in _domains_list if d not in _all_domains]
        if _unknown:
            print(f"  WARNING: equation_selection.domains not found (ignored): {_unknown}")
        if not _keep:
            raise ValueError(
                f"equation_selection.domains={_domains_list} matched no known domain. "
                f"Available: {sorted(_all_domains)}"
            )
        domains_df = domains_df[domains_df["domain"].astype(str).isin(_keep)].reset_index(drop=True)
    domain_funcs_cache: dict[str, list[str]] = {}

    # ---- EDC-level seed pool (domain_tagging.level) -----------------------------------------
    # Built ONCE from the DKG index, so every draw is a list index rather than a graph scan. The
    # pool is the FULL selection scope for the run: the level lane draws its seed from it, the
    # multistep allowlist is filtered down to it, and both the chain fence and the group-mate
    # filter intersect with it. Fail fast when it (or the multistep allowlist under p == 1.0)
    # comes out empty -- an empty pool would otherwise mean every iteration skips silently.
    level_funcs: list[str] | None = None
    level_set: set[str] | None = None
    if seed_level:
        level_funcs = _build_level_pool(node_by_func, seed_level, _keep)
        if not level_funcs:
            # NB: not named `_scope` -- that is the module-level project-scoping helper this
            # function calls above, and a local of the same name would shadow it function-wide.
            _lvl_scope = f" within equation_selection.domains={_keep}" if _keep else ""
            raise ValueError(
                f"domain_tagging.level={seed_level} matched no equation{_lvl_scope}. "
                f"Level is a function of the equation's DOMAIN, and a domain is wholly PHD or "
                f"wholly GRAD -- PHD domains are: General Relativity, Cosmology, High Energy & "
                f"Particle Physics, Black Hole Thermodynamics, Topological Matter, "
                f"Magnetohydrodynamics, Plasma Physics, Soft Matter Physics, Astrophysics."
            )
        level_set = set(level_funcs)
        if multistep_seeds:
            _ms_before = len(multistep_seeds)
            multistep_seeds = [s for s in multistep_seeds if s in level_set]
            print(f"  multistep allowlist scoped to {seed_level}: "
                  f"{len(multistep_seeds)}/{_ms_before} verified seeds")
            if not multistep_seeds:
                if multistep_prob >= 1.0:
                    raise ValueError(
                        f"make_question_multistep == 1.0 with domain_tagging.level={seed_level}, "
                        f"but none of the {_ms_before} verified multistep seeds is a {seed_level} "
                        f"equation -- every iteration would skip. Lower the probability or set "
                        f"domain_tagging.level to 'all'.")
                print(f"  WARN: no verified multistep seed is {seed_level} -- multistep cases "
                      f"cannot be built at this level; every case takes the {seed_level} lane")

    print(f"General physics case generation | model(processes 0+1) = {gen_model} "
          f"| audit = {audit_model} | provider key(s) = {', '.join(_gen_required)}")
    if len(gen_pool) >= 2:
        print(f"  generation key pool ({len(gen_pool)} keys, round-robin split): "
              + ", ".join(f"{p['model']}<-{p['key_env']}" for p in gen_pool))
    print(f"Project: {project_name or '(none -> flat layout)'}")
    print(f"  stacks -> {stacks_dir}")
    print(f"  seeds  -> {seeds_dir_abs}")
    print(f"  cases  -> {pipe.factory_dir}")
    # Report the CONFIGURED number too when the pool probe scaled it down, so a run that is quietly
    # doing a fraction of the expected work says so in its own banner.
    _cap_note = (f"<= {max_concurrent} concurrent generation call(s)"
                 if max_concurrent == _configured_max_concurrent else
                 f"<= {max_concurrent} concurrent generation call(s) "
                 f"(config {_configured_max_concurrent}, scaled by key ratio {_min_key_ratio:.2f})")
    print(f"Target cases: {target_cases} | workers: {loop_max_workers} | {_cap_note}")
    print(f"Domain selection: {('list ' + str(_domains_list)) if _domains_list else 'RANDOM over all domains'}")
    if seed_level:
        print(f"EDC level: {seed_level} ONLY -- {len(level_funcs)} equations in the seed pool "
              f"(uniform draw; domain derived from the seed, no domain pre-selection)")
    else:
        print("EDC level: all (no level scoping; domain-then-equation draw)")
    print(f"Equation selection: "
          f"{'hardest' if select_hardest else 'uniform random over the ' + (seed_level + ' pool' if seed_level else 'domain')}")
    print(f"Case options: textbook_only={textbook_only} units_mix={units_mix} "
          f"| per-case probs: stressors={use_stressors_prob} diversion={use_diversion_prob} "
          f"image={use_image_prob} coord={coord_prob} frame={frame_prob}"
          f" | fact_anchors={use_fact_anchors}")
    if multistep_prob > 0.0:
        _gate = (f"{len(multistep_seeds)} verified seeds / {len(multistep_edge_allow or ())} "
                 f"verified edges" if multistep_edge_allow else "UNGATED (legacy)")
        print(f"Multistep: p={multistep_prob} per case (routed y_as_x chain, <= {multistep_cap} "
              f"equations, one sink question graded on the final value only)")
        print(f"  seed source: {_gate}; domain derived from the seed (no domain pre-selection)")
    print(f"Examine: subject={examine.get('subject_model', 'alibaba/qwen3.7-max-thinking')} "
          f"trials={exam_trials} stump_min={exam_stump_min} tol_pct={exam_tol_pct} "
          f"rephrase={'on' if exam_rephrase else 'off'} latexify={'on' if exam_latexify else 'off'} "
          f"grading={exam_grading_model} "
          f"engine={engine_orchestrator} | target_stumps={target_stumps}")
    if len(subj_pool) >= 2:
        print(f"  examine subject key pool ({len(subj_pool)} keys, round-robin split): "
              + ", ".join(f"{p['model']}<-{p['key_env']}" for p in subj_pool))
    print(f"  stumped -> {stumped_path}")
    print(f"Config: {args.config or _DEFAULT_CONFIG_PATH}")

    # ---- Shared state + coordination for the worker pool -----------------------------------
    #   * select_lock - domain/equation sampling + used_seeds set + per-domain func cache
    #                   (numpy/pandas .sample is not thread-safe).
    #   * counts_lock - the run counters.
    #   * print_lock  - flush each iteration's log as ONE block so workers don't interleave lines.
    select_lock = threading.Lock()
    counts_lock = threading.Lock()
    print_lock = threading.Lock()
    stump_thread_lock = threading.Lock()   # serialize stumped-JSON appends across worker threads
    used_seeds: set[str] = set()      # func_names already built this run (avoid duplicates)
    iter_counter = itertools.count(1)
    # "stumped" counts append CALLS; "stumped_high_water" is the largest length the unified file
    # was ever reported to have BY THE WRITER HOLDING ITS LOCK. The pair is what lets _stump_loss
    # tell "this run legitimately updated entries in place" from "entries were destroyed".
    stats = {"generated": 0, "iterations": 0, "skipped": 0, "failed": 0, "stumped": 0,
             "stumped_high_water": 0}

    # Reverse y_as_x index (down_func -> [up_funcs]) for the multistep chain builder's
    # converging-feeder pass. Derived once here; dangling func names are kept (the builder
    # membership-checks against node_by_func anyway).
    feeds_in: dict[str, list[str]] = {}
    for _f, _outs in feeds_out.items():
        for _o in _outs:
            feeds_in.setdefault(_o, []).append(_f)

    ctx = _RunCtx(
        cfg_dkg_path=cfg_dkg_path,
        select_hardest=select_hardest,
        use_llm_hardness=use_llm_hardness,
        hardness_top_k=hardness_top_k,
        gm_random=_gm_random,
        group_mates_fixed=group_mates_fixed,
        max_group_mates=max_group_mates,
        include_downstream_chain=include_downstream_chain,
        multistep_prob=multistep_prob,
        multistep_cap=multistep_cap,
        multistep_seeds=multistep_seeds,
        multistep_edge_allow=multistep_edge_allow,
        seed_level=seed_level,
        level_funcs=level_funcs,
        level_set=level_set,
        target_cases=target_cases,
        loop_max_workers=loop_max_workers,
        use_stressors_prob=use_stressors_prob,
        use_diversion_prob=use_diversion_prob,
        use_fact_anchors=use_fact_anchors,
        use_image_prob=use_image_prob,
        coord_prob=coord_prob,
        frame_prob=frame_prob,
        units_mix=units_mix,
        phys_constants_state=phys_constants_state,
        round_order_to_state=round_order_to_state,
        textbook_only=textbook_only,
        add_audits=add_audits,
        domain_tagging=domain_tagging,
        eq_by_id=eq_by_id,
        var_by_id=var_by_id,
        dkg_envelope=dkg_envelope,
        prune_dkg=prune_dkg,
        pipe=pipe,
        stacks_dir=stacks_dir,
        seeds_dir_abs=seeds_dir_abs,
        node_by_func=node_by_func,
        feeds_out=feeds_out,
        feeds_in=feeds_in,
        domains_df=domains_df,
        domain_funcs_cache=domain_funcs_cache,
        used_seeds=used_seeds,
        stats=stats,
        iter_counter=iter_counter,
        select_lock=select_lock,
        counts_lock=counts_lock,
        print_lock=print_lock,
        stop_event=stop_event,
        key_abort=key_abort,
        halt=_halt,
        capacity=capacity,
        target_stumps=target_stumps,
        stumped_path=stumped_path,
        examine_out_root=examine_out_root,
        exam_mode=exam_mode,
        exam_trials=exam_trials,
        exam_max_workers=exam_max_workers,
        exam_stump_min=exam_stump_min,
        alibaba_cfg=alibaba_cfg,
        author_with_llm=author_with_llm,
        exam_client=exam_client,
        append_stump_fn=append_stump_fn,
        examine_run_fn=examine_run_fn,
        stump_thread_lock=stump_thread_lock,
        max_unvalidated_streak=int((cfg.get("run") or {}).get("max_unvalidated_streak", 20) or 0),
        unvalidated_streak=[0],
    )

    return ctx


def _raise_fd_limit(loop_max_workers: int, max_concurrent: int) -> None:
    """Raise the soft file-descriptor limit to the inherited hard limit, and warn if that is thin.

    TWO SEPARATE THINGS SET THE FD BUDGET, and this is only one of them:

      * the HARD ceiling -- what the process is ALLOWED to reach. Only whoever launches the run can
        raise it (``LimitNOFILE=`` on a systemd unit, ``ulimit -Hn`` in a shell).
      * the SOFT limit -- what the process actually gets, typically 1024 even when the hard limit is
        a million. Nothing raises it automatically; that is what this function does.

    They are complementary: the launcher raises the ceiling, this climbs to it. Neither substitutes
    for the other, and this one can never exceed the ceiling it inherited.

    NOT a physics-vs-chemistry gap (verified 2026-08-02): ``tracer_chemistry_v1.2`` carries the same
    three shell scripts as this branch -- ``build_finance_graph.sh``, ``rebuild_artifacts.sh``,
    ``run-tests.sh`` -- and no launcher unit, and its only LimitNOFILE reference is the twin of this
    function. BOTH repos ship exactly one layer. Chemistry's ``LimitNOFILE=`` lives in a VM-side
    script that was never version-controlled, so it cannot be read, ported, or relied on from here.

    Whether physics ALSO needs a launcher is a per-machine question, and the print below answers it:
    a unit's ``LimitNOFILE=`` applies only to what THAT unit starts, so chemistry's setting does not
    carry over to a physics run launched another way -- but a ceiling raised at the user-manager
    (``user@<uid>.service``) or system (``DefaultLimitNOFILE``) level IS shared, and then this
    function alone suffices. Run physics at the target worker count and read the ``[fd]`` line: a
    large soft limit means the inherited ceiling is already high and nothing more is needed; the
    WARNING means the ceiling itself has to be raised. At the current 10 workers the need is ~84
    descriptors against a 1024 default, so this is currently near a no-op -- it matters when the
    worker count approaches the 1500 that exhausted the chemistry run, where the failures surface as
    provider errors rather than as a local resource cap.

    Never fatal: ``resource`` is POSIX-only, so the import is lazy and an ImportError just means
    Windows, where there is no equivalent ceiling to lift. Any other failure is also swallowed --
    a run must not die because it could not tune itself.
    """
    try:
        import resource                      # POSIX only; absent on Windows
    except ImportError:
        return
    try:
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        if soft < hard:
            resource.setrlimit(resource.RLIMIT_NOFILE, (hard, hard))
            soft = hard
        # ~2 descriptors per in-flight call (socket + its pipe/TLS buffer), plus the interpreter,
        # the seed/stumped file handles, and the generation subprocesses' inherited fds.
        need = 2 * min(loop_max_workers, max_concurrent) + 64
        if soft < need:
            print(f"  [fd] WARNING: soft NOFILE limit {soft} < ~{need} needed for "
                  f"{loop_max_workers} workers x {max_concurrent} concurrent calls. Raise the "
                  f"hard limit (ulimit -Hn, or LimitNOFILE= in a unit file) or lower the worker "
                  f"count -- otherwise connections will start failing as provider errors.",
                  flush=True)
        else:
            print(f"  [fd] NOFILE soft limit {soft} (need ~{need})", flush=True)
    except Exception:
        return


def main(argv: list[str] | None = None) -> int:
    """Assemble the run context (all pre-worker setup) then drive the worker pool to
    ``target_cases`` and print the run summary.

    §7.4: returns a PROCESS EXIT CODE -- 1 when the run was aborted by a key/auth error, 0
    otherwise. Previously this returned None on every path, so a run that died on a dead credential
    exited 0 and looked successful: any wrapper, cron entry or CI job could only detect the abort by
    grepping stdout for "RUN ABORTED". Note a 429 is deliberately NOT an abort (``_keyabort``
    classifies it as throttle), so only a genuine dead-key trip sets the non-zero status."""
    ctx = _predefinitions(argv)
    # Before any worker opens a socket: physics has no launcher unit, so this is the only place the
    # fd ceiling gets lifted (see _raise_fd_limit).
    _raise_fd_limit(ctx.loop_max_workers, getattr(ctx, "max_concurrent", ctx.loop_max_workers))

    overall_start = time()
    pool = ThreadPoolExecutor(max_workers=ctx.loop_max_workers)
    try:
        # all the work happens in _worker -- it is responsible for creating each case
        futures = [pool.submit(_worker, w, ctx) for w in range(ctx.loop_max_workers)]
        for fut in futures:
            fut.result()  # surface any unexpected worker-level exception
    except KeyboardInterrupt:
        print("\n!! interrupted -- signalling workers to stop after their in-flight iteration...")
        ctx.halt("KeyboardInterrupt")
    finally:
        ctx.stop_event.set()
        if _MODEL_SEM is not None:
            # Release anyone parked on a slot. Without this a waiter never reaches its stop_event
            # check and the shutdown below blocks forever: ThreadPoolExecutor threads are
            # non-daemon and joined by an atexit hook, so the PROCESS would hang too.
            _MODEL_SEM.close()
        if ctx.key_abort.is_set():
            # HALT: bounded grace, NOT wait=True. Workers stop at their next checkpoint, but a
            # request already in the air cannot be aborted from another thread -- so give them a
            # short window and then move on. The grace period is what keeps cleanup_unfinished from
            # racing a worker that is still writing a case dir.
            _grace = 15.0
            _t0 = time()
            _tick = threading.Event()          # Event.wait, not sleep: interruptible + no busy loop
            pool.shutdown(wait=False, cancel_futures=True)
            while time() - _t0 < _grace and any(not f.done() for f in futures):
                _tick.wait(0.25)
            _stuck = [f for f in futures if not f.done()]
            print("\n" + "!" * 78)
            print(f"RUN ABORTED -- key/auth error: {ctx.key_abort.reason}")
            if _stuck:
                print(f"  {len(_stuck)} worker(s) still in an un-abortable API call after "
                      f"{_grace:.0f}s -- their results are discarded.")
            print("!" * 78, flush=True)
            _halted_stuck = bool(_stuck)
        else:
            pool.shutdown(wait=True)
            _halted_stuck = False

    # ---- Run summary -----------------------------------------------------------------------
    _wall = time() - overall_start
    _wm, _ws = divmod(_wall, 60)
    print(f"\n========== DONE: {ctx.stats['stumped']} stumped / target {ctx.target_stumps} "
          f"(generated {ctx.stats['generated']} case dir(s) across {ctx.stats['iterations']} "
          f"iteration(s); {len(ctx.used_seeds)} distinct seed(s); skipped {ctx.stats['skipped']}, "
          f"failed {ctx.stats['failed']}) in {int(_wm)}m {_ws:.1f}s on "
          f"{ctx.loop_max_workers} worker(s) ==========")
    _on_disk = _count_stumped(ctx.stumped_path)
    print(f"Stumped set: {ctx.stumped_path} ({_on_disk} cases)")
    # Last line of defence. These two numbers are printed one line apart and, before 2026-08-05,
    # nothing compared them: the DONE line said 192 (append calls) while the file held 68, and the
    # set shipped as if complete. The in-loop check (_halt_on_stump_loss) should already have
    # caught this; if it did not, say so here rather than let a truncated set look finished.
    _mark = int(ctx.stats.get("stumped_high_water") or 0)
    if _on_disk < _mark:
        print(f"  !! WARNING: the unified file once held {_mark} entries but now holds "
              f"{_on_disk} -- {_mark - _on_disk} were LOST. Every stumped case is still complete "
              f"in its own dir under the factory root; rebuild the set from there before "
              f"shipping it. Do NOT treat this file as the run's yield.")
    print(f"Factory output root: {ctx.pipe.factory_dir}")

    if ctx.key_abort.is_set() and _halted_stuck:
        # Layer 4 of the HALT: a worker is still inside an API call we cannot abort. Everything that
        # matters is already done (the summary is printed, the stumped JSON is written and its lock
        # released), but ThreadPoolExecutor's atexit hook JOINS non-daemon worker threads, so a
        # normal return would hang the process until that call finally times out -- up to minutes,
        # looking exactly like a deadlock. Flush and leave.
        print("Forcing exit (workers stuck in un-abortable calls).", flush=True)
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(1)
    return 1 if ctx.key_abort.is_set() else 0


if __name__ == '__main__':
    raise SystemExit(main())
