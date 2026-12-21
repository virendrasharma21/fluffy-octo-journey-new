"""Run the alibaba examine (model-stumping) pass on ONE physics-factory case.

A standalone per-case entry point so the factory's cases can be FANNED OUT across
parallel agents/processes (one case each) instead of the sequential loop in
``pipeline_alibaba_physics.py``. It reuses that module's model selection + config
(the step_1b-routine client and the eval-aligned token budget), so a run here is
identical to one iteration of the main pipeline -- only the case is fixed and the
cross-case aggregation is left to the caller (avoids concurrent writers contending
on the aggregate).

Each run writes the per-dir artifacts under the out-root:
``samples.jsonl`` / ``samples.json`` (the PDF-format sample + stumped_qwen /
qwen_stumped_count), ``model_responses.md`` (the EXACT prompt sent + every trial's
raw response), ``results.json`` / ``report.md`` / ``submission.md``. It prints a
compact JSON summary to stdout for the caller.

Usage::

    python run_one_case_examine.py --case 5
    python run_one_case_examine.py --case-dir <path-to/case_N_seeds_case_1>

Needs ``OPENROUTER_API_KEY`` (Qwen via OpenRouter); loaded from the repo ``.env``.
With the key absent it falls back to the deterministic build-only pass.
"""
from __future__ import annotations

import sys

# Windows consoles default to cp1252; physics prompts carry unicode (a×10ⁿ, Greek
# letters, etc.), so force UTF-8 on stdout/stderr to avoid UnicodeEncodeError.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import argparse
import json
import os
from pathlib import Path

# Make the repo root importable whether run as a module or by direct path.
_THIS = Path(__file__).resolve()
_REPO_ROOT = _THIS.parents[3]
for _p in (str(_REPO_ROOT), str(_REPO_ROOT / "python"), str(_THIS.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# Load the repo .env explicitly so OPENROUTER_API_KEY is present regardless of CWD
# (alibaba.config also loads it, but only via the default search path).
try:
    from dotenv import load_dotenv

    load_dotenv(_REPO_ROOT / ".env", override=False)
except Exception:  # noqa: BLE001 - dotenv optional; env may already carry the key
    pass

from alibaba_physics.orchestrator import run_orchestration as alibaba_run
from alibaba_physics.openrouter import Step1bRoutineClient

try:  # reuse the main pipeline's model selection + cfg (DRY)
    from tracer_process.processes.physics.pipeline_alibaba_physics import (
        _build_alibaba_cfg, ALIBABA_OUT_ROOT, ALIBABA_TRIALS, ALIBABA_MAX_WORKERS,
        SUBJECT_MODEL,
    )
except ImportError:
    from pipeline_alibaba_physics import (  # type: ignore
        _build_alibaba_cfg, ALIBABA_OUT_ROOT, ALIBABA_TRIALS, ALIBABA_MAX_WORKERS,
        SUBJECT_MODEL,
    )

_FACTORY = _REPO_ROOT / "data" / "rlvr_physics" / "factory"


def _case_dir(n: int) -> Path:
    return _FACTORY / f"case_{n}_seeds" / f"case_{n}_seeds_case_1"


def _per_dir_summary(result: dict) -> dict:
    """A compact per-split-dir result read back from the dir's results.json."""
    info: dict = {
        "dir": result.get("dir"),
        "examined": result.get("examined"),
        "n_success": result.get("n_success"),
    }
    rj = (result.get("artifacts") or {}).get("results")
    if rj and Path(rj).exists():
        try:
            data = json.loads(Path(rj).read_text(encoding="utf-8"))
            q = (data.get("questions") or [{}])[0]
            qa = q.get("qa") or {}
            qwen = q.get("qwen") or {}
            info.update(
                func=qa.get("source_func_name"),
                gt_value=qa.get("gt_value"),
                stumped_qwen=q.get("qwen_stumped_gate"),
                qwen_stumped_count=(qwen.get("stumped_count") if qwen else None),
                qwen_trials=(qwen.get("n_trials") if qwen else None),
                qwen_correct=(qwen.get("correct_count") if qwen else None),
                note=q.get("note"),
            )
        except Exception as exc:  # noqa: BLE001
            info["read_error"] = f"{type(exc).__name__}: {exc}"
    return info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Examine ONE physics-factory case with the alibaba stumping battery."
    )
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--case", type=int, help="case number N (factory/case_N_seeds/case_N_seeds_case_1)")
    g.add_argument("--case-dir", help="explicit case dir path")
    ap.add_argument("--out-root", default=ALIBABA_OUT_ROOT)
    args = ap.parse_args(argv)

    cd = Path(args.case_dir) if args.case_dir else _case_dir(args.case)
    prompt, ideal, gt = cd / "prompt.md", cd / "ideal_response.md", cd / "ground_truth.json"
    if not (prompt.exists() and ideal.exists() and gt.exists()):
        print(json.dumps({"case": cd.name, "error": "missing prompt/ideal/ground_truth"}))
        return 2

    cfg, judge_roles, author_with_llm = _build_alibaba_cfg()
    mode = "examine" if os.environ.get("OPENROUTER_API_KEY", "").strip() else "build-only"
    exam_client = Step1bRoutineClient(cfg) if mode == "examine" else None

    try:
        summary = alibaba_run(
            prompt, ideal, gt, args.out_root,
            mode=mode, trials=ALIBABA_TRIALS, max_workers=ALIBABA_MAX_WORKERS,
            cfg=cfg, exam_client=exam_client, judge_roles=judge_roles,
            author_with_llm=author_with_llm,
        )
    except Exception as exc:  # noqa: BLE001 - report, do not crash the agent
        print(json.dumps({"case": cd.name, "mode": mode, "error": f"{type(exc).__name__}: {exc}"}))
        return 1

    out = {
        "case": cd.name,
        "mode": summary.get("mode"),
        "subject": SUBJECT_MODEL,
        "dirs": summary.get("dirs", []),
        "results": [_per_dir_summary(r) for r in summary.get("results", [])],
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
