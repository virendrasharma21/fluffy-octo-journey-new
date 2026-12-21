"""Reporting: per-question per-model results tables + output artifacts.

* :func:`results_table` — a per-question per-model table (Question, Model, Slug,
  Correct n/5, Accuracy %, Stumped n/5, Verdict).
* :func:`matrix_table` — a compact per-question matrix (Qwen / Gemini / ChatGPT
  accuracy + Success?).
* :func:`write_outputs` — writes ``accepted.jsonl`` (Alibaba dicts for SUCCESS
  questions), ``rejected.jsonl``, ``report.md`` (tables + per-trial detail),
  ``results.json`` (raw), and ``samples.jsonl`` (EVERY authored Q&A as an Alibaba
  training-guideline sample row + Qwen-stumping fields, emitted unconditionally).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tabulate import tabulate

from .domain_lookup import domain_fields
from .schema import AlibabaQA, ModelExam, QuestionExam

_RESULT_HEADERS = [
    "Question", "Model", "Slug", "Correct (n/N)", "Accuracy %", "Stumped (n/N)", "Verdict"
]
# Built per call from the roles that ACTUALLY ran -- see _matrix_headers(). The old module-level
# constant hardcoded "Gemini acc%" / "ChatGPT acc%", but the driver names its judge roles judge1,
# judge2, ... so a judge that ran five trials and failed showed "-" in both columns and appeared
# nowhere in report.md, while the verdict line said "no frontier model solved it" -- which reads as
# "no judge ran". That was a reporting bug independent of the judge lane being retired; with the
# lane off the table now degrades cleanly to Question + examined model + Success?.
def _matrix_headers(roles: list[str]) -> list[str]:
    return (["Question", "Examined model acc%"]
            + [f"{_display_role(r)} acc%" for r in roles] + ["Success?"])


def _short_q(qa: AlibabaQA, width: int = 40) -> str:
    """A short label for a question (source function or truncated text)."""
    label = qa.source_func_name or qa.question
    label = " ".join(label.split())
    return label if len(label) <= width else label[: width - 1] + "…"


def _verdict_for(role: str, exam: ModelExam, qexam: QuestionExam) -> str:
    if role == "qwen":
        return "STUMPED" if qexam.qwen_stumped_gate else "not stumped"
    return "solves" if qexam.solvable_by == role else "fails"


def _display_role(role: str) -> str:
    """Reader-facing label for an examine role. The subject slot is internally keyed
    ``qwen`` (the alibaba engine's historical subject name) but can serve ANY model
    (its real slug is shown alongside), so it is displayed as 'examined model'."""
    return "examined model" if role == "qwen" else role


def _rows_for_question(qexam: QuestionExam) -> list[list[Any]]:
    rows: list[list[Any]] = []
    qlabel = _short_q(qexam.qa)
    if qexam.qwen is not None:
        e = qexam.qwen
        rows.append([
            qlabel, _display_role("qwen"), e.slug,
            f"{e.correct_count}/{e.n_trials}", f"{e.accuracy_pct:.0f}",
            f"{e.stumped_count}/{e.n_trials}", _verdict_for("qwen", e, qexam),
        ])
    for role, e in qexam.others.items():          # whatever roles actually ran (judge1, judge2, ...)
        if e is None:
            continue
        rows.append([
            qlabel, role, e.slug,
            f"{e.correct_count}/{e.n_trials}", f"{e.accuracy_pct:.0f}",
            f"{e.stumped_count}/{e.n_trials}", _verdict_for(role, e, qexam),
        ])
    return rows


def results_table(exams: list[QuestionExam], *, tablefmt: str = "github") -> str:
    """Per-question per-model results table."""
    rows: list[list[Any]] = []
    for q in exams:
        rows.extend(_rows_for_question(q))
    if not rows:
        return "(no examined questions)"
    return tabulate(rows, headers=_RESULT_HEADERS, tablefmt=tablefmt)


def matrix_table(exams: list[QuestionExam], *, tablefmt: str = "github") -> str:
    """Compact per-question accuracy matrix with Success? flag."""
    # Column set = the union of roles that ran, in first-seen order. Empty when the judge lane is
    # retired, so the table is Question | examined model | Success?.
    roles: list[str] = []
    for q in exams:
        for r in q.others:
            if r not in roles:
                roles.append(r)
    rows: list[list[Any]] = []
    for q in exams:
        e_sub = q.qwen
        row: list[Any] = [_short_q(q.qa), f"{e_sub.accuracy_pct:.0f}" if e_sub else "-"]
        for r in roles:
            e = q.others.get(r)
            row.append(f"{e.accuracy_pct:.0f}" if e else "-")
        row.append("YES" if q.success else "no")
        rows.append(row)
    if not rows:
        return "(no examined questions)"
    return tabulate(rows, headers=_matrix_headers(roles), tablefmt=tablefmt)


def _trial_detail_md(qexam: QuestionExam) -> str:
    lines: list[str] = []
    exams: list[tuple[str, ModelExam]] = []
    if qexam.qwen:
        exams.append(("qwen", qexam.qwen))
    for role, e in qexam.others.items():          # whatever roles actually ran
        exams.append((role, e))
    for role, e in exams:
        lines.append(f"- **{_display_role(role)}** ({e.slug}) — {e.correct_count}/{e.n_trials} correct:")
        for t in e.trials:
            status = "correct" if t.correct else "stumped"
            val = "None" if t.extracted_value is None else f"{t.extracted_value}"
            err = f" err={t.error}" if t.error else ""
            lines.append(
                f"    - trial {t.trial_index}: extracted={val} -> {status}{err}"
            )
    return "\n".join(lines)


def build_report_md(
    exams: list[QuestionExam],
    *,
    case_id: str = "",
    examined: bool = True,
) -> str:
    """Assemble the full ``report.md`` content."""
    n = len(exams)
    n_success = sum(1 for q in exams if q.success)
    out: list[str] = []
    out.append(f"# Alibaba Physics — Examination Report")
    if case_id:
        out.append(f"\n**Case:** `{case_id}`")
    out.append(f"\n**Questions authored:** {n}")
    if examined:
        out.append(f"\n**Validated (SUCCESS):** {n_success} / {n}")
    out.append("\n## Success criterion")
    # State the criterion that ACTUALLY RAN. The frontier clause applies only when judge roles were
    # configured; the lane is retired and empty by default, and quoting it regardless told the
    # reader a cross-model check had gated the case when nothing of the sort had happened.
    _judges_ran = any(q.others for q in exams)
    if _judges_ran:
        out.append(
            "A question VALIDATES iff the examined model is stumped (accuracy < 60%, i.e. <= 2 of "
            "5 correct) AND at least one frontier model solves it (accuracy > 59%, i.e. >= 3 of 5 "
            "correct). Decimals graded by the 1% percent-error rule; integers/booleans require an "
            "exact match."
        )
    else:
        out.append(
            "No solvability judge lane ran (retired, opt-in), so a question VALIDATES on the "
            "SUBJECT STUMP GATE alone: the examined model is stumped (accuracy < 60%, i.e. <= 2 of "
            "5 correct). Nothing adjudicates the stump behind that -- legitimacy is enforced "
            "UPSTREAM, at GT build (regime / GT-integrity gates) and by the C-series audits during "
            "generation. Decimals graded by the 1% percent-error rule; integers/booleans require "
            "an exact match."
        )

    out.append("\n## Per-question per-model results\n")
    out.append(results_table(exams, tablefmt="github"))
    out.append("\n## Success matrix\n")
    out.append(matrix_table(exams, tablefmt="github"))

    out.append("\n## Per-trial detail\n")
    for q in exams:
        out.append(f"\n### {_short_q(q.qa, width=80)}")
        out.append(f"\n- **Question:** {q.qa.question}")
        out.append(f"- **Final answer (GT):** {q.qa.final_answer} "
                   f"(unit: {q.qa.answer_unit or 'dimensionless'}, kind: {q.qa.gt_kind})")
        out.append(f"- **Verdict:** {'SUCCESS' if q.success else 'rejected'} — {q.note}")
        if q.examined:
            out.append("\n" + _trial_detail_md(q))
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# Submission package — full Q&A pairs + stumping evidence
# --------------------------------------------------------------------------- #


def _alibaba_fields_md(qa: AlibabaQA) -> str:
    """Render one Q&A item with ALL Alibaba submission fields + solution steps."""
    primary = qa.disciplines[0] if qa.disciplines else "Physics"
    secondary = ", ".join(qa.disciplines[1:]) if len(qa.disciplines) > 1 else "(none)"
    key_points = ", ".join(qa.key_points) if qa.key_points else "(none)"
    lines = [
        f"- **Level:** {qa.level}",
        f"- **Primary Discipline:** {primary}",
        f"- **Secondary Discipline:** {secondary}",
        f"- **Key Points:** {key_points}",
        f"- **Question Type:** {qa.question_type}",
        "",
        "**Question**",
        "",
        qa.question.strip(),
        "",
    ]
    if qa.question_type == "mcq" and qa.options:
        lines.append("**Options**")
        lines.append("")
        for i, opt in enumerate(qa.options):
            lines.append(f"- {chr(ord('A') + i)}. {opt}")
        lines.append("")
    lines += [
        "**Solution Process**",
        "",
        qa.solution_process.strip(),
        "",
        f"**Final Answer:** {qa.final_answer}",
        f"**Answer Unit:** {qa.answer_unit or '(dimensionless)'}",
    ]
    return "\n".join(lines)


def build_submission_md(
    exams: list[QuestionExam],
    *,
    case_id: str = "",
    examined: bool = True,
) -> str:
    """A submission-ready document: every VALIDATED Q&A pair in full (all fields +
    numbered solution + final answer), each followed by its model-stumping
    evidence table. Non-submitted questions are listed with the reason."""
    validated = [q for q in exams if q.success]
    rejected = [q for q in exams if not q.success]

    out: list[str] = ["# Alibaba Physics — Submission Package"]
    if case_id:
        out.append(f"\n**Case:** `{case_id}`")
    out.append(f"\n**Validated Q&A pairs (ready for submission):** {len(validated)}")
    out.append(
        "\nEach validated pair below stumps the examined model (accuracy < 60%, i.e. it failed "
        "at least 3 of 5 independent trials) AND is solved by a frontier model "
        "(accuracy > 59%, i.e. at least 3 of 5 correct). Trials are graded by the "
        "1% percent-error rule for decimals and an exact match for integers/booleans."
    )

    for i, q in enumerate(validated, 1):
        out.append(f"\n---\n\n## Submission {i} — `{q.qa.source_func_name}`\n")
        out.append(_alibaba_fields_md(q.qa))
        out.append("\n**Model-stumping verification**\n")
        rows = _rows_for_question(q)
        out.append(tabulate(rows, headers=_RESULT_HEADERS, tablefmt="github"))
        if q.examined:
            out.append("\n<details><summary>Per-trial extracted answers</summary>\n")
            out.append(_trial_detail_md(q))
            out.append("\n</details>")

    if rejected:
        out.append("\n---\n\n## Not submitted (did not meet the stumping criteria)\n")
        if not examined:
            out.append("_(build-only run — no examination was performed.)_")
        for q in rejected:
            out.append(f"- **`{q.qa.source_func_name}`** — {q.note}")

    return "\n".join(out)


def render_submission(
    results_path: str | Path, out_dir: str | Path
) -> dict[str, str]:
    """Regenerate ALL artifacts (incl. ``submission.md``) from a prior
    ``results.json`` — no re-examination, no network. Lets you (re)build the
    submission package from a completed live run."""
    data = json.loads(Path(results_path).read_text(encoding="utf-8"))
    exams = [QuestionExam.model_validate(q) for q in data.get("questions", [])]
    return write_outputs(
        exams,
        out_dir,
        case_id=data.get("case_id", data.get("prompt_id", "")),
        examined=bool(data.get("examined", True)),
        ideal_response_md=data.get("ideal_response_md", ""),
    )


def pdf_sample_row(qexam: QuestionExam) -> dict[str, Any]:
    """One always-emitted Alibaba-guideline sample row + Qwen-stumping fields.

    Built at the :class:`QuestionExam` level (not on :class:`AlibabaQA`) because the
    stumping fields come from the examination result:

    * ``stumped_qwen``       — did Qwen fail the >=3/5 gate (``qwen_stumped_gate``);
    * ``qwen_stumped_count`` — how many of ``qwen_trials`` Qwen got wrong;
    * ``qwen_trials``        — the trial count N (``0`` when not examined).

    Emitted for EVERY authored Q&A regardless of whether it passed the stumping
    gate, so a question that did NOT stump Qwen >=3/5 is still recorded (with
    ``stumped_qwen=False``) — per the data-collection requirement. When the question
    was not examined (build-only / no client) ``qwen`` is ``None`` ->
    ``stumped_qwen=False`` and both counts ``0``.
    """
    row = qexam.qa.to_pdf_sample_dict()
    qwen = qexam.qwen
    row["stumped_qwen"] = bool(qexam.qwen_stumped_gate)
    row["qwen_stumped_count"] = int(qwen.stumped_count) if qwen is not None else 0
    row["qwen_trials"] = int(qwen.n_trials) if qwen is not None else 0
    return row


def _model_exam_trail(me: "ModelExam | None") -> dict | None:
    """Compact audit view of one ModelExam (the subject or a judge): aggregate counts + every
    trial's grade evidence (extracted value/unit, 1%-rule correct, unit-equivalence rescue, error)."""
    if me is None:
        return None
    return {
        "role": me.role,
        "n_trials": me.n_trials,
        "graded_count": me.graded_count,
        "error_count": me.error_count,
        "correct_count": me.correct_count,
        "stumped_count": me.stumped_count,
        "accuracy_pct": me.accuracy_pct,
        "trials": [
            {
                "trial_index": t.trial_index,
                "extracted_value": t.extracted_value,
                "extracted_unit": t.extracted_unit,
                "correct": t.correct,
                "stumped": t.stumped,
                "llm_unit_rescued": t.llm_unit_rescued,
                "rescue_reason": t.rescue_reason,
                "error": t.error,
                "implicit_passed": t.implicit_passed,
                "implicit_total": t.implicit_total,
            }
            for t in me.trials
        ],
    }


def _assemble_audits(exams: list[QuestionExam], audit_trail: dict | None) -> dict | None:
    """Build the consolidated ``audits`` object (or ``None`` when add_audits is off).

    Combines the GENERATION trail + the pre-examination EXAMINE provenance (question rephrase,
    ideal-response strip, latexify) supplied in ``audit_trail`` (read/collected by the orchestrator)
    with the per-trial GRADING trail extracted here from the examined ``QuestionExam`` objects.
    Shape: ``{"generation": {rounds:[...], ...}, "examine": {rephrase, ideal_strip, latexify,
    grading:[{final_answer, qwen, judges, success, ...}]}}``."""
    try:
        from .template_export import add_audits_enabled
        if not add_audits_enabled():
            return None
        grading = [
            {
                "final_answer": getattr(q.qa, "final_answer", ""),
                "judges": {r: _model_exam_trail(me) for r, me in (q.others or {}).items()},
                "mut_stumped_gate": bool(q.qwen_stumped_gate),
                "solvable_by": q.solvable_by,
                "success": bool(q.success),
                "examined": bool(q.examined),
            }
            for q in exams
        ]
        at = audit_trail or {}
        examine = dict(at.get("examine") or {})
        examine["grading"] = grading
        return {"generation": at.get("generation"), "examine": examine}
    except Exception:  # noqa: BLE001 - the audit trail must NEVER break reporting
        return None


def write_outputs(
    exams: list[QuestionExam],
    out_dir: str | Path,
    *,
    case_id: str = "",
    examined: bool = True,
    ideal_response_md: str = "",
    audit_trail: dict | None = None,
) -> dict[str, str]:
    """Write accepted.jsonl, rejected.jsonl, report.md, results.json, submission.md,
    and samples.jsonl (every authored Q&A as a guideline sample + stumping fields).

    ``ideal_response_md`` is the VERBATIM golden answer (the case dir's
    ``ideal_response.md``); it is embedded in ``results.json`` so the raw results
    carry the full step-by-step gold solution, not merely the final-answer value.

    Returns a mapping of artifact name -> absolute path written.
    """
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Optional LLM LaTeX-format pass (formatting ONLY; content-preserving guard,
    # original kept on any mismatch). Per the requested scope it is applied to
    # results.json + the <case_id>.json template (-> stumped_v1.json) ONLY, and ONLY
    # to the GOLD answer keys: the QUESTION (qa.question) and the SOLUTION (the gold
    # ideal_response broken into 'Step N:' blocks, THEN latexified). It never touches
    # the verbatim MODEL responses (qwen.trials[].raw_text), nor the samples /
    # accepted / model_responses artifacts. Gated by ALIBABA_LATEXIFY + an API key.
    latex_fields: list[dict[str, str] | None] = [None] * len(exams)
    try:
        from .latexify import latexify_enabled, latexify_text
        from .normalize import normalize_text as _norm
        from .template_export import _deterministic_solution_steps, _resolve_answer_unit
        if latexify_enabled():
            for i, q in enumerate(exams):
                steps = _deterministic_solution_steps(
                    ideal_response_md, final_answer=q.qa.final_answer,
                    answer_unit=_resolve_answer_unit(q.qa),
                )
                # _norm so results.json matches the template (which also normalizes).
                latex_fields[i] = {
                    "question": _norm(latexify_text(q.qa.question, enable=True)["text"]),
                    "solution": _norm(latexify_text(steps, enable=True)["text"]),
                }
    except Exception:  # noqa: BLE001 - never break reporting on the format pass
        pass

    accepted_path = out / "accepted.jsonl"
    rejected_path = out / "rejected.jsonl"
    report_path = out / "report.md"
    results_path = out / "results.json"

    # accepted / rejected JSONL (Alibaba dicts)
    with accepted_path.open("w", encoding="utf-8") as fa, \
            rejected_path.open("w", encoding="utf-8") as fr:
        for q in exams:
            row = {"case_id": case_id, **q.qa.to_alibaba_jsonl_dict()}
            line = json.dumps(row, ensure_ascii=False)
            if q.success or (not examined):
                # When not examined (build-only), nothing is "accepted" by the
                # stumping gate; we still record build-only items as rejected so
                # the success contract is never falsely satisfied.
                if q.success:
                    fa.write(line + "\n")
                else:
                    fr.write(line + "\n")
            else:
                fr.write(line + "\n")

    # results.json (raw). ``ideal_response_md`` is the verbatim golden answer so the
    # raw results carry the full gold derivation, not just qa.final_answer / the
    # decomposed qa.solution_process stub.
    q_dumps = [json.loads(q.model_dump_json()) for q in exams]
    for i, lf in enumerate(latex_fields):
        if lf and isinstance(q_dumps[i].get("qa"), dict):
            # Only the gold answer keys are LaTeX-formatted; qwen.trials[].raw_text
            # (the model responses) are left verbatim.
            q_dumps[i]["qa"]["question"] = lf["question"]
            q_dumps[i]["qa"]["solution_process"] = lf["solution"]
    # Per-case taxonomy: constant domain="physics" + the source function's corpus
    # domain -> subdomain and corpus subdomain -> tertiary_domain (comma-joined),
    # plus graduate_level (PHD/GRAD) when ALIBABA_DOMAIN_EDC_LEVEL is on -- stamped
    # here at creation so results.json never depends on the later annotate sweep
    # (_augment_results_json) reaching it to carry a level.
    _dom = domain_fields(exams[0].qa.source_func_name if exams else "")
    # Responsible-AI audit trail (--add-audits / ALIBABA_ADD_AUDITS): assemble the combined
    # generation + examine trail (by round + step) and attach it to results.json (here) + the
    # <case_id>.json template (-> stumped.json) below. Off => None (no `audits` key at all).
    audits = _assemble_audits(exams, audit_trail)
    raw = {
        "case_id": case_id,
        **_dom,                      # domain, subdomain, tertiary_domain [, graduate_level]
        "ideal_response_md": ideal_response_md,  # verbatim gold (reference)
        "examined": examined,
        "n_questions": len(exams),
        "n_success": sum(1 for q in exams if q.success),
        "questions": q_dumps,
    }
    if audits is not None:
        raw["audits"] = audits
    results_path.write_text(json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8")

    # report.md
    report_path.write_text(
        build_report_md(exams, case_id=case_id, examined=examined), encoding="utf-8"
    )

    # submission.md — full Q&A pairs (all fields + steps) + stumping evidence.
    submission_path = out / "submission.md"
    submission_path.write_text(
        build_submission_md(exams, case_id=case_id, examined=examined),
        encoding="utf-8",
    )

    # samples.jsonl — EVERY authored Q&A as an Alibaba training-guideline sample row
    # plus the Qwen-stumping fields, written UNCONDITIONALLY (so a sample that did NOT
    # stump Qwen >=3/5 is still emitted, with stumped_qwen=False). This is the
    # submission-format deliverable; accepted/rejected above stay success-gated.
    sample_rows = [{"case_id": case_id, **pdf_sample_row(q)} for q in exams]
    samples_path = out / "samples.jsonl"
    with samples_path.open("w", encoding="utf-8") as fs:
        for row in sample_rows:
            fs.write(json.dumps(row, ensure_ascii=False) + "\n")
    # samples.json — the SAME rows, pretty-printed (one key per line) for human
    # viewing. The .jsonl stays the compact machine/submission format.
    samples_pretty_path = out / "samples.json"
    samples_pretty_path.write_text(
        json.dumps(sample_rows, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    artifacts = {
        "accepted": str(accepted_path),
        "rejected": str(rejected_path),
        "report": str(report_path),
        "results": str(results_path),
        "submission": str(submission_path),
        "samples": str(samples_path),
        "samples_pretty": str(samples_pretty_path),
    }

    # model_responses.md — exact prompt + every trial's raw response (examined only).
    responses_path = write_model_responses(exams, out)
    if responses_path:
        artifacts["model_responses"] = responses_path

    # <case_id>.json — the Alibaba labs template-format file for this case (Part 1
    # of plan_to_make_like_tamplate.md). GT / final answer / model responses are
    # copied deterministically; only the non-scored taxonomy fields and the
    # presentation of solution_process may be opus-enriched (gated, off by default).
    # Wrapped so a template-export hiccup never breaks the core reporting artifacts.
    if case_id:
        try:
            from .template_export import write_template_file

            gt: dict[str, Any] = {}
            gt_path = out / "ground_truth.json"
            if gt_path.exists():
                try:
                    gt = json.loads(gt_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    gt = {}
            _lf0 = latex_fields[0] if latex_fields else None
            tpl = write_template_file(
                exams, out, case_id=case_id,
                ideal_response_md=ideal_response_md, gt=gt,
                question_override=(_lf0 or {}).get("question"),
                solution_override=(_lf0 or {}).get("solution"),
                audits=audits,
            )
            if tpl:
                artifacts["template"] = tpl
        except Exception:  # noqa: BLE001 - never fail reporting on template export
            pass

    return artifacts


def write_model_responses(exams: list[QuestionExam], out_dir: str | Path) -> str:
    """Write a human-readable ``model_responses.md`` capturing, per EXAMINED Q&A, the
    EXACT prompt sent to every trial and each trial's raw response + extracted value +
    correct/stumped verdict (Qwen first, then any judge roles).

    Returns the path written, or ``""`` when nothing was examined (build-only). Lets
    you read exactly what the model received and answered, beside the analysis."""
    examined = [q for q in exams if q.examined and (q.qwen or q.others)]
    if not examined:
        return ""
    # Imported here (not at module top) to avoid any import cycle with examine.
    from .examine import _EXAM_SYSTEM, _exam_user_prompt

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    lines: list[str] = ["# Model responses", ""]
    for q in examined:
        lines.append(
            f"## `{q.qa.source_func_name}` — final answer (GT) {q.qa.final_answer} "
            f"(unit: {q.qa.answer_unit or 'dimensionless'})"
        )
        lines.append("")
        lines.append("### Exact prompt sent to every trial")
        lines.append("")
        lines.append("**System:**")
        lines.append("")
        lines.append("```text")
        lines.append(_EXAM_SYSTEM)
        lines.append("```")
        lines.append("")
        lines.append("**User:**")
        lines.append("")
        lines.append("```text")
        lines.append(_exam_user_prompt(q.qa))
        lines.append("```")
        roles: list[tuple[str, ModelExam]] = []
        if q.qwen is not None:
            roles.append(("qwen", q.qwen))
        for role, ex in q.others.items():
            roles.append((role, ex))
        for role, ex in roles:
            lines.append("")
            lines.append(
                f"### {_display_role(role)} ({ex.slug}) — {ex.correct_count}/{ex.n_trials} correct, "
                f"{ex.stumped_count}/{ex.n_trials} stumped"
            )
            for t in ex.trials:
                verdict = "CORRECT" if t.correct else "STUMPED"
                ev = "None" if t.extracted_value is None else str(t.extracted_value)
                wp = f" | waypoints {t.implicit_passed}/{t.implicit_total}" if t.implicit_total else ""
                err = f" | error: {t.error}" if t.error else ""
                lines.append("")
                lines.append(f"#### Trial {t.trial_index} — {verdict} (extracted: {ev}){wp}{err}")
                lines.append("")
                lines.append((t.raw_text or "").strip() or "_(no response)_")
    path = out / "model_responses.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)
