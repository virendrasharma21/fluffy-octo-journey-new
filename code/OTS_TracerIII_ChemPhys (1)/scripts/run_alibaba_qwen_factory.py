#!/usr/bin/env python
"""Run the alibaba_physics examine battery on ONE Tracer factory case dir,
QWEN-ONLY — no judges, deterministic authoring.

The packaged ``alibaba_physics.orchestrator`` CLI always runs the default judge
ladder (gemini -> chatgpt) with LLM authoring, so it cannot express a "contact
Qwen and nobody else" run. This driver calls
:func:`alibaba_physics.orchestrator.run_orchestration` directly with::

    judge_roles=[]          # NO judges  -> Qwen-only
    author_with_llm=False   # deterministic authoring -> ONLY Qwen is contacted

so the single model that ever touches the network is the Qwen subject (slug
``qwen/qwen3.7-max`` unless overridden by ``ALIBABA_QWEN_MODEL``).

It REFUSES to run without ``OPENROUTER_API_KEY`` (exit 3) rather than silently
falling back to build-only — build-only never contacts Qwen, so a key-less run
would not actually test the model.

With no judges every question's ``success`` flag is necessarily ``False`` (the
success gate requires a frontier model to also solve it), so success is NOT the
signal here. The signal is Qwen's per-question accuracy, which this driver reads
back out of each split dir's ``results.json`` and prints.

Usage::

    python scripts/run_alibaba_qwen_factory.py <case_dir> \
        [--out-root DIR] [--trials N] [--max-workers W]

``<case_dir>`` must contain ``prompt.md`` / ``ideal_response.md`` /
``ground_truth.json`` (e.g.
``data/rlvr_physics/factory/case_5_seeds/case_5_seeds_case_1``).

Prints a single JSON object to stdout describing the run (and writes the usual
per-split-dir artifacts: ``accepted.jsonl`` / ``rejected.jsonl`` / ``report.md``
/ ``results.json`` / ``submission.md`` under ``--out-root``).
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path
from typing import Any

# Make the repo root (and python/) importable whether run by path or as a module.
_THIS = Path(__file__).resolve()
_REPO_ROOT = _THIS.parents[1]
for _p in (str(_REPO_ROOT), str(_REPO_ROOT / "python")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from alibaba_physics.config import load_config  # noqa: E402
from alibaba_physics.orchestrator import (  # noqa: E402
    _DEFAULT_OUT_ROOT,
    run_orchestration,
)


def _qwen_accuracy_from_results(results_path: str) -> list[dict[str, Any]]:
    """Read a split dir's ``results.json`` and pull each question's Qwen stats."""
    out: list[dict[str, Any]] = []
    try:
        data = json.loads(Path(results_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return out
    for q in data.get("questions", []):
        qwen = q.get("qwen") or {}
        out.append(
            {
                "func": (q.get("qa") or {}).get("source_func_name", ""),
                "qwen_acc_pct": qwen.get("accuracy_pct"),
                "qwen_correct": qwen.get("correct_count"),
                "qwen_stumped": qwen.get("stumped_count"),
                "n_trials": qwen.get("n_trials"),
                "qwen_stumped_gate": q.get("qwen_stumped_gate"),
            }
        )
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="run_alibaba_qwen_factory",
        description="Qwen-only (no-judge) alibaba_physics examine on one factory case dir.",
    )
    ap.add_argument("case_dir", help="Case dir with prompt.md / ideal_response.md / ground_truth.json")
    ap.add_argument("--out-root", default=_DEFAULT_OUT_ROOT, help=f"Parent dir for split cases (default {_DEFAULT_OUT_ROOT}).")
    ap.add_argument("--trials", type=int, default=5, help="Independent Qwen trials per question (default 5).")
    ap.add_argument("--max-workers", type=int, default=5, help="Thread-pool size for the trial fan-out (default 5).")
    args = ap.parse_args(argv)

    case_dir = Path(args.case_dir)
    prompt_md = case_dir / "prompt.md"
    ideal_md = case_dir / "ideal_response.md"
    gt_json = case_dir / "ground_truth.json"
    missing = [f.name for f in (prompt_md, ideal_md, gt_json) if not f.exists()]
    if missing:
        print(json.dumps({"ok": False, "case_dir": str(case_dir), "error": f"missing {missing}"}))
        return 2

    # Qwen subject slug comes from ALIBABA_QWEN_MODEL (env) or the configured
    # default (qwen/qwen3.7-max) — load_config already resolves that precedence.
    cfg = load_config()

    if not cfg.has_api_key():
        print(json.dumps({
            "ok": False,
            "case_dir": str(case_dir),
            "error": "OPENROUTER_API_KEY not set; refusing to run examine "
                     "(build-only would never contact Qwen).",
        }))
        return 3

    qwen_slug = cfg.roles["qwen"].slug if "qwen" in cfg.roles else "(unknown)"

    try:
        summary = run_orchestration(
            prompt_md,
            ideal_md,
            gt_json,
            args.out_root,
            mode="examine",
            trials=args.trials,
            max_workers=args.max_workers,
            cfg=cfg,
            judge_roles=[],          # NO judges -> Qwen-only
            author_with_llm=False,   # deterministic authoring -> only Qwen is contacted
        )
    except Exception as exc:  # noqa: BLE001 - report, do not crash the agent
        print(json.dumps({
            "ok": False,
            "case_dir": str(case_dir),
            "qwen_slug": qwen_slug,
            "error": f"{type(exc).__name__}: {exc}",
            "traceback": traceback.format_exc(limit=4),
        }))
        return 1

    results = summary.get("results", [])
    per_dir: list[dict[str, Any]] = []
    for r in results:
        results_path = (r.get("artifacts") or {}).get("results", "")
        per_dir.append({
            "dir": r.get("dir"),
            "examined": r.get("examined"),
            "n_questions": r.get("n_questions"),
            "qwen": _qwen_accuracy_from_results(results_path) if results_path else [],
        })

    print(json.dumps({
        "ok": True,
        "case_id": summary.get("case_id"),
        "mode": summary.get("mode"),
        "qwen_slug": qwen_slug,
        "trials": args.trials,
        "out_root": str(args.out_root),
        "n_split_dirs": len(summary.get("dirs", [])),
        "n_examined_dirs": sum(1 for r in results if r.get("examined")),
        "dirs": summary.get("dirs", []),
        "per_dir": per_dir,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
