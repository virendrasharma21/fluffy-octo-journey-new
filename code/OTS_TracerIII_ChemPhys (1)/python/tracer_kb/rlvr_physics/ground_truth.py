"""Ground truth computation via topological equation execution.

Alias mapping: when equation A produces output for variable X, only
downstream param_keys whose variable_id matches X receive the value.
This prevents degenerate chains where a ratio overwrites unrelated
inputs (e.g., CET1 ratio overwriting both jurisdiction_buffer_rate
and rwa in a downstream equation).
"""

from __future__ import annotations

import math
import os
import re
import time
from typing import Any

from .executor import DKGExecutor
from .physics_eval_bridge import PhysicsExecutor, build_gt_value, pick_terminal_path
from .conditioning import (check_conditioning, check_insensitivity,
                           probe_amplifications)
from .regime_evidence import regime_evidence
from .regime_gate import (check_regime, check_output_regime, check_scale_plausibility,
                          check_gt_integrity, check_residual_is_structural_zero,
                          check_cancellation_vs_intermediates, check_input_domain_bands,
                          check_output_plausibility, eval_preconditions,
                          unevaluable_hard_predicates)
from .snap_zero import REDRAW_KINDS, drain_events
from .types import GroundTruth, InputSet, SliceBundle, StepResult

__all__ = ["compute_ground_truth", "routed_links", "band_shadow_log"]

# Shadow-mode record of declared-input_domain violations seen this process. Read it after a
# batch to size the reject rate BEFORE flipping PHYSICS_ENFORCE_INPUT_DOMAIN=1.
_BAND_SHADOW_LOG: list[dict[str, Any]] = []


def band_shadow_log(reset: bool = False) -> list[dict[str, Any]]:
    """Shadow-mode input_domain violations recorded so far (optionally clearing them)."""
    out = list(_BAND_SHADOW_LOG)
    if reset:
        _BAND_SHADOW_LOG.clear()
    return out


def _kind_of(graph: object, var_id: str) -> str | None:
    if not var_id:
        return None
    try:
        return graph.node_data(var_id).get("economic_type")  # type: ignore[attr-defined]
    except Exception:
        return None


def _anchor_output_leak(inputs: InputSet, gv) -> list[str]:
    """Fact-anchored inputs whose value IS one of this step's outputs.

    A fact anchor must be STATED in the prompt (it is a case-specific number, and naming
    the material is the whole point). If it also equals a GT output, the case becomes
    unsatisfiable: stating the value leaks the answer, and withholding it makes the case
    unanswerable -- no prose can satisfy both. This is not hypothetical: the lattice-constant
    table anchors ``d_spacing_cubic``'s ``a``, and with Miller indices (1,0,0) that equation
    returns d = a exactly.

    Detected on the value AND on unit-family equivalence -- an anchored 5.43 angstrom
    against a GT output of 5.43e-10 m is the same leak, so a pure power-of-ten ratio counts.
    Returning a violation redraws the inputs, which resolves it by moving the indices (or the
    table key) off the coincidence.
    """
    out: list[str] = []
    if not inputs.provenance:
        return out
    leaves = [(c.path, c.value) for c in getattr(gv, "components", ())
              if isinstance(c.value, (int, float)) and not isinstance(c.value, bool)]
    for pk, prov in inputs.provenance.items():
        v = inputs.values.get(pk)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or v == 0:
            continue
        av = abs(float(v))
        for path, lv in leaves:
            alv = abs(float(lv))
            if alv == 0:
                continue
            ratio = alv / av
            try:
                decades = math.log10(ratio)
            except ValueError:
                continue
            if abs(decades - round(decades)) <= 1e-9 and abs(round(decades)) <= 12:
                out.append(
                    f"anchored input {pk} (= {v!r}, {prov.get('source_function')}"
                    f"[{prov.get('key')}]) equals GT output"
                    f"{' ' + path if path else ''} (= {lv!r}) up to a factor "
                    f"1e{round(decades)} -- the prompt must state this input but must not "
                    f"state the answer")
    return out


