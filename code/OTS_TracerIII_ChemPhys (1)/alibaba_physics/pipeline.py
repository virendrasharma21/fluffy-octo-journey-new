"""End-to-end orchestration: decompose -> author -> validate -> (examine) -> report."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .author import author_question
from .config import AppConfig, load_config
from .decompose import decompose
from .examine import examine_question
from .latex_rules import Violation, validate_alibaba
from .report import write_outputs
from .schema import AlibabaQA, QuestionExam, SubQuestion

# Candidate filenames when auto-discovering the three inputs in a case dir.
_PROMPT_NAMES = ["prompt.md", "prompt.txt"]
_IDEAL_NAMES = ["ideal_response.md", "response.md", "ideal.md"]
_GT_NAMES = ["ground_truth.json", "groundtruth.json", "gt.json"]


@dataclass(slots=True)
class CasePaths:
    """Resolved paths to the three case inputs."""

    prompt: Path
    ideal: Path
    ground_truth: Path

    def exists(self) -> bool:
        return self.prompt.exists() and self.ideal.exists() and self.ground_truth.exists()


@dataclass(slots=True)
class CaseResult:
    """Result of running one case end-to-end."""

    case_id: str
    subquestions: list[SubQuestion]
    qas: list[AlibabaQA]
    violations: dict[str, list[Violation]] = field(default_factory=dict)
    exams: list[QuestionExam] = field(default_factory=list)
    artifacts: dict[str, str] = field(default_factory=dict)
    examined: bool = False


def _find_first(case_dir: Path, names: list[str]) -> Path | None:
    for n in names:
        p = case_dir / n
        if p.exists():
            return p
    return None


def resolve_case_paths(
    *,
    prompt: str | Path | None = None,
    ideal: str | Path | None = None,
    ground_truth: str | Path | None = None,
    case_dir: str | Path | None = None,
) -> CasePaths:
    """Resolve the three inputs from explicit paths or by scanning ``case_dir``."""
    if case_dir is not None:
        cd = Path(case_dir)
        p = Path(prompt) if prompt else _find_first(cd, _PROMPT_NAMES)
        i = Path(ideal) if ideal else _find_first(cd, _IDEAL_NAMES)
        g = Path(ground_truth) if ground_truth else _find_first(cd, _GT_NAMES)
        if p is None or i is None or g is None:
            missing = [
                name for name, val in
                (("prompt", p), ("ideal_response", i), ("ground_truth", g))
                if val is None
            ]
            raise FileNotFoundError(
                f"Could not auto-find {missing} in case dir {cd}."
            )
        return CasePaths(p, i, g)
    if prompt and ideal and ground_truth:
        return CasePaths(Path(prompt), Path(ideal), Path(ground_truth))
    raise ValueError(
        "Provide either case_dir, or all of prompt/ideal/ground_truth."
    )


def run_case(
    *,
    prompt: str | Path | None = None,
    ideal: str | Path | None = None,
    ground_truth: str | Path | None = None,
    case_dir: str | Path | None = None,
    out_dir: str | Path | None = None,
    examine: bool = False,
    trials: int = 5,
    mock: bool = False,
    authoring_client: Any | None = None,
    exam_client: Any | None = None,
    cfg: AppConfig | None = None,
    max_workers: int = 5,
    judge_roles: tuple[str, ...] | list[str] = (),
    audit_trail: dict | None = None,
) -> CaseResult:
    """Run one Tracer case through the Alibaba pipeline.

    Args:
        prompt / ideal / ground_truth: Explicit input paths (or use ``case_dir``).
        case_dir: A directory containing the three inputs (auto-discovered).
        out_dir: Where to write artifacts (defaults to config ``out_dir``).
        examine: If True, run the model-stumping battery.
        trials: Independent trials per model.
        mock: Build/examine with the offline MockClient.
        authoring_client: Client for authoring (``None`` -> deterministic
            fallback unless one is constructed from config when a key exists).
        exam_client: Client for examination (defaults to ``authoring_client`` or
            a freshly built client).
        cfg: A preloaded :class:`AppConfig` (else loaded from defaults).
        judge_roles: RETIRED LANE, opt-in and empty by default. Ordered judge/frontier role names forwarded to
            :func:`examine.examine_question` (empty = no judges, Qwen-only).

    Returns:
        A :class:`CaseResult`.
    """
    config = cfg or load_config()
    paths = resolve_case_paths(
        prompt=prompt, ideal=ideal, ground_truth=ground_truth, case_dir=case_dir
    )

    # 1) decompose
    subs = decompose(paths.prompt, paths.ideal, paths.ground_truth)
    case_id = subs[0].case_id if subs else ""

    # 2) author
    qas: list[AlibabaQA] = [author_question(s, client=authoring_client) for s in subs]

    # 2b) Deterministic authoring (no LLM client) rebuilds the question from the
    # decomposed sub-question's shared_givens, which can DROP parameters the
    # decomposer did not capture — yielding an INCOMPLETE question (e.g. missing the
    # input numbers). For a single-question (split) dir authored deterministically,
    # use the dir's self-contained prompt.md VERBATIM as the question, so the model
    # is tested on — and the emitted sample records — the COMPLETE problem. (With an
    # LLM authoring client we trust its self-contained restatement instead.)
    if authoring_client is None and len(qas) == 1:
        try:
            _full_prompt = paths.prompt.read_text(encoding="utf-8").strip()
        except OSError:
            _full_prompt = ""
        if _full_prompt:
            qas[0].question = _full_prompt

    # 3) validate
    violations: dict[str, list[Violation]] = {}
    for s, qa in zip(subs, qas):
        violations[s.source_func_name] = validate_alibaba(qa)

    # 4) examine (optional)
    exams: list[QuestionExam] = []
    did_examine = False
    if examine:
        client = exam_client or authoring_client
        if mock:
            # Offline demo: a GT-aware SYNTHETIC client so the full
            # examine -> grade -> report -> accept path runs with no network.
            from .demo import build_demo_client
            client = build_demo_client(config, qas, trials)
        if client is not None:
            did_examine = True
            thr = config.thresholds
            # Subject-only early-stop: abandon a case after the first `early_stop_after` trials when
            # it was stumped in <= `early_stop_max_stumps` of them (the remaining trials never run).
            # 0 = disabled. Threaded via thresholds so run_orchestration's signature is untouched.
            _es_after = thr.early_stop_after if getattr(thr, "early_stop_enabled", False) else 0
            for qa in qas:
                qexam = examine_question(
                    qa, client,
                    trials=trials,
                    max_workers=max_workers,
                    tol_pct=thr.tol_pct,
                    int_eps=thr.int_eps,
                    integer_grading=thr.integer_grading,
                    judge_roles=judge_roles,
                    early_stop_after=_es_after,
                    early_stop_max_stumps=getattr(thr, "early_stop_max_stumps", 0),
                )
                exams.append(qexam)
        else:
            for qa in qas:
                exams.append(QuestionExam(qa=qa, examined=False,
                                          note="Not examined (no client)."))
    else:
        for qa in qas:
            exams.append(QuestionExam(qa=qa, examined=False, note="Build-only."))

    # 5) report — carry the VERBATIM golden answer (this dir's ideal_response.md) into
    # the raw results so results.json holds the full step-by-step gold solution, not
    # just qa.final_answer.
    try:
        ideal_response_md = paths.ideal.read_text(encoding="utf-8")
    except OSError:
        ideal_response_md = ""
    target_out = Path(out_dir) if out_dir else Path(config.out_dir)
    artifacts = write_outputs(
        exams, target_out, case_id=case_id, examined=did_examine,
        ideal_response_md=ideal_response_md, audit_trail=audit_trail,
    )

    return CaseResult(
        case_id=case_id,
        subquestions=subs,
        qas=qas,
        violations=violations,
        exams=exams,
        artifacts=artifacts,
        examined=did_examine,
    )
