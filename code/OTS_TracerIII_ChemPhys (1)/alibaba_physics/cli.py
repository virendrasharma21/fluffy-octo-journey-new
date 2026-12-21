"""Command-line interface for alibaba_physics.

Run as ``python -m alibaba_physics ...`` (see ``__main__.py``).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .config import load_config, resolve_models
from .openrouter import OpenRouterClient
from .pipeline import run_case

_DEFAULT_OUT = "C:/Users/ISR831/Documents/git/tracer-iii/alibaba_physics/out"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="alibaba_physics",
        description="Convert a Tracer RLVR physics case into Alibaba single-question "
                    "Q&A items and run the model-stumping examination via OpenRouter.",
    )
    p.add_argument("--prompt", help="Path to prompt.md")
    p.add_argument("--response", "--ideal", dest="ideal", help="Path to ideal_response.md")
    p.add_argument("--ground-truth", dest="ground_truth", help="Path to ground_truth.json")
    p.add_argument(
        "--case-dir",
        help="Directory containing prompt.md / ideal_response.md / ground_truth.json "
             "(auto-discovered).",
    )
    p.add_argument("--out", default=_DEFAULT_OUT, help=f"Output dir (default {_DEFAULT_OUT})")
    p.add_argument("--examine", action="store_true",
                   help="Run the model-stumping battery (needs OPENROUTER_API_KEY "
                        "or --mock).")
    p.add_argument("--trials", type=int, default=5, help="Trials per model (default 5).")
    p.add_argument("--mock", action="store_true",
                   help="Use the offline MockClient (no network).")
    p.add_argument("--build-only", action="store_true",
                   help="Author + validate only; skip examination.")
    p.add_argument("--resolve-models", action="store_true",
                   help="Fuzzy-resolve role slugs against OpenRouter /models and exit.")
    p.add_argument("--authoring-model",
                   help="Override the authoring OpenRouter slug.")
    p.add_argument("--max-workers", type=int, default=5,
                   help="Thread-pool size for trial fan-out (default 5).")
    p.add_argument("--render-submission", dest="render_submission",
                   help="Regenerate the submission package (submission.md + jsonl) "
                        "from an existing results.json and exit (no network).")
    return p


def _console_summary(result, *, examined: bool) -> None:
    """Print a friendly summary using rich if available, else plain text."""
    from .report import matrix_table, results_table

    try:
        from rich.console import Console
        from rich.panel import Panel

        console = Console()
        console.rule("[bold]alibaba_physics")
        console.print(f"Case: [cyan]{result.case_id or '(unknown)'}[/cyan]")
        console.print(f"Sub-questions kept: [green]{len(result.subquestions)}[/green]")
        for s, qa in zip(result.subquestions, result.qas):
            errs = [v for v in result.violations.get(s.source_func_name, [])
                    if v.severity == "error"]
            tag = "[green]OK[/green]" if not errs else f"[red]{len(errs)} errors[/red]"
            console.print(f"  - {s.source_func_name}: {qa.final_answer} "
                          f"({qa.answer_unit or 'dimensionless'}) {tag}")
        if examined:
            console.print(Panel(results_table(result.exams, tablefmt="simple"),
                                title="Per-question per-model"))
            console.print(Panel(matrix_table(result.exams, tablefmt="simple"),
                                title="Success matrix"))
            n_ok = sum(1 for q in result.exams if q.success)
            console.print(f"Validated (SUCCESS): [bold]{n_ok}/{len(result.exams)}[/bold]")
        console.print("Artifacts:")
        for name, path in result.artifacts.items():
            console.print(f"  - {name}: {path}")
    except Exception:
        print(f"Case: {result.case_id or '(unknown)'}")
        print(f"Sub-questions kept: {len(result.subquestions)}")
        if examined:
            print(results_table(result.exams, tablefmt="github"))
            print()
            print(matrix_table(result.exams, tablefmt="github"))
        print("Artifacts:")
        for name, path in result.artifacts.items():
            print(f"  - {name}: {path}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    role_overrides = {}
    if args.authoring_model:
        role_overrides["authoring"] = args.authoring_model
    cfg = load_config(role_overrides=role_overrides)

    # --render-submission: rebuild the submission package from a prior results.json.
    if args.render_submission:
        from .report import render_submission

        arts = render_submission(args.render_submission, args.out)
        print("Wrote submission artifacts:")
        for name, path in arts.items():
            print(f"  - {name}: {path}")
        return 0

    # --resolve-models: query OpenRouter /models and print the mapping, then exit.
    if args.resolve_models:
        mapping = resolve_models(cfg)
        if "_error" in mapping:
            print(f"Could not resolve models: {mapping['_error']['error']}", file=sys.stderr)
            return 2
        print("Role slug resolution against OpenRouter /models:")
        for role, info in mapping.items():
            mark = "exact" if info["exists"] else f"fuzzy->{info['best_match']} ({info['score']})"
            print(f"  - {role:10s} {info['configured']:32s} [{mark}]")
        return 0

    # Determine examine vs build-only and client wiring.
    want_examine = args.examine and not args.build_only
    authoring_client = None
    exam_client = None

    if args.mock:
        # Offline demo: author deterministically (no LLM) and let run_case build
        # a GT-aware SYNTHETIC exam client. Mock results are NOT real judgements.
        authoring_client = None
        exam_client = None
        print(
            "NOTE: --mock uses SYNTHETIC offline responses (no model is called). "
            "Set OPENROUTER_API_KEY and drop --mock for genuine stumping results.",
            file=sys.stderr,
        )
    elif cfg.has_api_key():
        try:
            authoring_client = OpenRouterClient(cfg)
            exam_client = authoring_client
        except Exception as exc:
            print(f"Failed to init OpenRouter client: {exc}", file=sys.stderr)
            authoring_client = None
            exam_client = None
    else:
        # No key and not mock -> build-only with a clear message.
        if want_examine:
            print(
                "OPENROUTER_API_KEY is not set and --mock was not given; "
                "falling back to BUILD-ONLY (no examination, deterministic authoring).",
                file=sys.stderr,
            )
        want_examine = False

    result = run_case(
        prompt=args.prompt,
        ideal=args.ideal,
        ground_truth=args.ground_truth,
        case_dir=args.case_dir,
        out_dir=args.out,
        examine=want_examine,
        trials=args.trials,
        mock=args.mock,
        authoring_client=authoring_client,
        exam_client=exam_client,
        cfg=cfg,
        max_workers=args.max_workers,
    )

    _console_summary(result, examined=result.examined)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
