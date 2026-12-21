"""Pick the mathematically HARDEST equation in a physics domain for the case factory.

The factory used to do ``random.choice`` over the equations in a chosen domain.
Per the data-collection directive we instead pick the *hardest* one: an equation
that takes many solution steps, is calculus-heavy (integration / differentiation),
must be evaluated exactly, and is **very hard to solve from memory WITHOUT the
underlying solver function**.

Two-stage selector (:func:`pick_hardest_equation`):

1. :func:`deterministic_hardness` — a model-free score over DKG equation-node
   fields. ``formula_kind`` dominates (a ``non_closed_form`` equation literally has
   no closed form, so it cannot be solved without running a numerical solver), then
   input arity, branch conditions, implicit-constraint / edge-case richness, graph
   centrality, and a cheap calculus-token scan of the formula string. This ranks
   ALL candidates and is the guaranteed floor.
2. An optional **claude-opus-4-8** re-rank of the top-K deterministic candidates.
   Opus returns the **five hardest, ranked**, and the selector then picks
   **uniformly at random among those five** — so the LLM path has variety too and
   never returns the same seed every run. Requires ``ANTHROPIC_API_KEY``; on any
   missing-key / call / parse failure (or if opus names fewer than two), it falls
   back to a uniform random pick among the **top-N deterministic** candidates
   (default 5). Either way the pool is the hardest few — every equation in it
   clears the hardness bar — so a repeated run surfaces a *different* but still
   hard seed instead of always the single #1.

DKG fields that are constant in the current physics snapshot (``difficulty_tier``
== 2, ``algorithm_scores`` == {}, ``d_c_score`` == 0.0, ``orbit`` == 0) carry no
signal and are deliberately ignored.
"""
from __future__ import annotations

import json
import os
import random
import re
from typing import Any

# --------------------------------------------------------------------------- #
# Deterministic hardness score (no LLM, no file reads — pure DKG-node fields)
# --------------------------------------------------------------------------- #

# A non-closed-form result must be obtained by a numerical solver (root-find /
# integrate / iterate) -> impossible from memory; branched = piecewise regime
# logic; tuple/dict = a coupled multi-output system; scalar = a plain closed form.
_FORMULA_KIND_SCORE: dict[str, float] = {
    "non_closed_form": 1.0,
    "branched": 0.8,
    "dict": 0.6,
    "tuple": 0.6,
    "scalar": 0.2,
}

# Substrings hinting at calculus / numerical depth inside the formula text. A weak
# tiebreaker on top of formula_kind (the formula field is short and sometimes only
# a reference), so it carries little weight.
_CALCULUS_TOKENS: tuple[str, ...] = (
    "integ", "deriv", "diff", "gradient", "nabla", "∫", "∂", "∇",
    "solve_ivp", "odeint", "quad", "brentq", "fsolve", "newton", "root_scalar",
    "sum(", "prod(", "Σ", "Π", "factorial", "gamma(", "erf", "bessel",
    "exp(", "log(", "sin(", "cos(", "tan(", "sqrt(", "**",
)


def _n(value: Any) -> int:
    """``len`` of a sized value, else 0 (defensive for JSON-sourced fields)."""
    try:
        return len(value) if value is not None else 0
    except TypeError:
        return 0


