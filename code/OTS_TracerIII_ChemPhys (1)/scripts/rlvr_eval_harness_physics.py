#!/usr/bin/env python3
"""RLVR physics evaluation harness (step 2) — LLM per-item scorer.

Mirrors the finance harness: EVERY rubric item is verified by an LLM, never by regex or
"closest number anywhere" matching. Two passes:

  Pass 1 (numeric items: formula / extraction / chart_extraction / figure_extraction with a
    numeric expected): ONE LLM call per item finds the model's COMPUTED value for THAT
    specific equation/quantity -- context-bound, not the nearest number in the response --
    and CONVERTS it to the expected unit (eV<->J, Angstrom/nm<->m, km/s<->m/s, bar<->Pa, ...).
    The harness then computes PASS/FAIL from the scale-aware tolerance (the LLM extracts;
    the formula decides), so a correct answer in the question's units scores correct.
  Pass 2 (boolean / enum / llm_judge / categorical): a batched LLM judge decides whether the
    physics solution satisfies each yes/no criterion (method / claim / value / declaration).

Needs ANTHROPIC_API_KEY (claude-opus-4-8). Without it every item is SKIP (handoff) and the
report is still written so step_3_assemble does not crash.

Output (summary.n_pass/n_fail/n_total + results[] with verdict/pass) is consumed by step 3.

Usage:
    python scripts/rlvr_eval_harness_physics.py --case-dir <dir> --response <file> \\
        --output-report report.json --output-markdown report.md --judge-model claude-opus-4-8
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

import httpx

# Per-run LLM token accounting -> shared module; step-2 judge/formula calls APPEND to the
# same <case>/token_usage.json the generator (step 1) and orchestrator (step 1b/3) write.
try:
    from python.tracer_kb.rlvr_physics import token_usage as _tok
except Exception:  # noqa: BLE001
    try:
        from tracer_kb.rlvr_physics import token_usage as _tok
    except Exception:  # noqa: BLE001
        import sys as _sys
        _root = Path(__file__).resolve().parents[1]
        for _p in (str(_root), str(_root / "python")):
            if _p not in _sys.path:
                _sys.path.insert(0, _p)
        try:
            from python.tracer_kb.rlvr_physics import token_usage as _tok
        except Exception:  # noqa: BLE001
            _tok = None

DEFAULT_JUDGE_MODEL = "claude-opus-4-8"   # physics trusts only opus 4.8
TIMEOUT = 180.0
JUDGE_BATCH = 12


# ---------------------------------------------------------------------------
# LLM client + robust JSON parse
# ---------------------------------------------------------------------------

def _parse_llm_json(raw: str) -> dict:
    t = re.sub(r"^```(?:json)?\s*", "", (raw or "").strip())
    t = re.sub(r"\s*```\s*$", "", t).strip()
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        pass
    depth = 0
    instr = False
    esc = False
    start = -1
    for i, c in enumerate(t):
        if esc:
            esc = False
            continue
        if c == "\\" and instr:
            esc = True
            continue
        if c == '"':
            instr = not instr
            continue
        if instr:
            continue
        if c == "{":
            if depth == 0:
                start = i
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0 and start >= 0:
                try:
                    return json.loads(t[start:i + 1])
                except json.JSONDecodeError:
                    start = -1
    raise ValueError("no JSON object in LLM response")


def _call_llm(system: str, user: str, model: str, max_tokens: int = 64000, purpose: str = "") -> str:
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    with httpx.Client(timeout=TIMEOUT) as client:
        resp = client.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json={"model": model, "max_tokens": max_tokens,
                  "system": system, "messages": [{"role": "user", "content": user}]},
        )
    data = resp.json()
    if isinstance(data, dict) and data.get("error"):
        raise RuntimeError(f"LLM error: {data['error']}")
    if _tok:
        _tok.record_anthropic(purpose, model, data)
    for b in data.get("content", []):
        if isinstance(b, dict) and b.get("type") == "text":
            return b["text"]
    return data["content"][0].get("text", "")


# ---------------------------------------------------------------------------
# Scoring helpers
# ---------------------------------------------------------------------------

def _scale_ok(model_v: float, expected: float, tol_rel: float, tol_abs: float):
    """Scale-aware tolerance; never divides by zero (guards zero-valued GT)."""
    abs_err = abs(model_v - expected)
    if expected == 0.0:
        # Zero-valued GT (equilibrium force, CM-frame momentum, t=0 displacement):
        # absolute-only. tol_abs carries the physical floor set at rubric-compile
        # time; fall back to a tiny epsilon when none was provided.
        floor = tol_abs if tol_abs > 0 else 1e-12
        return (abs_err <= floor), (abs_err / floor * 100.0 if floor else 0.0), abs_err
    denom = abs(expected)  # scale-relative to the true magnitude, never a flat floor
    rel_err = abs_err / denom
    ok = (rel_err <= tol_rel) or (tol_abs > 0 and abs_err <= tol_abs)
    return ok, rel_err * 100.0, abs_err


def _result(item: dict, **kw) -> dict:
    """Build a result row with the full schema step_3_assemble reads (verdict + pass)."""
    res = {
        "item_id": item.get("item_id", ""),
        "check_type": item.get("check_type", ""),
        "equation_id": item.get("equation_id"),
        "expected": item.get("expected"),
        "model_value": None,
        "relative_error_pct": None,
        "absolute_error": None,
        "d_c_weight": item.get("d_c_weight", 1.0),
        "categories": item.get("categories", []),
        "visibility": item.get("visibility", "stated"),
        "result": "SKIP",
        "explanation": "",
    }
    res.update(kw)
    res["verdict"] = res["result"]
    res["pass"] = res["result"] == "PASS"
    return res


_NUMERIC_CHECKS = ("formula", "extraction", "chart_extraction", "figure_extraction")


def _is_numeric_item(it: dict) -> bool:
    exp = it.get("expected")
    return (it.get("check_type", "") in _NUMERIC_CHECKS
            and isinstance(exp, (int, float)) and not isinstance(exp, bool))


# ---------------------------------------------------------------------------
# Pass 1 — per-item LLM extraction of the model's computed value (context-bound)
# ---------------------------------------------------------------------------

_FORMULA_SYSTEM = """\
You are a precision numeric verifier for PHYSICS computation responses. You receive ONE item
describing the expected computed output of a specific equation/step, the model's FULL response,
and the known INPUT values the ground-truth engine used for that equation.