def _norm_route_unit(u: str | None) -> str | None:
    """Normalize a unit for route comparison. ``None`` stays None (UNKNOWN -- never treated
    as a dimensionless claim); a declared dimensionless alias becomes ``""``."""
    if u is None:
        return None
    s = str(u).strip()
    if s.lower() in {"", "1", "-", "dimensionless", "unitless", "none", "n/a", "ratio"}:
        return ""
    return " ".join(sorted(s.replace("*", " ").replace("·", " ").split()))


# Parameter names that denote a NON-SCALAR argument (an array, a field, a matrix, a callable,
# a coordinate tuple) in this corpus's naming conventions. A single routed component is one
# number, so binding it to one of these is a type error, not a physics judgment -- refused
# deterministically so it never reaches (and never wastes) the semantic gate. A heuristic by
# necessity: arity is not recorded in the DKG. It only ever REFUSES a route, so a miss costs
# an opportunity, never a wrong GT.
_NONSCALAR_PARAM_RE = re.compile(
    r"(?:^|_)(?:array|arr|vec|vector|vectors|matrix|mat|field|func|fn|callable|grid|mesh|"
    r"series|samples|list|point|points|coords|tensor)(?:$|_)", re.IGNORECASE)


def _is_nonscalar_param_name(pk: str) -> bool:
    return bool(_NONSCALAR_PARAM_RE.search(str(pk or "")))


def _component_routes(graph: object, up_data: dict, ivs: list) -> list[tuple[str, str]]:
    """Candidate ``(component_path, param_key)`` routes out of a MULTI-OUTPUT upstream.

    A multi-output equation cannot feed a scalar parameter wholesale, but ONE of its
    components can. Its ``output_variable`` is a single composite node, so neither arm of
    the whole-output rule applies per component: the exact-variable-id arm can only ever
    match the composite (routing the whole container), and the quantity-kind arm is defined
    over PARAMS alone, which stops identifying a unique route once several components share
    a kind.

    So the unambiguity contract is extended to ``(component, param)`` PAIRS: a component
    routes only when exactly ONE pair matches across the whole downstream signature, on
    BOTH quantity-kind and unit. A component with no stamped unit metadata never routes --
    "unit unknown" is not a licence to guess, and the alternative (falling back to
    variable-id identity) does not exist per component.
    """
    ru = up_data.get("return_units")
    if not isinstance(ru, dict):
        return []
    pairs: list[tuple[str, str]] = []
    for path, info in ru.items():
        if not isinstance(info, dict):
            continue                       # declared unit-less / unknown -> never routes
        c_kind = str(info.get("quantity_kind") or "")
        c_unit = _norm_route_unit(info.get("unit"))
        if not c_kind or c_unit is None:
            continue
        for iv in ivs:
            pk = iv.get("param_key", "")
            if not pk or _is_nonscalar_param_name(pk):
                continue
            v_id = iv.get("variable_id", "")
            if _kind_of(graph, v_id) != c_kind:
                continue
            try:
                p_unit = _norm_route_unit((graph.node_data(v_id) or {}).get("unit"))  # type: ignore[attr-defined]
            except KeyError:
                p_unit = None
            if p_unit is None or p_unit != c_unit:
                continue
            pairs.append((str(path), pk))
    return pairs if len(pairs) == 1 else []