def _as_int(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _formula_token_complexity(formula: str) -> float:
    """Fraction (capped at 1.0) of calculus/transcendental token families present
    in the formula string."""
    if not formula:
        return 0.0
    f = formula.lower()
    hits = sum(1 for tok in _CALCULUS_TOKENS if tok in f)
    return min(1.0, hits / 6.0)


def deterministic_hardness(node: dict[str, Any]) -> float:
    """A model-free mathematical-hardness score in ``[0, 1]`` for one DKG equation
    node. Higher = harder / more solver-dependent / harder from memory.

    Components (weights sum to 1.0):

    * ``0.40`` formula_kind     — non_closed_form > branched > tuple/dict > scalar
    * ``0.16`` input arity      — number of ``input_variables`` (more coupling)
    * ``0.14`` branch logic     — number of ``branch_conditions`` (regime splits)
    * ``0.14`` constraint load  — ``implicit_constraints`` + ``edge_cases`` count
    * ``0.08`` graph centrality — ``in_degree`` + ``out_degree`` (chain depth)
    * ``0.08`` formula tokens   — calculus/transcendental tokens in ``formula``
    """
    kind = str(node.get("formula_kind") or "").strip().lower()
    fk = _FORMULA_KIND_SCORE.get(kind, 0.2)

    arity = min(1.0, _n(node.get("input_variables")) / 8.0)
    branch = min(1.0, _n(node.get("branch_conditions")) / 4.0)
    constraint = min(
        1.0,
        (_n(node.get("implicit_constraints")) + _n(node.get("edge_cases"))) / 12.0,
    )
    centrality = min(
        1.0,
        (_as_int(node.get("in_degree")) + _as_int(node.get("out_degree"))) / 8.0,
    )
    tokens = _formula_token_complexity(str(node.get("formula") or ""))

    return (
        0.40 * fk
        + 0.16 * arity
        + 0.14 * branch
        + 0.14 * constraint
        + 0.08 * centrality
        + 0.08 * tokens
    )


# --------------------------------------------------------------------------- #
# Optional opus-4.8 re-rank of the top deterministic candidates
# --------------------------------------------------------------------------- #

_LLM_MODEL = "claude-opus-4-8"  # physics trusts only Opus 4.8

_LLM_SYSTEM = (
    "You are a PhD physicist RANKING candidate equations by how MATHEMATICALLY HARD "
    "they are, for building an exam question meant to STUMP strong language models. "
    "'Hardest' means: requires many solution steps and genuine calculus (integration "
    "/ differentiation / series / special functions), must be evaluated EXACTLY, and "
    "is very hard to solve from memory WITHOUT running the underlying solver. Prefer "
    "non-closed-form / numerically-solved relations and multi-step derivations over "
    "one-line plug-in formulas. Return the FIVE hardest, ranked hardest-first, using "
    "ONLY func_names from the candidate list (fewer than five only if there are fewer "
    'candidates). Reply with ONLY a JSON object: '
    '{"func_names": ["<hardest>", "<2nd>", "<3rd>", "<4th>", "<5th>"], "reason": "<one short sentence>"}.'
)


def _candidate_block(scored: list[tuple[str, dict[str, Any], float]]) -> str:
    """A compact, LLM-readable description of each candidate equation."""
    lines: list[str] = []
    for func, node, score in scored:
        human = str(node.get("human_name") or "").strip()
        kind = str(node.get("formula_kind") or "?").strip()
        formula = " ".join(str(node.get("formula") or "").split())[:160]
        n_in = _n(node.get("input_variables"))
        desc = " ".join(str(node.get("description") or node.get("use_case") or "").split())[:200]
        lines.append(
            f"- func_name: {func}\n"
            f"  human_name: {human}\n"
            f"  formula_kind: {kind} | inputs: {n_in} | det_hardness: {score:.3f}\n"
            f"  formula: {formula}\n"
            f"  about: {desc}"
        )
    return "\n".join(lines)


def _call_opus(system: str, user: str) -> str | None:
    """Call claude-opus-4-8 via whichever in-repo client is importable. Tries the
    max-effort ``_call_llm`` (adaptive thinking) first, then the plain
    ``_get_response_from_prompt``. Returns the response text, or ``None`` on any
    import / call failure. Caller is responsible for the API-key precheck."""
    # Strategy 1: scripts/generate_rlvr_cases_physics._call_llm (max-effort thinking).
    try:
        from scripts.generate_rlvr_cases_physics import _call_llm  # type: ignore

        txt = _call_llm(
            system, user, model=_LLM_MODEL, max_tokens=64000,
            thinking_budget=4096, purpose="rank_equation_hardness",
        )
        if txt and txt.strip():
            return txt
    except Exception:  # noqa: BLE001 - fall through to the plain client
        pass

    # Strategy 2: the orchestrator's plain provider call (already on the import path).
    try:
        from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import (  # type: ignore
            _get_response_from_prompt,
        )

        resp = _get_response_from_prompt(
            _LLM_MODEL,
            [{"role": "user", "content": user}],
            system_prompt=system,
            max_tokens=64000,
            purpose="rank_equation_hardness",
        )
        return (resp or {}).get("text") or None
    except Exception:  # noqa: BLE001
        return None


def _first_json_obj(text: str) -> dict[str, Any] | None:
    """Parse the first balanced top-level ``{...}`` object in *text*, or ``None``."""
    depth = 0
    start = -1
    in_str = False
    esc = False
    for i, ch in enumerate(text):
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if in_str:
            continue
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    obj = json.loads(text[start : i + 1])
                    return obj if isinstance(obj, dict) else None
                except json.JSONDecodeError:
                    start = -1
    return None


def _parse_picks(text: str, valid: set[str]) -> list[str]:
    """Extract an ORDERED list of chosen ``func_names`` (restricted to *valid*,
    deduplicated, order preserved, hardest first) from the LLM text. ``[]`` if none."""
    if not text:
        return []
    out: list[str] = []
    seen: set[str] = set()

    def _add(name: Any) -> None:
        if isinstance(name, str) and name.strip() in valid and name.strip() not in seen:
            seen.add(name.strip())
            out.append(name.strip())

    obj = _first_json_obj(text)
    if obj is not None:
        # Preferred: a ranked list under one of these keys.
        for key in ("func_names", "functions", "winners", "ranking", "hardest", "picks", "order"):
            v = obj.get(key)
            if isinstance(v, list):
                for item in v:
                    _add(item)
        # Also accept a single-pick key (back-compat with the old prompt shape).
        for key in ("func_name", "function", "winner", "choice", "pick"):
            _add(obj.get(key))
    # Fallback: every valid func_name that appears in the text, in order of first
    # appearance (so we still recover a ranking when the JSON is malformed).
    if not out:
        positions = [
            (m.start(), func)
            for func in valid
            if (m := re.search(r"\b" + re.escape(func) + r"\b", text))
        ]
        for _, func in sorted(positions):
            _add(func)
    return out


def _llm_top(scored: list[tuple[str, dict[str, Any], float]], top_k: int) -> list[str]:
    """Ask opus-4.8 to RANK the hardest among the top-K deterministic candidates.
    Returns an ordered list of func_names (hardest first), or ``[]`` (no key / call /
    parse failure). The caller randomizes within this ranked shortlist."""
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        return []  # opus path needs Anthropic; fall back to deterministic
    cands = scored[: max(2, top_k)]
    user = (
        "Candidate equations (already pre-ranked by a deterministic hardness "
        "heuristic; RANK the five a strong model is LEAST likely to solve exactly "
        "from memory without its solver, hardest first):\n\n" + _candidate_block(cands)
    )
    text = _call_opus(_LLM_SYSTEM, user)
    if not text:
        return []
    return _parse_picks(text, {func for func, _, _ in cands})


# --------------------------------------------------------------------------- #
# Public selector
# --------------------------------------------------------------------------- #


def pick_hardest_equation(
    candidates: list[str],
    node_by_func: dict[str, dict[str, Any]],
    *,
    exclude: frozenset[str] | set[str] = frozenset(),
    use_llm: bool = True,
    top_k: int = 12,
    random_top_n: int = 5,
    rng: random.Random | None = None,
) -> tuple[str, dict[str, Any]]:
    """Choose the mathematically hardest equation among *candidates*.

    Args:
        candidates: func_names to choose among (all should be keys of
            ``node_by_func``; unknown ones score 0).
        node_by_func: func_name -> DKG equation-node dict.
        exclude: func_names already used this run; skipped so a repeated domain
            still yields a DISTINCT case. If excluding empties the pool, the full
            candidate set is reconsidered (reuse beats crashing).
        use_llm: when True and ``ANTHROPIC_API_KEY`` is set, ask opus-4.8 to RANK the
            top-K deterministic candidates and use its top-``random_top_n`` as the
            random pool; otherwise the deterministic top-``random_top_n`` is the pool.
            Either way the final pick is a uniform random choice WITHIN the pool — the
            LLM narrows/orders the shortlist, it does not collapse it to one winner.
        top_k: how many top deterministic candidates opus ranks.
        random_top_n: size of the "upper" pool sampled from (default 5). The selector
            picks UNIFORMLY AT RANDOM among the top-``random_top_n`` hardest — whether
            those come from opus's ranking or the deterministic score — instead of
            always the single hardest, so a repeated run/domain yields a different
            (but still hard) seed.
        rng: optional ``random.Random`` for reproducible sampling (tests); defaults
            to the module-global ``random``.

    Returns:
        ``(func_name, rationale)`` where ``rationale`` records the method used
        ("deterministic+random(topN)" or "llm(opus-4.8)+random(topN)"), the chosen
        score, the random pool actually sampled, and the deterministic top-5 (audit).
    """
    avail = [c for c in candidates if c not in exclude] or list(candidates)
    if not avail:
        raise ValueError("pick_hardest_equation: no candidate equations given")

    scored: list[tuple[str, dict[str, Any], float]] = sorted(
        (
            (c, node_by_func.get(c) or {}, deterministic_hardness(node_by_func.get(c) or {}))
            for c in avail
        ),
        key=lambda t: t[2],
        reverse=True,
    )

    # Build the "upper" pool of the hardest few, then pick UNIFORMLY AT RANDOM within
    # it. Every equation in the pool already clears the hardness bar, so randomizing
    # keeps cases hard while making a repeated run/domain surface a DIFFERENT seed
    # instead of always the single #1 (with ``exclude`` this yields distinct cases).
    # The pool defaults to the top-N by deterministic score; when opus is available it
    # RE-RANKS the candidates and its own top-N becomes the pool -- so the randomness
    # survives the LLM path too (top-N "even for the llm"), it does not collapse back
    # to one deterministic winner.
    n_pool = max(1, min(random_top_n, len(scored)))
    _rng = rng or random
    pool = [c for c, _, _ in scored[:n_pool]]
    method = f"deterministic+random(top{len(pool)})"

    if use_llm and len(scored) > 1:
        ranked = _llm_top(scored, top_k)
        if len(ranked) >= 2:
            pool = ranked[:n_pool]
            method = f"llm(opus-4.8)+random(top{len(pool)})"

    chosen = _rng.choice(pool)

    chosen_score = next((s for c, _, s in scored if c == chosen), 0.0)
    rationale: dict[str, Any] = {
        "method": method,
        "chosen": chosen,
        "chosen_score": round(chosen_score, 3),
        "n_candidates": len(avail),
        "random_pool": list(pool),
        "deterministic_top": [(c, round(s, 3)) for c, _, s in scored[: min(5, len(scored))]],
    }
    return chosen, rationale