Your task:
1. Locate where the model addresses THIS specific equation/quantity (not a different step).
2. Identify the model's FINAL COMPUTED value for it -- not an intermediate, not an input being
   restated, not a value from another step. A computed output may legitimately equal an input;
   what matters is that the model derived it for THIS quantity.
3. UNITS: expected_value is given in expected_unit. The model may use any physical unit
   (eV<->J, keV/MeV<->J, Angstrom/nm/pm<->m, km/s<->m/s, MeV/c^2<->kg, bar/atm<->Pa,
   degC<->K, gauss<->tesla, cm^-1<->m^-1, ...). CONVERT the model's value into expected_unit
   before reporting model_value.
4. If the item asks for the value in a particular FRAME (e.g. frame S' moving at u) or
   COORDINATE system, report the model's value for THAT requested condition.

Do NOT judge pass/fail -- a tolerance formula does that. Return ONLY this JSON:
{"item_id":"...","model_value": <number in expected_unit, or null if the model did not compute it>,
 "model_unit":"<the unit the model originally used>", "found_in_context":"<quote <=100 chars>",
 "reasoning":"<one sentence: what value the model computed and where>"}"""


def pass1_formula(items: list, response: str, gt: dict, model: str, verbose: bool = False) -> list:
    steps = {s.get("equation_id", ""): s
             for s in (gt.get("steps", []) if isinstance(gt, dict) else [])}
    out: list = []
    for it in items:
        if not _is_numeric_item(it):
            continue
        exp = float(it["expected"])
        if math.isnan(exp) or math.isinf(exp):
            out.append(_result(it, result="SKIP", explanation="expected is nan/inf"))
            continue
        eq = it.get("equation_id", "") or ""
        inputs = (steps.get(eq, {}) or {}).get("inputs_used", {})
        inp_str = "\n".join(f"  {k} = {v}" for k, v in inputs.items()) or "  (none)"
        tol_rel = float(it.get("tolerance", 1e-3) or 1e-3)
        tol_abs = float(it.get("tol_abs", 0.0) or 0.0)
        user = (f"## Model Response\n\n{response}\n\n---\n\n## Item to verify\n"
                f"- item_id: {it.get('item_id')}\n- equation_id: {eq}\n"
                f"- description: {it.get('description', '')}\n"
                f"- expected_value: {exp}\n- expected_unit: {it.get('unit') or '(SI/canonical)'}\n"
                f"- tolerance (relative): {tol_rel}\n"
                f"\nKnown INPUT values (these are NOT computed outputs) for this equation:\n{inp_str}\n\n"
                f"Find the model's computed output for THIS equation, converted to expected_unit.")
        if verbose:
            print(f"  Pass1: {it.get('item_id')} ({eq})", file=sys.stderr)
        try:
            parsed = _parse_llm_json(_call_llm(_FORMULA_SYSTEM, user, model, purpose="formula"))
            mv = parsed.get("model_value")
            why = parsed.get("reasoning", "")
            ctx = parsed.get("found_in_context", "")
            if mv is None:
                out.append(_result(it, result="FAIL",
                                   explanation=f"model did not compute this value. {why}"))
                continue
            mv = float(mv)
            ok, rel_pct, abs_err = _scale_ok(mv, exp, tol_rel, tol_abs)
            out.append(_result(it, result="PASS" if ok else "FAIL", model_value=mv,
                               relative_error_pct=round(rel_pct, 6), absolute_error=abs_err,
                               explanation=f"{why} [model unit {parsed.get('model_unit', '?')}; ctx: {ctx[:60]}]"))
        except Exception as exc:  # noqa: BLE001
            out.append(_result(it, result="FAIL", explanation=f"LLM extraction error: {exc}"))
    return out


# ---------------------------------------------------------------------------
# Pass 2 — batched LLM judge (boolean / enum / llm_judge / categorical)
# ---------------------------------------------------------------------------

_JUDGE_SYSTEM = """\
You are a strict PHYSICS evaluation judge. For each yes/no criterion decide whether the model's
solution SATISFIES it -- judge the physics method/claim/value/declaration, not surface wording.
A criterion about a never-stated method (declares the reference frame, verifies a conservation
law, uses the relativistic not the Newtonian relation, picks the correct coordinate system,
applies the required transform with the right parameters incl. the needed mass/velocity/angle)
passes ONLY if the solution actually does it. A criterion asserting a specific value or enum
passes only if the model states/uses that value (in any equivalent unit).

Return ONLY: {"verdicts":[{"item_id":"...","pass":true,"reasoning":"one sentence"}]}"""


def _criterion(it: dict) -> str:
    exp = it.get("expected")
    desc = it.get("description", "")
    if isinstance(exp, bool):
        return desc if exp else f"The solution must NOT do the following (expected false): {desc}"
    if isinstance(exp, str):
        return f"The solution states/uses the value '{exp}' for: {desc}"
    return desc


def pass2_judge(items: list, response: str, model: str, gt: dict | None = None,
                verbose: bool = False) -> dict:
    crit = []
    for it in items:
        # skip pure numeric (Pass 1) and items with nothing to judge
        if _is_numeric_item(it):
            continue
        if it.get("expected") is None and it.get("check_type", "") not in ("llm_judge", "categorical"):
            continue
        crit.append({"item_id": it.get("item_id", ""), "criterion": _criterion(it)})
    # Physics context so the judge assesses method / frame / declaration criteria against
    # the ACTUAL inputs, frame and regime -- not just surface wording (C6-5).
    ctx_lines = []
    for s in (gt.get("steps", []) if isinstance(gt, dict) else []):
        ins = ", ".join(f"{k}={v}" for k, v in (s.get("inputs_used") or {}).items())
        ctx_lines.append(f"- {s.get('equation_id', '')} [{s.get('func_name', '')}]: "
                         f"frame={s.get('solve_frame') or 'lab'}; inputs: {ins or '(none)'}")
    ctx = (("## PHYSICS CONTEXT (ground-truth inputs / frame per step; use to judge method, "
            "frame and declaration criteria)\n" + "\n".join(ctx_lines) + "\n\n") if ctx_lines else "")
    verdicts: dict = {}
    for i in range(0, len(crit), JUDGE_BATCH):
        chunk = crit[i:i + JUDGE_BATCH]
        user = ("## MODEL SOLUTION\n" + response + "\n\n" + ctx + "## CRITERIA (yes/no)\n```json\n"
                + json.dumps(chunk, indent=2) + "\n```\nJudge each criterion. Return JSON only.")
        if verbose:
            print(f"  Pass2: judging {len(chunk)} criteria", file=sys.stderr)
        try:
            parsed = _parse_llm_json(_call_llm(_JUDGE_SYSTEM, user, model, purpose="judge"))
            for v in parsed.get("verdicts", []):
                verdicts[v.get("item_id", "")] = (bool(v.get("pass")), v.get("reasoning", ""))
        except Exception as exc:  # noqa: BLE001
            print(f"[harness_physics] judge batch failed: {exc}", file=sys.stderr)
    return verdicts


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(prog="rlvr_eval_harness_physics")
    ap.add_argument("--case-dir", required=True)
    ap.add_argument("--response", required=True)
    ap.add_argument("--output-report", required=True)
    ap.add_argument("--output-markdown", required=True)
    ap.add_argument("--judge-model", default="")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    case = Path(args.case_dir)
    if _tok:
        _tok.reset()
    rubric = json.loads((case / "rubric.json").read_text(encoding="utf-8"))
    items = rubric.get("items", rubric if isinstance(rubric, list) else [])
    gt: dict = {}
    gtp = case / "ground_truth.json"
    if gtp.exists():
        try:
            gt = json.loads(gtp.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            gt = {}
    response = Path(args.response).read_text(encoding="utf-8")
    model = args.judge_model or DEFAULT_JUDGE_MODEL

    llm_run = False
    if not response.strip():
        # EMPTY-RESPONSE GUARD: a missing/blank subject response must FAIL every gradeable item and
        # NEVER be handed to the LLM judge. Without this, "" flows into the judge prompt (which also
        # carries the ground-truth PHYSICS CONTEXT), and boolean/never-stated items -- which have NO
        # forced-FAIL path -- can score PASS, so a non-responding model would post a high score.
        # (This is the "null output passed" bug.)
        print("[harness_physics] EMPTY subject response -> all items FAIL (judge not called).",
              file=sys.stderr)
        results = [_result(it, result="FAIL",
                           explanation="empty/blank model response (no answer to grade)")
                   for it in items]
    elif not os.environ.get("ANTHROPIC_API_KEY"):
        print("[harness_physics] NOTE: step-2 scoring is LLM per-item and needs ANTHROPIC_API_KEY "
              "(claude-opus-4-8); none set -> all items SKIP (handoff).", file=sys.stderr)
        results = [_result(it, result="SKIP", explanation="LLM judge required (no key; handoff)")
                   for it in items]
    else:
        results = pass1_formula(items, response, gt, model, args.verbose)
        scored = {r["item_id"] for r in results}
        rest = [it for it in items if it.get("item_id", "") not in scored]
        verdicts = pass2_judge(rest, response, model, gt, args.verbose) if rest else {}
        print(f"[harness_physics] pass1 numeric={len(scored)} item(s); pass2 judge/other={len(rest)} item(s)",
              file=sys.stderr)
        for it in rest:
            v = verdicts.get(it.get("item_id", ""))
            if v is None:
                results.append(_result(it, result="SKIP", explanation="not judged (no verdict returned)"))
            else:
                results.append(_result(it, result="PASS" if v[0] else "FAIL",
                                       explanation=v[1] or "llm-judge"))
        llm_run = True

    # Aggregate (schema preserved for step_3_assemble)
    def _counts(rs: list) -> dict:
        p = sum(1 for r in rs if r["result"] == "PASS")
        f = sum(1 for r in rs if r["result"] == "FAIL")
        t = sum(1 for r in rs if r["result"] in ("PASS", "FAIL"))
        return {"pass": p, "fail": f, "total": t, "pct": round(100 * p / t, 1) if t else 0.0}

    by_cat: dict = {}
    for r in results:
        for c in (r.get("categories") or ["uncategorized"]):
            by_cat.setdefault(c, []).append(r)
    by_cat_counts = {c: _counts(rs) for c, rs in by_cat.items()}
    overall = _counts(results)
    graded = [r for r in results if r["result"] in ("PASS", "FAIL")]
    dcw_total = sum(float(r["d_c_weight"]) for r in graded)
    dcw_pass = sum(float(r["d_c_weight"]) for r in graded if r["result"] == "PASS")

    report = {
        "case_dir": str(case),
        "response_chars": len(response),
        "judge_model": model,
        "llm_judge_run": llm_run,
        "summary": {
            "overall": overall,
            "n_pass": overall["pass"],
            "n_fail": overall["fail"],
            "n_total": overall["total"],
            "by_category": by_cat_counts,
            "d_c_weighted": {
                "pass_weight": round(dcw_pass, 4),
                "total_weight": round(dcw_total, 4),
                "pct": round(100 * dcw_pass / dcw_total, 1) if dcw_total else 0.0,
            },
            "skipped": sum(1 for r in results if r["result"] == "SKIP"),
            "skipped_llm_judge": sum(1 for r in results if r["result"] == "SKIP"
                                     and r.get("check_type") in ("llm_judge", "categorical")),
        },
        "passes": [{"pass_name": "llm_per_item", "items": results}],
        "results": results,
    }
    Path(args.output_report).write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

    # Markdown report — same structured sections as the finance harness's write_markdown_report
    # (Summary table / Category Breakdown / Failed Items / All Items), adapted to the physics
    # report (d_c-weighted instead of weighted_score; PASS/FAIL/SKIP, no WARN).
    s = report["summary"]
    ov = s["overall"]
    dcw = s["d_c_weighted"]
    md = [
        f"# RLVR Evaluation Report — `{case.name}`",
        "",
        f"**Evaluated by:** `{model}` (LLM per-item: Pass-1 numeric formula extraction + Pass-2 judge)  ",
        f"**Response:** `{args.response}` ({report['response_chars']} chars)  ",
        f"**LLM judge run:** {llm_run}",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Total items | {ov['total']} |",
        f"| Pass | {ov['pass']} |",
        f"| Fail | {ov['fail']} |",
        f"| Skip | {s['skipped']} |",
        f"| Raw score | {ov['pct']:.1f}% |",
        f"| d_c-weighted score | {dcw['pct']:.1f}% |",
        "",
        "## Category Breakdown",
        "",
        "| Category | Score | Pass | Fail |",
        "|---|---|---|---|",
    ]
    for cat, v in s["by_category"].items():
        md.append(f"| {cat} | {v['pct']:.1f}% | {v['pass']} | {v['fail']} |")

    md += ["", "## Failed Items", "",
           "| Item ID | Equation | Type | Expected | Model | Rel % | Explanation |",
           "|---|---|---|---|---|---|---|"]
    for r in results:
        if r["result"] == "FAIL":
            exp = str(r.get("expected"))[:24].replace("|", "\\|")
            mv = str(r.get("model_value"))[:24].replace("|", "\\|")
            expl = str(r.get("explanation", ""))[:140].replace("|", "\\|")
            md.append(f"| `{r.get('item_id','')}` | `{r.get('equation_id','')}` | {r.get('check_type','')} "
                      f"| {exp} | {mv} | {r.get('relative_error_pct','')} | {expl} |")

    md += ["", "## All Items", "",
           "| Item ID | Type | Expected | Model | Rel % | Result |",
           "|---|---|---|---|---|---|"]
    for r in results:
        exp = str(r.get("expected"))[:18].replace("|", "\\|")
        mv = str(r.get("model_value"))[:18].replace("|", "\\|")
        md.append(f"| `{r.get('item_id','')}` | {r.get('check_type','')} | {exp} | {mv} "
                  f"| {r.get('relative_error_pct','')} | {r['result']} |")
    Path(args.output_markdown).write_text("\n".join(md), encoding="utf-8")

    if _tok:
        _tok.flush(case, model, stage="step2_judge")

    print(f"[harness_physics] {ov['pass']}/{ov['total']} ({ov['pct']}%) "
          f"llm_run={llm_run} -> {args.output_report}")


if __name__ == "__main__":
    main()