def routed_links(graph: object, order) -> dict[str, list[tuple[str, str, str]]]:
    """Genuine data-flow routes for a topo-ordered slice (plan2 CR-6 / C5-2).

    Returns ``downstream_eq_id -> [(source_eq_id, param_key, component_path)]``, where
    ``component_path`` is ``""`` for the ordinary case of routing an equation's whole scalar
    output and a leaf path (``"energy_dissipated"``, ``"[1]"``) when only ONE COMPONENT of a
    multi-output upstream is routed.

    An upstream output is routed to a downstream input ONLY on an exact variable-id match,
    or an UNAMBIGUOUS quantity-kind match (exactly one same-kind downstream input) within a
    ``feeds_out_to`` consumer. ``feeds_out_to`` stores func-names, resolved to node_ids here.
    Ambiguous or spurious links (e.g. a wavelength output into a structure-factor that has no
    length input) are skipped, so a physically-unrelated value is never injected downstream.
    """
    order_list = list(order)
    order_set = set(order_list)
    fn2id: dict[str, str] = {}
    for eid in order_list:
        fn = graph.node_data(eid).get("func_name")  # type: ignore[attr-defined]
        if fn:
            fn2id[fn] = eid
    links: dict[str, list[tuple[str, str, str]]] = {}
    for up in order_list:
        up_data = graph.node_data(up)  # type: ignore[attr-defined]
        out_var = (up_data.get("output_variable") or {}).get("variable_id", "")
        if not out_var:
            continue
        out_kind = _kind_of(graph, out_var)
        multi = bool(up_data.get("multi_output"))
        for ds in up_data.get("feeds_out_to", []) or []:
            ds_id = ds if ds in order_set else fn2id.get(ds)
            if not ds_id or ds_id not in order_set:
                continue
            ivs = graph.node_data(ds_id).get("input_variables", []) or []  # type: ignore[attr-defined]
            if multi:
                # Only a single named component may cross the edge; the composite container
                # itself is never injected into a scalar parameter.
                for comp, pk in _component_routes(graph, up_data, ivs):
                    links.setdefault(ds_id, []).append((up, pk, comp))
                continue
            exact = [iv.get("param_key", "") for iv in ivs
                     if iv.get("param_key") and iv.get("variable_id") == out_var]
            if exact:
                for pk in exact:
                    links.setdefault(ds_id, []).append((up, pk, ""))
            elif out_kind:
                kind_pks = [iv.get("param_key", "") for iv in ivs
                            if iv.get("param_key")
                            and _kind_of(graph, iv.get("variable_id", "")) == out_kind]
                if len(kind_pks) == 1:
                    links.setdefault(ds_id, []).append((up, kind_pks[0], ""))
    return links


