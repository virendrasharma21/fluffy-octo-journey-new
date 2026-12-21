"""
finance_tracer_after_dkg_is_built.py — Post-DKG pipeline steps.

Six discrete steps, each callable independently.  A future HTML UI will
present these as buttons with the options exposed below.

Usage (CLI)::

    python finance_tracer_after_dkg_is_built.py choose-nodes
    python finance_tracer_after_dkg_is_built.py create-gt --use-real-data-source
    python finance_tracer_after_dkg_is_built.py create-prose --enable-charts
    python finance_tracer_after_dkg_is_built.py respond --model gemini-3.1-pro-preview
    python finance_tracer_after_dkg_is_built.py evaluate --run-dir gemini-3.1-pro-preview_2026-05-28
    python finance_tracer_after_dkg_is_built.py assemble --run-dir gemini-3.1-pro-preview_2026-05-28
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from pathlib import Path
from time import time
from typing import Any

import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

_TRACER_PROCESS = Path(os.environ.get(
    r"tracer-iii\tracer_process",
    Path(__file__).resolve().parent.parent,
))
STACKS_DIR = _TRACER_PROCESS / "stacks_dir"
SEEDS_DIR = _TRACER_PROCESS / "seeds_dir"
CFG_DKG_PATH = str(_TRACER_PROCESS / "knowledge_graph" / "config_knowledge_graph.json")
CFG_EVAL_PATH = str(_TRACER_PROCESS / "evaluation_cases_creation" / "config_evaluation.json")

# ---------------------------------------------------------------------------
# Imports from the project (lazy so the module can be introspected without
# a full environment)
# ---------------------------------------------------------------------------

def _dkg_main(argv: list[str]) -> Any:
    from tracer_process.knowledge_graph.orchestrate_knowledge_graph import cli_main as dkg_main
    return dkg_main(argv=argv)

def _eval_main(argv: list[str]) -> None:
    from tracer_process.evaluation_cases_creation.orchestrate_evaluation import cli_main as eval_main
    eval_main(argv=argv)

# ---------------------------------------------------------------------------
# Available models for step 4 (respond)
# ---------------------------------------------------------------------------

AVAILABLE_MODELS = [
    "gemini-3.1-pro-preview",
    "gemini-2.5-flash",
    "claude-opus-4-6",
    "claude-sonnet-4-6",
    "gpt-4o",
    "gpt-4.1",
    "deepseek-r1",
    "o3",
]

# ═══════════════════════════════════════════════════════════════════════════
# STEP 1: Choose nodes (equations)
# ═══════════════════════════════════════════════════════════════════════════

def choose_nodes(
    *,
    domain: str | None = None,
    n_equations: int | None = None,
) -> dict:
    """Randomly choose a domain and equations, save as a stack JSON file.

    Parameters
    ----------
    domain : str or None
        Force a specific domain.  None = random (weighted by probability).
    n_equations : int or None
        Force the number of equations.  None = random between 1 and 5.

    Returns
    -------
    dict with keys: domain, equations, stack_path, stack_number
    """
    # Domain list with probabilities
    df_domains = _dkg_main(argv=["--config", CFG_DKG_PATH, "domains"])

    if domain is None:
        chosen_domain = df_domains.sample(n=1, weights="probability").iloc[0]["domain"]
    else:
        if domain not in df_domains["domain"].values:
            raise ValueError(f"Unknown domain: {domain!r}.  "
                             f"Available: {df_domains['domain'].tolist()}")
        chosen_domain = domain
    print(f"\nChosen domain: {chosen_domain}")

    # Equations in that domain
    equations_in_domain = _dkg_main(argv=["--config", CFG_DKG_PATH, "list", "--domain", chosen_domain])
    all_eqs = pd.DataFrame(equations_in_domain).func_name.tolist()

    # Number of equations
    n = n_equations if n_equations is not None else random.randint(1, 5)
    n = min(n, len(all_eqs))
    eqs_list = random.sample(all_eqs, n)
    print(f"Selected {len(eqs_list)} equations: {eqs_list}")

    # Determine stack number
    STACKS_DIR.mkdir(parents=True, exist_ok=True)
    existing = [
        int(f.stem.split("_")[-1])
        for f in STACKS_DIR.iterdir()
        if f.stem.split("_")[-1].isdigit()
    ]
    stack_number = max(existing, default=0) + 1

    # Save
    stack_path = STACKS_DIR / f"case_{stack_number}.json"
    stack_path.write_text(json.dumps(eqs_list, indent=2), encoding="utf-8")
    print(f"Saved {len(eqs_list)} equations to {stack_path}")

    return {
        "domain": chosen_domain,
        "equations": eqs_list,
        "stack_path": str(stack_path),
        "stack_number": stack_number,
    }


# ═══════════════════════════════════════════════════════════════════════════
# STEP 2: Create GT + Rubrics only
# ═══════════════════════════════════════════════════════════════════════════

def create_gt_and_rubrics(
    stack_path: str | Path,
    *,
    use_real_data_source: bool = False,
    db_path: str = "",
) -> dict:
    """Flatten stack -> seeds, then generate ground_truth.json + rubric.json only.

    Parameters
    ----------
    stack_path : str or Path
        Path to the stack JSON file from step 1.
    use_real_data_source : bool
        If True, use real data from SQL database (per-variable fallback).

    Returns
    -------
    dict with keys: seeds_path, factory_path, status
    """
    stack_path = Path(stack_path)
    if not stack_path.exists():
        raise FileNotFoundError(f"Stack file not found: {stack_path}")

    print(f"Creating GT + rubrics (use_real_data_source={use_real_data_source}) for {stack_path.name}")

    # Step 0: flatten stacks → seeds
    _eval_main(argv=[
        "--config", CFG_EVAL_PATH, "build", "--step", "0",
        "--stacks-file", str(stack_path),
    ])

    # Step 1: generate GT + rubric only
    seeds_file = SEEDS_DIR / f"{stack_path.stem}_seeds.json"
    argv = [
        "--config", CFG_EVAL_PATH, "build", "--step", "1",
        "--seeds-file", str(seeds_file),
        "--combined",
        "--gt-only",
    ]
    if use_real_data_source:
        argv.append("--use-real-data-source")
    if db_path:
        argv.extend(["--db-path", str(db_path)])
    _eval_main(argv=argv)

    return {
        "stack_path": str(stack_path),
        "use_real_data_source": use_real_data_source,
        "status": "gt_and_rubrics_created",
    }


# ═══════════════════════════════════════════════════════════════════════════
# STEP 3: Create prose (prompt, ideal response, etc.)
# ═══════════════════════════════════════════════════════════════════════════

def create_prose(
    stack_path: str | Path,
    *,
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
) -> dict:
    """Generate the full case prose (resumes from saved GT+rubric).

    Requires that step 2 (create_gt_and_rubrics) has already been run for
    this stack — the GT and rubric files must exist in the factory folder.

    Parameters
    ----------
    stack_path : str or Path
        Path to the stack JSON file.
    enable_charts : bool
        Generate chart images in the scenario.
    enable_fx : bool
        Inject FX conversion scenarios.
    enable_temporal_disruption : bool
        Inject breaking-news / temporal disruption stressors.

    Returns
    -------
    dict with keys: stack_path, options, status
    """
    stack_path = Path(stack_path)
    if not stack_path.exists():
        raise FileNotFoundError(f"Stack file not found: {stack_path}")

    options = []
    if enable_charts:
        options.append("charts")
    if enable_fx:
        options.append("fx")
    if enable_temporal_disruption:
        options.append("temporal_disruption")

    print(f"Creating prose for {stack_path.name} (options: {options or 'none'})")

    # Step 1: generate prose (resumes from saved GT+rubric, skips GT computation)
    seeds_file = SEEDS_DIR / f"{stack_path.stem}_seeds.json"
    argv = [
        "--config", CFG_EVAL_PATH, "build", "--step", "1",
        "--seeds-file", str(seeds_file),
        "--combined",
    ]
    if enable_charts:
        argv.append("--enable-charts")
    if enable_fx:
        argv.append("--enable-fx")
    if enable_temporal_disruption:
        argv.append("--enable-temporal-disruption")
    _eval_main(argv=argv)

    return {
        "stack_path": str(stack_path),
        "options": options,
        "status": "prose_created",
    }


# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: Respond — send prompt to an LLM
# ═══════════════════════════════════════════════════════════════════════════

def respond(
    case_dir: str | Path,
    *,
    model: str = "gemini-3.1-pro-preview",
) -> dict:
    """Generate a model response for a case.

    Parameters
    ----------
    case_dir : str or Path
        Path to the case folder (must contain prompt.md).
    model : str
        Model ID from AVAILABLE_MODELS.

    Returns
    -------
    dict with keys: case_dir, model, run_dir, status
    """
    case_dir = Path(case_dir)
    if not (case_dir / "prompt.md").exists():
        raise FileNotFoundError(f"No prompt.md in {case_dir}.  Run create_prose first.")

    if model not in AVAILABLE_MODELS:
        raise ValueError(f"Unknown model: {model!r}.  Choose from: {AVAILABLE_MODELS}")

    print(f"Sending prompt to {model} for {case_dir.name}")

    # Step 1b: generate model response
    _eval_main(argv=[
        "--config", CFG_EVAL_PATH, "build", "--step", "1b",
        "--case-dir", str(case_dir),
        "--model", model,
    ])

    # Find the run directory created by step_1b
    run_dirs = [
        d for d in case_dir.iterdir()
        if d.is_dir() and (d / "model_response.md").exists()
    ]
    latest_run = max(run_dirs, key=lambda d: d.stat().st_mtime) if run_dirs else None

    return {
        "case_dir": str(case_dir),
        "model": model,
        "run_dir": str(latest_run) if latest_run else None,
        "status": "response_generated",
    }


# ═══════════════════════════════════════════════════════════════════════════
# STEP 5: Evaluate — run eval harness on a response
# ═══════════════════════════════════════════════════════════════════════════

def evaluate(
    case_dir: str | Path,
    run_dir: str,
) -> dict:
    """Run the evaluation harness on a model response.

    Parameters
    ----------
    case_dir : str or Path
        Path to the case folder.
    run_dir : str
        Name of the run directory inside case_dir (e.g. "gemini-3.1-pro-preview_2026-05-28").

    Returns
    -------
    dict with keys: case_dir, run_dir, status
    """
    case_dir = Path(case_dir)
    run_path = case_dir / run_dir
    if not (run_path / "model_response.md").exists():
        raise FileNotFoundError(f"No model_response.md in {run_path}.  Run respond first.")

    print(f"Evaluating {run_dir} in {case_dir.name}")

    # Step 2: run eval harness
    _eval_main(argv=[
        "--config", CFG_EVAL_PATH, "build", "--step", "2",
        "--case-dir", str(case_dir),
        "--run-dir", run_dir,
    ])

    return {
        "case_dir": str(case_dir),
        "run_dir": run_dir,
        "status": "evaluation_complete",
    }


# ═══════════════════════════════════════════════════════════════════════════
# STEP 6: Assemble — build full_evaluation_package.json
# ═══════════════════════════════════════════════════════════════════════════

def assemble(
    case_dir: str | Path,
    run_dir: str,
) -> dict:
    """Build the full evaluation package JSON.

    Parameters
    ----------
    case_dir : str or Path
        Path to the case folder.
    run_dir : str
        Name of the run directory inside case_dir.

    Returns
    -------
    dict with keys: case_dir, run_dir, package_path, status
    """
    case_dir = Path(case_dir)
    run_path = case_dir / run_dir
    if not (run_path / "eval_report.json").exists():
        raise FileNotFoundError(f"No eval_report.json in {run_path}.  Run evaluate first.")

    print(f"Assembling package for {run_dir} in {case_dir.name}")

    # Step 3: package assembly
    _eval_main(argv=[
        "--config", CFG_EVAL_PATH, "build", "--step", "3",
        "--case-dir", str(case_dir),
        "--run-dir", run_dir,
    ])

    pkg_path = run_path / "full_evaluation_package.json"
    return {
        "case_dir": str(case_dir),
        "run_dir": run_dir,
        "package_path": str(pkg_path) if pkg_path.exists() else None,
        "status": "package_assembled",
    }


# ═══════════════════════════════════════════════════════════════════════════
# Helpers for the HTML UI
# ═══════════════════════════════════════════════════════════════════════════

def list_domains() -> list[dict]:
    """Return available domains with equation counts and probabilities."""
    df = _dkg_main(argv=["--config", CFG_DKG_PATH, "domains"])
    return df.to_dict(orient="records")


def list_stacks() -> list[dict]:
    """Return existing stack files with their contents."""
    if not STACKS_DIR.exists():
        return []
    results = []
    for f in sorted(STACKS_DIR.glob("case_*.json")):
        try:
            eqs = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            eqs = []
        results.append({
            "stack_path": str(f),
            "stack_name": f.stem,
            "n_equations": len(eqs),
            "equations": eqs,
        })
    return results


def list_cases() -> list[dict]:
    """Return existing case folders with their status."""
    from tracer_process.evaluation_cases_creation.orchestrate_evaluation import EvaluationOrchestrator
    pipe = EvaluationOrchestrator(CFG_EVAL_PATH).pipeline
    factory = pipe.factory_dir

    if not factory.exists():
        return []

    results = []
    for case_dir in sorted(factory.rglob("ground_truth.json")):
        cd = case_dir.parent
        has_gt = (cd / "ground_truth.json").exists()
        has_rubric = (cd / "rubric.json").exists()
        has_prompt = (cd / "prompt.md").exists()

        # Find run directories
        runs = []
        for sub in cd.iterdir():
            if sub.is_dir() and (sub / "model_response.md").exists():
                has_eval = (sub / "eval_report.json").exists()
                has_pkg = (sub / "full_evaluation_package.json").exists()
                runs.append({
                    "run_dir": sub.name,
                    "has_eval": has_eval,
                    "has_package": has_pkg,
                })

        results.append({
            "case_dir": str(cd),
            "case_name": cd.name,
            "has_gt": has_gt,
            "has_rubric": has_rubric,
            "has_prompt": has_prompt,
            "ready_for_prose": has_gt and has_rubric and not has_prompt,
            "ready_for_respond": has_prompt,
            "runs": runs,
        })
    return results


def get_available_models() -> list[str]:
    """Return the list of models available for step 4 (respond)."""
    return list(AVAILABLE_MODELS)


# ═══════════════════════════════════════════════════════════════════════════
# Pipeline runner — chain multiple steps
# ═══════════════════════════════════════════════════════════════════════════

ALL_STEPS = [
    "choose-nodes",
    "create-gt",
    "create-prose",
    "respond",
    "evaluate",
    "assemble",
]


def _find_case_dir_for_stack(stack_path: Path) -> Path | None:
    """Given a stack file, find the case directory it produced in the factory."""
    from tracer_process.evaluation_cases_creation.orchestrate_evaluation import EvaluationOrchestrator
    pipe = EvaluationOrchestrator(CFG_EVAL_PATH).pipeline

    # stack "case_5.json" → seeds "case_5_seeds.json" → factory subdir "case_5_seeds/"
    seeds_stem = f"{stack_path.stem}_seeds"
    factory = pipe.factory_dir / seeds_stem
    if not factory.exists():
        return None

    case_prefix = f"{seeds_stem}_case"
    case_dirs = sorted([
        d for d in factory.iterdir()
        if d.is_dir() and d.name.startswith(case_prefix)
    ])
    return case_dirs[-1] if case_dirs else None


def run_pipeline(
    steps: list[str],
    *,
    # step 1 options
    domain: str | None = None,
    n_equations: int | None = None,
    stack_path: str | Path | None = None,
    # step 2 options
    use_real_data_source: bool = False,
    db_path: str = "",
    # step 3 options
    enable_charts: bool = False,
    enable_fx: bool = False,
    enable_temporal_disruption: bool = False,
    # step 4 options
    model: str = "gemini-3.1-pro-preview",
    # step 5/6 — auto-resolved from step 4, or pass explicitly
    case_dir: str | Path | None = None,
    run_dir: str | None = None,
) -> list[dict]:
    """Run multiple pipeline steps sequentially, chaining outputs.

    Each step's output feeds into the next step's input:
      choose-nodes → stack_path
      create-gt    → uses stack_path
      create-prose → uses stack_path, produces case_dir
      respond      → uses case_dir, produces run_dir
      evaluate     → uses case_dir + run_dir
      assemble     → uses case_dir + run_dir

    Parameters
    ----------
    steps : list[str]
        Step names to run, in order.  E.g. ["choose-nodes", "create-gt", "create-prose"]
    (other params)
        Options for each step.  Only the ones relevant to the requested
        steps need to be set.  The rest are ignored.

    Returns
    -------
    list of result dicts, one per step executed.
    """
    results = []
    _stack_path = Path(stack_path) if stack_path else None
    _case_dir = Path(case_dir) if case_dir else None
    _run_dir = run_dir

    for step in steps:
        if step not in ALL_STEPS:
            raise ValueError(f"Unknown step: {step!r}.  Choose from: {ALL_STEPS}")

        print(f"\n{'='*60}")
        print(f"  PIPELINE STEP: {step}")
        print(f"{'='*60}")
        t0 = time()

        if step == "choose-nodes":
            r = choose_nodes(domain=domain, n_equations=n_equations)
            _stack_path = Path(r["stack_path"])
            results.append(r)

        elif step == "create-gt":
            if _stack_path is None:
                raise RuntimeError("create-gt needs a stack_path.  "
                                   "Run choose-nodes first or pass --stack-path.")
            r = create_gt_and_rubrics(_stack_path, use_real_data_source=use_real_data_source, db_path=db_path)
            results.append(r)

        elif step == "create-prose":
            if _stack_path is None:
                raise RuntimeError("create-prose needs a stack_path.  "
                                   "Run choose-nodes first or pass --stack-path.")
            r = create_prose(
                _stack_path,
                enable_charts=enable_charts,
                enable_fx=enable_fx,
                enable_temporal_disruption=enable_temporal_disruption,
            )
            # Auto-discover the case_dir for subsequent steps
            _case_dir = _find_case_dir_for_stack(_stack_path)
            if _case_dir:
                r["case_dir"] = str(_case_dir)
            results.append(r)

        elif step == "respond":
            if _case_dir is None:
                raise RuntimeError("respond needs a case_dir.  "
                                   "Run create-prose first or pass --case-dir.")
            r = respond(_case_dir, model=model)
            if r.get("run_dir"):
                _run_dir = Path(r["run_dir"]).name
            results.append(r)

        elif step == "evaluate":
            if _case_dir is None or _run_dir is None:
                raise RuntimeError("evaluate needs case_dir + run_dir.  "
                                   "Run respond first or pass both explicitly.")
            r = evaluate(_case_dir, _run_dir)
            results.append(r)

        elif step == "assemble":
            if _case_dir is None or _run_dir is None:
                raise RuntimeError("assemble needs case_dir + run_dir.  "
                                   "Run evaluate first or pass both explicitly.")
            r = assemble(_case_dir, _run_dir)
            results.append(r)

        elapsed = time() - t0
        m, s = divmod(elapsed, 60)
        print(f"  -> {step} done in {int(m)}m {s:.1f}s")

    return results


# ═══════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Finance TRACER post-DKG pipeline steps",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # -- single steps --

    p1 = sub.add_parser("choose-nodes", help="Step 1: randomly choose domain + equations")
    p1.add_argument("--domain", help="Force a specific domain (default: random)")
    p1.add_argument("--n-equations", type=int, help="Number of equations (default: random 1-5)")

    p2 = sub.add_parser("create-gt", help="Step 2: create GT + rubrics only")
    p2.add_argument("--stack-path", type=Path, required=True, help="Path to stack JSON")
    p2.add_argument("--use-real-data-source", action="store_true",
                     help="Use real data from SQL database (per-variable fallback to fabricated)")
    p2.add_argument("--db-path", type=str, default="",
                     help="Path to SQLite .db file (requires --use-real-data-source)")

    p3 = sub.add_parser("create-prose", help="Step 3: create prompt, ideal response, etc.")
    p3.add_argument("--stack-path", type=Path, required=True, help="Path to stack JSON")
    p3.add_argument("--enable-charts", action="store_true")
    p3.add_argument("--enable-fx", action="store_true")
    p3.add_argument("--enable-temporal-disruption", action="store_true")

    p4 = sub.add_parser("respond", help="Step 4: send prompt to an LLM")
    p4.add_argument("--case-dir", type=Path, required=True)
    p4.add_argument("--model", choices=AVAILABLE_MODELS, default="gemini-3.1-pro-preview")

    p5 = sub.add_parser("evaluate", help="Step 5: run eval harness")
    p5.add_argument("--case-dir", type=Path, required=True)
    p5.add_argument("--run-dir", required=True)

    p6 = sub.add_parser("assemble", help="Step 6: build full_evaluation_package.json")
    p6.add_argument("--case-dir", type=Path, required=True)
    p6.add_argument("--run-dir", required=True)

    # -- multi-step pipeline --
    p_run = sub.add_parser("run_multiple_steps", help="Run multiple steps sequentially (chained)")
    p_run.add_argument("--steps", nargs="+", choices=ALL_STEPS, required=True,
                       help="Steps to run in order, e.g. --steps choose-nodes create-gt create-prose")
    p_run.add_argument("--domain", help="(step 1) Force a specific domain")
    p_run.add_argument("--n-equations", type=int, help="(step 1) Number of equations")
    p_run.add_argument("--stack-path", type=Path, help="(step 2-3) Path to stack JSON (auto if step 1 runs)")
    p_run.add_argument("--use-real-data-source", action="store_true",
                       help="(step 2) Use real data from SQL database")
    p_run.add_argument("--db-path", type=str, default="",
                       help="(step 2) Path to SQLite .db file (requires --use-real-data-source)")
    p_run.add_argument("--enable-charts", action="store_true", help="(step 3)")
    p_run.add_argument("--enable-fx", action="store_true", help="(step 3)")
    p_run.add_argument("--enable-temporal-disruption", action="store_true", help="(step 3)")
    p_run.add_argument("--model", choices=AVAILABLE_MODELS, default="gemini-3.1-pro-preview",
                       help="(step 4) Response model")
    p_run.add_argument("--case-dir", type=Path, help="(step 4-6) Case directory (auto if step 3 runs)")
    p_run.add_argument("--run-dir", help="(step 5-6) Run directory (auto if step 4 runs)")

    # -- list helpers --
    sub.add_parser("list-domains", help="List available domains")
    sub.add_parser("list-stacks", help="List existing stack files")
    sub.add_parser("list-cases", help="List existing cases with status")
    sub.add_parser("list-models", help="List available response models")

    args = parser.parse_args(argv)

    # -- dispatch single steps --

    if args.command == "choose-nodes":
        result = choose_nodes(domain=args.domain, n_equations=args.n_equations)
        print(json.dumps(result, indent=2))

    elif args.command == "create-gt":
        result = create_gt_and_rubrics(args.stack_path, use_real_data_source=args.use_real_data_source, db_path=args.db_path)
        print(json.dumps(result, indent=2))

    elif args.command == "create-prose":
        result = create_prose(
            args.stack_path,
            enable_charts=args.enable_charts,
            enable_fx=args.enable_fx,
            enable_temporal_disruption=args.enable_temporal_disruption,
        )
        print(json.dumps(result, indent=2))

    elif args.command == "respond":
        result = respond(args.case_dir, model=args.model)
        print(json.dumps(result, indent=2))

    elif args.command == "evaluate":
        result = evaluate(args.case_dir, args.run_dir)
        print(json.dumps(result, indent=2))

    elif args.command == "assemble":
        result = assemble(args.case_dir, args.run_dir)
        print(json.dumps(result, indent=2))

    # -- dispatch multi-step pipeline --

    elif args.command == "run_multiple_steps":
        results = run_pipeline(
            args.steps,
            domain=args.domain,
            n_equations=args.n_equations,
            stack_path=args.stack_path,
            use_real_data_source=args.use_real_data_source,
            db_path=getattr(args, 'db_path', ''),
            enable_charts=args.enable_charts,
            enable_fx=args.enable_fx,
            enable_temporal_disruption=args.enable_temporal_disruption,
            model=args.model,
            case_dir=args.case_dir,
            run_dir=args.run_dir,
        )
        print("\n" + "=" * 60)
        print("PIPELINE COMPLETE")
        print("=" * 60)
        for r in results:
            print(json.dumps(r, indent=2))

    # -- list helpers --

    elif args.command == "list-domains":
        print(json.dumps(list_domains(), indent=2))

    elif args.command == "list-stacks":
        print(json.dumps(list_stacks(), indent=2))

    elif args.command == "list-cases":
        print(json.dumps(list_cases(), indent=2))

    elif args.command == "list-models":
        print(json.dumps(get_available_models(), indent=2))

    return 0


if __name__ == "__main__":
    main(argv=["run_multiple_steps","--steps" , "choose-nodes", "create-gt", "create-prose", "respond", "evaluate", "assemble","--enable-charts", "--enable-fx"])
    #main(argv=["run_multiple_steps", "--steps", "create-prose",
    #  "respond", "evaluate", "assemble","--use-real-data-source","--db-path","path_to_db",
    #             "--stack-path", r"C:\Users\ISR831\Documents\git\tracer-iii\tracer_process\stacks_dir\case_9.json"])