def compute_ground_truth(
    slice_bundle: SliceBundle,
    inputs: InputSet,
    graph: object,
    engine: DKGExecutor | None = None,
) -> GroundTruth:
    if engine is None:
        engine = DKGExecutor()

    order = graph.topological_order(list(slice_bundle.eq_ids))

    working: dict[str, float | list[float]] = dict(inputs.values)
    steps: list[StepResult] = []

    # Genuine data-flow routes (CR-6 / C5-2): upstream output -> downstream input on an
    # exact variable-id or unambiguous quantity-kind match within a feeds_out_to consumer.
    # (routed_links resolves feeds_out_to func-names to node_ids — the same node-id vs
    # func-name mismatch that dropped all FEEDS_INTO edges, C5-1.)
    routes = routed_links(graph, order)        # downstream_eq -> [(source_eq, pk, comp)]
    # source_eq -> [(pk, component_path)] to set when it runs ("" = the whole scalar output)
    src_to_targets: dict[str, list[tuple[str, str]]] = {}
    for _ds, _pairs in routes.items():
        for _src, _pk, _comp in _pairs:
            src_to_targets.setdefault(_src, []).append((_pk, _comp))

    for eq_id in order:
        eq_data = graph.node_data(eq_id)
        func_name = eq_data.get("func_name", eq_id)

        # A LOOKUP TABLE is tabulated reference data, not a computation: zero inputs and a
        # dict of literal constants (debye_temp_common -> {'Cu': 343, ...}). Its value can
        # only ever BE the answer, so a case built on it asks the model to recall a
        # constant -- the value-is-answer reject, which no prompt can repair (stating the
        # number leaks the answer; withholding it makes the case unanswerable). It is also
        # unroutable as a chain member. Refused here, at the single point every lane passes
        # through, rather than left to be caught downstream: since a multi-output step is
        # now legitimately askable via its terminal component, nothing further down would
        # recognise this dict as recall-only.
        # Its legitimate use is the opposite direction -- supplying a REAL tabulated value
        # as a fabricated input (see the curated `anchor_map` stamped on these nodes).
        if eq_data.get("lookup_table"):
            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used={}, output=None,
                status="failed",
                error="lookup table (tabulated constants): not askable -- its output IS "
                      "the answer (value-is-answer reject) and it cannot route into a "
                      "scalar param; usable only as a fabrication-time fact anchor",
                tolerance=1e-6,
            ))
            continue

        eq_inputs: dict[str, Any] = {}
        missing: list[str] = []
        for iv in eq_data.get("input_variables", []):
            pk = iv.get("param_key", "")
            if not pk:
                continue
            if pk in working:
                eq_inputs[pk] = working[pk]
            else:
                missing.append(pk)

        if missing:
            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs, output=None,
                status="skipped", error=f"missing inputs: {missing}",
                tolerance=1e-6,
            ))
            continue

        # Physical-regime + hard-precondition gate (plan2 CR-1/CR-1b, FIX-R3):
        # never enshrine wrong-regime / out-of-domain GT (CLAUDE.md invariant 1).
        qkinds: dict[str, str] = {}
        dkg_units: dict[str, str] = {}
        for iv in eq_data.get("input_variables", []):
            pk = iv.get("param_key", "")
            if not pk:
                continue
            et = iv.get("economic_type")
            u = inputs.units.get(pk) or iv.get("unit")  # value's recorded unit wins (units travel with values)
            if (not et or not u) and iv.get("variable_id"):
                try:
                    vn = graph.node_data(iv["variable_id"])
                    et = et or vn.get("economic_type")
                    u = u or vn.get("unit")
                except Exception:
                    pass
            if et:
                qkinds[pk] = et
            if u:
                dkg_units[pk] = u
        # Declared input_domain bands. ENFORCED by default since stump-audit-4: the shadow-only
        # default let a lapse of 5.17e5 (declared max 2.0), n = 54 (declared max 30) and a
        # non-half-integer j reach production ground truth. Set PHYSICS_ENFORCE_INPUT_DOMAIN=0
        # to fall back to shadow mode while triaging the reject rate on a batch.
        band_viol = check_input_domain_bands(eq_data, eq_inputs)
        band_enforced = os.environ.get("PHYSICS_ENFORCE_INPUT_DOMAIN", "1") != "0"
        if band_viol:
            _BAND_SHADOW_LOG.append({"func_name": func_name, "violations": list(band_viol),
                                     "enforced": band_enforced})
            tag = "band-reject" if band_enforced else "band-shadow"
            print(f"    [{tag}] {func_name}: " + "; ".join(band_viol[:2]))
        gate_viol = check_regime(func_name, eq_inputs, qkinds) + eval_preconditions(eq_data, eq_inputs)
        if band_viol and band_enforced:
            gate_viol = gate_viol + ["input_domain band: " + "; ".join(band_viol)]
        # FIX-4: a hard precondition that can NEVER be evaluated (AST-rejected / unparseable)
        # is an unverifiable equation, not a passing one. It used to be swallowed by
        # eval_predicates' conservative skip, which is how photonics_metamaterial_neg_index
        # shipped 5 cases with eps,mu > 0 -- the exact opposite of what a negative-index
        # metamaterial is -- while its own precondition sat there, correct and never run.
        # Widening the AST whitelist took this from 48 predicates / 38 equations down to 2,
        # so this now rejects almost nothing; it exists to keep the number at 2.
        gate_viol = gate_viol + unevaluable_hard_predicates(eq_data)
        if gate_viol:
            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs, output=None,
                status="failed", error="regime/precondition: " + "; ".join(gate_viol),
                tolerance=1e-6,
            ))
            continue

        try:
            fn = engine.compile_equation(eq_data)
            drain_events()  # discard stale snap events from fabricator/feasibility corpus calls
            _t_gt = time.perf_counter()
            if isinstance(engine, PhysicsExecutor):
                result, raw_intermediates = engine.execute_with_intermediates(
                    fn, eq_inputs, dkg_units=dkg_units)
            else:
                result, raw_intermediates = engine.execute_with_intermediates(fn, eq_inputs)
            _gt_seconds = time.perf_counter() - _t_gt
            snap_events = drain_events()
            gv = build_gt_value(result, unit=eq_data.get("return_unit"),
                                unit_map=eq_data.get("return_units"))

            if not gv.finite:
                # NaN/Inf must never be enshrined as GT (plan2 PHYS-04 / physics-missed)
                steps.append(StepResult(
                    equation_id=eq_id, func_name=func_name,
                    inputs_used=eq_inputs, output=result, output_gt=gv,
                    status="failed", error="non-finite GT output (NaN/Inf)",
                    tolerance=1e-6,
                ))
                continue

            # FINITE but physically-impossible GT must never be enshrined and graded: a running
            # coupling past the Landau pole (alpha ~ 1e11 / negative) or an absurd Lambda_QCD.
            # Tagged 'regime/precondition' so the pipeline's _redrawable re-draws inputs (or, if
            # unfixable, drops the step) -- same path as the input-side regime gate above.
            # FIX-2: plus the DECLARATIVE arm, keyed on the corpus's own return_unit and
            # documented :return: range instead of a curated func-name set. The curated arm
            # covered 1 of the audit's 24 root-cause functions; this one covers the corpus.
            out_viol = check_output_regime(func_name, result) + \
                check_output_plausibility(func_name, result)
            if out_viol:
                steps.append(StepResult(
                    equation_id=eq_id, func_name=func_name,
                    inputs_used=eq_inputs, output=result, output_gt=gv,
                    status="failed", error="regime/precondition (output): " + "; ".join(out_viol),
                    tolerance=1e-6,
                ))
                continue

            # Characteristic-scale plausibility (homonym-binding guard, case_518): an input/output
            # in-range for a same-named variable from a DIFFERENT domain (a lattice constant `a`
            # wired to a tokamak minor radius) yields a physically-absurd GT (~1e9 off). Reject so
            # the pipeline re-draws inputs or drops the step -- never enshrine wrong-scale GT.
            _ov = eq_data.get("output_variable")
            _orange = _ov.get("valid_range") if isinstance(_ov, dict) else None
            plaus_viol = check_scale_plausibility(func_name, eq_inputs, result, _orange)
            if plaus_viol:
                steps.append(StepResult(
                    equation_id=eq_id, func_name=func_name,
                    inputs_used=eq_inputs, output=result, output_gt=gv,
                    status="failed", error="regime/precondition (plausibility): " + "; ".join(plaus_viol),
                    tolerance=1e-6,
                ))
                continue

            # GT-integrity: catastrophic-cancellation round-off (case_230). A formula that subtracts
            # a large constant (`… - 2*pi`) and lands at that constant's float64 floor is round-off
            # noise, not physics -- non-reproducible by honest arithmetic, so the prose lane would be
            # forced to confabulate a "bridge" onto it (the hallucination). Drop it BEFORE prose,
            # never enshrining a numerically-meaningless GT (CLAUDE.md invariant 1).
            _f = eq_data.get("formula") or eq_data.get("formal_definition") or ""
            integ_viol = check_gt_integrity(func_name, _f, result)
            # A residual that is ANALYTICALLY zero and shipped as machine epsilon is the same
            # class of defect (case_1708: the Cayley transform of a real skew-symmetric K is
            # exactly orthogonal, so the unitarity residual is 0 and 4.44e-16 is pure noise).
            integ_viol += check_residual_is_structural_zero(func_name, _f, result)
            # Same defect class, but measured against the function's OWN working scale instead
            # of a constant named in the formula string -- which is the only way to see it when
            # the cancellation happens INSIDE a solver (case_1024's ODE, case_1565's quadrature:
            # both shipped a few ulp of 2*pi as the graded answer).
            integ_viol += check_cancellation_vs_intermediates(
                func_name, result, raw_intermediates)
            # Disease B (R8 enforcement): is the answer DETERMINED by inputs as they can be
            # printed? Amplification is measured on the SAME engine call the GT used, and only
            # for a plain scalar output -- a multi-output/dict result has no single relative
            # scale to amplify. Probing costs one extra evaluation per input.
            if isinstance(result, (int, float)) and not isinstance(result, bool):
                def _recall(trial_inputs, _fn=fn, _u=dkg_units):
                    if isinstance(engine, PhysicsExecutor):
                        return engine.execute_with_intermediates(_fn, trial_inputs, dkg_units=_u)[0]
                    return engine.execute_with_intermediates(_fn, trial_inputs)[0]
                # ONE probing pass feeds BOTH verdicts, so the extra cost stays at one
                # evaluation per input: amplification too HIGH is ill-conditioning (the
                # printed input cannot pin the answer), too LOW is degeneracy (no input
                # moves the answer at all -- the C41 gate).
                _amps = probe_amplifications(_recall, eq_inputs, result,
                                             base_seconds=_gt_seconds)
                integ_viol += check_conditioning(func_name, _recall, eq_inputs, result,
                                                 base_seconds=_gt_seconds, amps=_amps)
                integ_viol += check_insensitivity(func_name, eq_inputs, result, _amps)
            if integ_viol:
                steps.append(StepResult(
                    equation_id=eq_id, func_name=func_name,
                    inputs_used=eq_inputs, output=result, output_gt=gv,
                    status="failed", error="gt_integrity: " + "; ".join(integ_viol),
                    tolerance=1e-6,
                ))
                continue

            # Class-A float-noise gates (case_64; see snap_zero.py). FENCED to closed-form
            # steps: a quad/ODE integrand legitimately SAMPLES near zeros and poles, and its
            # error scale is solver tolerance, not ulp -- that lane stays safe_quad's.
            _fk = str(eq_data.get("formula_kind") or "")
            if _fk in ("scalar", "branched"):
                # (a) quarantine flags: gray-zone (cancellation-built argument), pole
                #     proximity, below-floor-above-cap, beyond-reduction. The value cannot
                #     be trusted OR safely snapped -> fail the step with the redraw tag so
                #     the fabricator resamples the inputs off the special point.
                _flags = [e for e in snap_events if e.get("kind") in REDRAW_KINDS]
                if _flags:
                    _summ = "; ".join(
                        f"{e['func']}(x={e['arg']:.6g})={e['value']:.4g} [{e['kind']}]"
                        for e in _flags[:4])
                    print(f"    [snap-zero] {func_name}: quarantined -- {_summ}")
                    steps.append(StepResult(
                        equation_id=eq_id, func_name=func_name,
                        inputs_used=eq_inputs, output=result, output_gt=gv,
                        status="failed",
                        error="regime/precondition (float-noise quarantine): " + _summ,
                        tolerance=1e-6,
                    ))
                    continue
                # (b) exact-zero GT is ungradable under relative-error grading (a correct
                #     answer of 0 scores 100% error) -- whether the solver returned it
                #     natively or a snap canonicalized rounding residue to it. Redraw.
                if isinstance(result, (int, float)) and not isinstance(result, bool) \
                        and float(result) == 0.0:
                    _snaps = [e for e in snap_events if e.get("kind") == "snapped_zero"]
                    _note = (" (snapped from float residue "
                             + ", ".join(f"{e['func']}->{e['value']:.3g}" for e in _snaps[:3])
                             + ")") if _snaps else ""
                    print(f"    [snap-zero] {func_name}: exact-zero GT{_note} -> redraw")
                    steps.append(StepResult(
                        equation_id=eq_id, func_name=func_name,
                        inputs_used=eq_inputs, output=0.0, output_gt=gv,
                        status="failed",
                        error="regime/precondition (exact-zero GT): the asked quantity is 0 "
                              "by construction" + _note + " -- ungradable under "
                              "relative-error grading",
                        tolerance=1e-6,
                    ))
                    continue

            # The GRADED leaf of a MULTI-OUTPUT step needs the same protection a scalar
            # answer gets, and no gate above reaches it: check_output_regime,
            # check_scale_plausibility and check_gt_integrity all take a scalar `result`
            # and no-op on a dict/tuple, while the Class-A fence just above is restricted
            # to closed-form kinds -- yet over half of the multi-output equations are
            # non_closed_form/branched. Concretely, rolling_with_slipping in the no-slip
            # regime returns energy_dissipated == 0.0 EXACTLY: an answer that scores 100%
            # relative error however right the solver is, which would otherwise ship
            # ungradable. Keyed on the RESULT SHAPE, deliberately, not on formula_kind.
            if len(gv.components) > 1:
                _tpath = pick_terminal_path(
                    [(c.path, c.value) for c in gv.components], gv.kind)
                if _tpath is None:
                    # Structural, not a bad draw (e.g. an all-bool dict): no redraw tag,
                    # so the pipeline drops the step instead of burning its budget.
                    steps.append(StepResult(
                        equation_id=eq_id, func_name=func_name,
                        inputs_used=eq_inputs, output=result, output_gt=gv,
                        status="failed",
                        error="unaskable multi-output GT: no numeric component to grade "
                              f"(components: {[c.path for c in gv.components]})",
                        tolerance=1e-6,
                    ))
                    continue
                _tval = next((c.value for c in gv.components if c.path == _tpath), None)
                if isinstance(_tval, (int, float)) and not isinstance(_tval, bool) \
                        and float(_tval) == 0.0:
                    print(f"    [multi-output] {func_name}: terminal component "
                          f"{_tpath!r} is exactly 0 -> redraw")
                    steps.append(StepResult(
                        equation_id=eq_id, func_name=func_name,
                        inputs_used=eq_inputs, output=result, output_gt=gv,
                        status="failed",
                        error="regime/precondition (exact-zero GT): the graded component "
                              f"{_tpath!r} is 0 by construction -- ungradable under "
                              "relative-error grading",
                        tolerance=1e-6,
                    ))
                    continue

            leak_viol = _anchor_output_leak(inputs, gv)
            if leak_viol:
                steps.append(StepResult(
                    equation_id=eq_id, func_name=func_name,
                    inputs_used=eq_inputs, output=result, output_gt=gv,
                    status="failed",
                    error="regime/precondition (anchor leaks the answer): "
                          + "; ".join(leak_viol),
                    tolerance=1e-6,
                ))
                continue

            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs,
                # the unit each input value is in travels with the value to disk (C2-5)
                input_units={k: dkg_units[k] for k in eq_inputs if k in dkg_units},
                output=result, output_gt=gv,
                # dict GT is already flattened into gt_ components; suppress the
                # duplicate int_ intermediates so each scalar is graded once (C7-2)
                intermediates=(None if gv.kind == "dict" else (raw_intermediates or None)),
                solve_method=eq_data.get("formula_kind"),
                solve_frame=eq_data.get("solve_frame"),
                report_frame=eq_data.get("report_frame"),
                # Observations frozen with the GT for the C39 regime judge (never verdicts,
                # never graded): which branch of a piecewise function ran, and the
                # dimensionless regime numbers this step's own inputs determine.
                fired_branch=(engine.last_fired_branch()
                              if hasattr(engine, "last_fired_branch") else None),
                regime_evidence=regime_evidence(eq_inputs, qkinds),
                status="ok", error=None, tolerance=1e-6,
            ))

            # Propagate ONLY scalar values, ONLY along genuine routes (CR-6 / C5-2). The
            # fuzzy slug/func_name aliasing that produced 4/2044 accidental chains is gone.
            # A multi-output result is never injected wholesale into a scalar param; instead
            # the route names ONE component and that leaf's value crosses the edge. The
            # real-scalar check is applied to the value that ACTUALLY travels (the leaf),
            # after extraction, so a bool/str component can never be routed either.
            for pk, comp in src_to_targets.get(eq_id, []):
                if comp:
                    sent = next((c.value for c in gv.components if c.path == comp), None)
                else:
                    sent = result
                if isinstance(sent, (int, float)) and not isinstance(sent, bool):
                    working[pk] = float(sent)

        except Exception as exc:
            steps.append(StepResult(
                equation_id=eq_id, func_name=func_name,
                inputs_used=eq_inputs, output=None,
                status="failed", error=str(exc), tolerance=1e-6,
            ))

    return GroundTruth(steps=tuple(steps), execution_order=tuple(order))
