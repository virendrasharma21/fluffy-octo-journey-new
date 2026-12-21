"""Split a multi-question Tracer RLVR physics case into N standalone single-question
case directories, then optionally run the existing pipeline per directory.

A Tracer "case" bundles several sub-questions behind one shared declaration /
bench log / reference block.  The downstream :mod:`alibaba_physics` pipeline,
however, authors and examines ONE question at a time.  This module materializes
that 1:1 view on disk: it carves the shared context out of ``prompt.md`` /
``ideal_response.md`` and emits, per kept ground-truth step, a self-contained
case directory ``<case_id>_<v>/`` that looks exactly as though it were authored
on its own:

* ``prompt.md`` — the full shared context verbatim, with the WHOLE numbered list
  replaced by ONLY this one question, renumbered to ``1.`` (and any trailing
  ``suffix`` such as a figure reference preserved).
* ``ideal_response.md`` — the shared Declaration prefix verbatim, then this
  step's ``Part N`` section with its heading renumbered to ``Part 1``.
* ``ground_truth.json`` — a one-step ground truth carrying the step verbatim.
* ``figures/`` — copied from the source case when present, so each split dir is
  self-contained even if its prompt keeps a figure reference.

``run_orchestration`` then drives :func:`alibaba_physics.pipeline.run_case` over
each split directory (``case_dir == out_dir``) so every dir also gets its own
``accepted.jsonl`` / ``rejected.jsonl`` / ``submission.md`` / ``report.md`` /
``results.json``.

The numbered-question block is located ROBUSTLY (independent of the section
heading) because some cases — e.g. ``case_3`` whose heading is "Reference
quantities to enter" — are not recognized by :mod:`decompose`'s heading list.
:func:`_find_question_block` reuses ``decompose._split_numbered_parts``'s marker
pattern, groups consecutive markers into runs, and picks the run that starts at
1 with the expected length.

Ground truth is never regenerated here — every split dir's ``steps[0]`` is the
upstream step copied verbatim (CLAUDE.md invariant 1).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from . import decompose as _decompose
from .decompose import (
    _extract_ideal_parts,
    _load_gt,
    _read_text,
    _should_drop,
)

# --- Engine interface (single integration point) ----------------------------------------------
# The general-case pipeline loads an examine ENGINE from THIS module ALONE
# (tracer_process/.../pipeline_physics_general.py::_import_examine_engine, selected by the config
# key examine.engine_orchestrator = "<engine_package>.orchestrator"). So the orchestrator is the
# ONE file that must expose the whole interface the pipeline needs, regardless of which submodule
# actually defines each symbol -- re-export them here (an engine is a black box behind its
# orchestrator). To build a new engine, mirror THIS block in <yourpkg>/orchestrator.py.
from .template_export import (  # noqa: F401  (re-export -- the engine interface)
    _call_opus,
    append_case_from_folder,
    examine_candidate,
)
from .openrouter import Step1bRoutineClient  # noqa: F401  (re-export)
from ._concurrency import CappedModelClient, set_max_concurrent  # noqa: F401  (re-export)
from .config import load_config, RoleConfig  # noqa: F401  (re-export)

# Default destination for the split single-question case directories.
_DEFAULT_OUT_ROOT = "C:/Users/ISR831/Documents/git/tracer-iii/alibaba_physics_examples"

# Start-of-line numbered marker — the SAME pattern decompose._split_numbered_parts
# uses (optional leading spaces, one+ digits, then '.' or ')', then whitespace).
_MARKER_RE = re.compile(r"(?m)^[ \t]*(\d+)[.)]\s+")

# Lines that end the numbered-question block: a markdown heading, an image,
# a horizontal rule, or a markdown bold-link (e.g. "**[Figure 1](...)**").
_BLOCK_END_RE = re.compile(r"(?m)^[ \t]*(?:#|!\[|---|\*\*\[)")

# Ideal "Part N" heading line (mirrors decompose._extract_ideal_parts): start of
# line, optional leading #/* and spaces, the word Part, a number, rest of line.
_PART_HEADING_RE = re.compile(r"(?im)^[#*\s]*Part\s+(\d+)\b[^\n]*$")


# --------------------------------------------------------------------------- #
# 1) Robust numbered-question block finder
# --------------------------------------------------------------------------- #


def _find_question_block(
    prompt_text: str, n_expected: int
) -> tuple[str, list[str], str]:
    """Split ``prompt_text`` into ``(prefix, items, suffix)`` around the numbered
    question list, independent of any section heading.

    Algorithm:
      * Find every start-of-line numbered marker.
      * Group consecutive markers into runs where each marker number is exactly
        one greater than the previous.
      * Choose the run that starts at number 1 and whose length equals
        ``n_expected``; if none, choose the longest run.
      * ``prefix`` = everything up to the start of the first chosen marker's
        line.  Each item spans from its marker end to the next chosen marker's
        line start (the last item runs to the block end).  Items are stripped.
      * The block end is the earliest position AFTER the last marker of a line
        beginning with ``#``, ``![``, ``---`` or a markdown bold-link, or end of
        text.  ``suffix`` is ``prompt_text`` from the block end to the end.

    Returns ``(prefix, items, suffix)``; ``len(items)`` == number of chosen
    markers (== ``n_expected`` for a clean case).  When no markers exist at all,
    returns ``(prompt_text, [], "")``.
    """
    markers = list(_MARKER_RE.finditer(prompt_text))
    if not markers:
        return prompt_text, [], ""

    # Group consecutive markers into ascending-by-one runs.
    runs: list[list[re.Match[str]]] = []
    current: list[re.Match[str]] = []
    prev_num: int | None = None
    for m in markers:
        num = int(m.group(1))
        if prev_num is not None and num == prev_num + 1:
            current.append(m)
        else:
            current = [m]
            runs.append(current)
        prev_num = num

    # Choose: a run starting at 1 with length == n_expected, else the longest
    # (ties broken by the earliest such run).
    chosen: list[re.Match[str]] | None = None
    for run in runs:
        if int(run[0].group(1)) == 1 and len(run) == n_expected:
            chosen = run
            break
    if chosen is None:
        chosen = max(runs, key=len)

    # The line start of a marker = back up from match start over the (optional)
    # leading spaces/tabs already consumed by the marker, i.e. the match start IS
    # the line start because the pattern anchors at "^[ \t]*".
    first_line_start = chosen[0].start()
    prefix = prompt_text[:first_line_start]

    # Block end: the first block-terminator line AFTER the last marker, else EOT.
    last_marker_end = chosen[-1].end()
    end_match = _BLOCK_END_RE.search(prompt_text, last_marker_end)
    block_end = end_match.start() if end_match else len(prompt_text)
    suffix = prompt_text[block_end:]

    items: list[str] = []
    for idx, m in enumerate(chosen):
        start = m.end()
        if idx + 1 < len(chosen):
            end = chosen[idx + 1].start()
        else:
            end = block_end
        items.append(prompt_text[start:end].strip())

    return prefix, items, suffix


# --------------------------------------------------------------------------- #
# 2) Ideal-response splitter (shared prefix + per-part heading line + body)
# --------------------------------------------------------------------------- #


class _IdealPart:
    """One ``Part N`` section of the ideal response: its heading line and body."""

    __slots__ = ("number", "heading", "body")

    def __init__(self, number: int, heading: str, body: str) -> None:
        self.number = number
        self.heading = heading
        self.body = body


def _split_ideal(ideal_text: str) -> tuple[str, dict[int, _IdealPart]]:
    """Split the ideal response into ``(prefix, parts)``.

    ``prefix`` is the text before the FIRST ``Part N`` heading (the shared
    Declaration / setup).  ``parts`` maps the part number to an :class:`_IdealPart`
    carrying the FULL heading line and the body (reusing
    ``decompose._extract_ideal_parts`` for the bodies).
    """
    bodies = _extract_ideal_parts(ideal_text)
    matches = list(_PART_HEADING_RE.finditer(ideal_text))

    if not matches:
        return ideal_text, {}

    # Prefix = text before the first heading LINE.  The match may begin at the
    # newline preceding "###" (because "\s*" in the pattern consumes it), so anchor
    # on the actual line start.
    first_line_start = ideal_text.rfind("\n", 0, matches[0].end())
    # rfind gives the last newline at-or-before the heading; the heading line
    # begins just after it.  If the heading is at the very start, use 0.
    line_start_pos = ideal_text.rfind("\n", 0, matches[0].start() + 1)
    prefix = ideal_text[: line_start_pos if line_start_pos != -1 else 0]

    parts: dict[int, _IdealPart] = {}
    for m in matches:
        num = int(m.group(1))
        # Heading line = from its line start to end-of-line.
        ls = ideal_text.rfind("\n", 0, m.end())
        ls = ls + 1 if ls != -1 else 0
        le = ideal_text.find("\n", m.end())
        le = le if le != -1 else len(ideal_text)
        heading = ideal_text[ls:le].strip()
        parts[num] = _IdealPart(num, heading, bodies.get(num, ""))

    return prefix.rstrip(), parts


def _renumber_part_heading(heading: str) -> str:
    """Rewrite the first ``Part <digits>`` in a heading line to ``Part 1``."""
    return re.sub(r"(?i)Part\s+\d+", "Part 1", heading, count=1)


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #


def _ensure_trailing_newline(text: str) -> str:
    return text if text.endswith("\n") else text + "\n"


def _resolve_prompt_path(prompt: str | Path) -> Path | None:
    """Return the filesystem path of ``prompt`` if it is a real file, else None."""
    if isinstance(prompt, Path):
        return prompt if prompt.exists() else None
    s = str(prompt)
    if "\n" not in s and len(s) < 400:
        p = Path(s)
        try:
            if p.exists():
                return p
        except OSError:
            return None
    return None


def _build_prompt_md(prefix_p: str, item_text: str, suffix_p: str) -> str:
    """Assemble a single-question prompt: shared prefix + one renumbered question
    (+ preserved suffix)."""
    head = _ensure_trailing_newline(prefix_p)
    body = f"1. {item_text.strip()}"
    suffix = suffix_p.strip()
    if suffix:
        out = f"{head}{body}\n\n{suffix}\n"
    else:
        out = f"{head}{body}\n"
    return out


def _build_ideal_md(prefix_i: str, part: _IdealPart | None, fallback_note: str) -> str:
    """Assemble a single-question ideal response: shared Declaration prefix +
    this step's Part section (renumbered to Part 1)."""
    base = prefix_i.rstrip()
    if part is None:
        note = fallback_note.strip()
        return f"{base}\n\n{note}\n" if base else f"{note}\n"
    heading = _renumber_part_heading(part.heading)
    body = part.body.strip()
    if base:
        return f"{base}\n\n{heading}\n{body}\n"
    return f"{heading}\n{body}\n"


def _build_ground_truth(case_id: str, v: int, step: dict[str, Any],
                        src_gt: dict[str, Any] | None = None) -> dict[str, Any]:
    """A one-step ground truth for split case ``<case_id>_<v>`` carrying ``step``
    verbatim.

    ``asked_component`` is carried over from the SOURCE ground truth when this step is the
    marked one: the marker declares that a multi-output step asks a single terminal
    component (§3b), and every consumer downstream of the split -- the question counters,
    the decompose binding's parity check, the worked-arithmetic checker -- reads it off the
    split dir's ground_truth.json. Rebuilding that file without the marker would silently
    turn a legitimate one-question case back into an N-component "multi-question" case.
    """
    out: dict[str, Any] = {
        "case_id": f"{case_id}_{v}",
        "n_steps": 1,
        "execution_order": [str(step.get("equation_id", ""))],
        "inputs": dict(step.get("inputs_used") or {}),
        "steps": [step],
    }
    ac = (src_gt or {}).get("asked_component") or {}
    if ac.get("verified") and (
            str(ac.get("equation_id") or "") == str(step.get("equation_id") or "")
            or str(ac.get("func_name") or "") == str(step.get("func_name") or "")):
        out["asked_component"] = dict(ac)
    return out


# --------------------------------------------------------------------------- #
# 3) split_case
# --------------------------------------------------------------------------- #


def split_case(
    prompt: str | Path,
    ideal: str | Path,
    ground_truth: str | Path | dict[str, Any] | None = None,
    out_root: str | Path = _DEFAULT_OUT_ROOT,
    *,
    case_id: str | None = None,
    all_questions: bool = False,
    copy_figures: bool = True,
) -> list[Path]:
    """Split one multi-question case into standalone single-question case dirs.

    When the case has exactly one step (``ground_truth["steps"]`` length 1), the
    source ``prompt.md`` / ``ideal_response.md`` ARE already the single-question
    case, so they are copied VERBATIM -- no question-block / Part-N parsing and no
    "Determine the {computes}" / "This question asks for the {computes}" fallback
    (which would leak the step's internal label into user-facing text). Cases with
    two or more steps are split per numbered question as before.

    Args:
        prompt: Path to (or raw text of) ``prompt.md``.
        ideal: Path to (or raw text of) ``ideal_response.md``.
        ground_truth: Path / raw JSON / dict of ``ground_truth.json``.  When
            ``None``, auto-discovered as ``ground_truth.json`` beside ``prompt``.
        out_root: Parent directory for the created ``<case_id>_<v>`` dirs.
        case_id: Overrides ``ground_truth["case_id"]`` for naming.
        all_questions: Keep every step (skip the ALWAYS-DROP policy) when True.
        copy_figures: Copy a sibling ``figures/`` dir into each split dir.

    Returns:
        The created directories (one per kept question), in step order.
    """
    prompt_text = _read_text(prompt)
    ideal_text = _read_text(ideal)

    prompt_path = _resolve_prompt_path(prompt)
    if ground_truth is None and prompt_path is not None:
        candidate = prompt_path.parent / "ground_truth.json"
        ground_truth = candidate if candidate.exists() else None
    gt = _load_gt(ground_truth)

    resolved_case_id = case_id or str(gt.get("case_id", "")) or "case"
    steps: list[dict[str, Any]] = list(gt.get("steps", []))
    n_steps = len(steps)

    # make_question_multistep: a VERIFIED multistep case has N chained GT steps but ONE
    # revealed question (the chain's sink) -- the source prompt/ideal ARE already that single
    # question, so copy them VERBATIM into ONE dir whose ground truth carries the SINK step
    # only (grading = the final value). The interior steps are hidden waypoints the solver
    # must reconstruct; they are deliberately NOT split into their own dirs (all_questions
    # does not override this -- the prompt has no per-step questions to split out).
    ms = gt.get("multistep") or {}
    if ms.get("verified") and steps:
        sink_id = str(ms.get("sink_equation_id") or "")
        sink_fn = str(ms.get("sink_func") or "")
        sink = next(
            (s for s in steps
             if (sink_id and str(s.get("equation_id") or "") == sink_id)
             or (sink_fn and str(s.get("func_name") or "") == sink_fn)),
            None,
        )
        if sink is None:
            raise ValueError(
                f"multistep marker names sink {(sink_fn or sink_id)!r} but ground_truth.steps "
                f"carries no such step (case {resolved_case_id})")
        if not all_questions:
            drop, _reason = _should_drop(sink)
            if drop:
                return []
        out_dir = Path(out_root) / f"{resolved_case_id}_1"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "prompt.md").write_text(prompt_text, encoding="utf-8")
        (out_dir / "ideal_response.md").write_text(ideal_text, encoding="utf-8")
        gt_v = _build_ground_truth(resolved_case_id, 1, sink, gt)
        gt_v["multistep"] = dict(ms)  # traceability: the stumped entry keeps its chain contract
        (out_dir / "ground_truth.json").write_text(
            json.dumps(gt_v, indent=2), encoding="utf-8")
        if copy_figures:
            _src_prompt = _resolve_prompt_path(prompt)
            if _src_prompt is not None:
                src_figures = _src_prompt.parent / "figures"
                if src_figures.is_dir():
                    shutil.copytree(src_figures, out_dir / "figures", dirs_exist_ok=True)
        return [out_dir]

    prefix_p, items_p, suffix_p = _find_question_block(prompt_text, n_steps)
    prefix_i, parts_i = _split_ideal(ideal_text)

    out_root_path = Path(out_root)

    created: list[Path] = []
    v = 0
    for i, step in enumerate(steps):
        if not all_questions:
            drop, _reason = _should_drop(step)
            if drop:
                continue
        v += 1

        if n_steps == 1:
            # Single-question case: the source prompt/ideal ALREADY are exactly this
            # one question, so copy them VERBATIM. Skip the question-block / Part-N
            # parsing and -- crucially -- the "Determine the {computes}" / "This
            # question asks for the {computes}" fallback, which would otherwise leak
            # the step's internal label into the user-facing text whenever the source
            # does not use the bare-"1." / "Part N" conventions. (The physics factory
            # marks its question "**Q1.**" and structures the ideal with "## section"
            # headings, so the parsers find nothing and every single-step case would
            # pick up that fallback.) Multi-question cases still split via the parsers.
            prompt_v = prompt_text
            ideal_v = ideal_text
        else:
            # Prompt item for this original index (fall back to the step's computes).
            if i < len(items_p) and items_p[i].strip():
                item_text = items_p[i]
            else:
                computes = str(step.get("computes", "")) or str(step.get("func_name", ""))
                item_text = f"Determine the {computes}." if computes else "Determine the requested quantity."
            prompt_v = _build_prompt_md(prefix_p, item_text, suffix_p)

            # Ideal part for this original index (1-based Part numbering).
            part = parts_i.get(i + 1)
            computes = str(step.get("computes", "")) or str(step.get("func_name", ""))
            fallback_note = (
                f"This question asks for the {computes}." if computes
                else "See the question above."
            )
            ideal_v = _build_ideal_md(prefix_i, part, fallback_note)

        gt_v = _build_ground_truth(resolved_case_id, v, step, gt)

        out_dir = out_root_path / f"{resolved_case_id}_{v}"
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "prompt.md").write_text(prompt_v, encoding="utf-8")
        (out_dir / "ideal_response.md").write_text(ideal_v, encoding="utf-8")
        (out_dir / "ground_truth.json").write_text(
            json.dumps(gt_v, indent=2), encoding="utf-8"
        )

        if copy_figures and prompt_path is not None:
            src_figures = prompt_path.parent / "figures"
            if src_figures.is_dir():
                shutil.copytree(
                    src_figures, out_dir / "figures", dirs_exist_ok=True
                )

        created.append(out_dir)

    return created


# --------------------------------------------------------------------------- #
# 4) run_orchestration
# --------------------------------------------------------------------------- #


def run_orchestration(
    prompt: str | Path,
    ideal: str | Path,
    ground_truth: str | Path | dict[str, Any] | None = None,
    out_root: str | Path = _DEFAULT_OUT_ROOT,
    *,
    mode: str = "build-only",
    trials: int = 5,
    max_workers: int = 5,
    cfg: Any | None = None,
    exam_client: Any | None = None,
    all_questions: bool = False,
    judge_roles: tuple[str, ...] | list[str] = (),
    author_with_llm: bool = True,
) -> dict[str, Any]:
    """Split a case into single-question dirs, then run the pipeline per dir.

    Args:
        prompt / ideal / ground_truth: As for :func:`split_case`.
        out_root: Parent dir for the split case directories.
        mode: One of ``"split-only"``, ``"build-only"``, ``"examine"``,
            ``"mock"``.
        trials / max_workers: Examination fan-out controls.
        cfg: A preloaded ``AppConfig`` (else the pipeline loads defaults).
        exam_client: Optional pre-built examiner client (examine mode). When given
            it is used verbatim instead of constructing an ``OpenRouterClient`` —
            e.g. the factory injects a ``Step1bRoutineClient`` so the model is called
            through the SAME routine the eval uses for the model-under-test in step 1b.
        all_questions: Keep every step (skip the ALWAYS-DROP policy).
        judge_roles: RETIRED LANE, opt-in and empty by default. Ordered judge role names for
            examine mode; the first to clear
            the bar validates the question. Empty sequence = no judges (Qwen-only).
        author_with_llm: In examine mode, author each standalone question with the
            LLM authoring role when True; when False author deterministically (so
            with no judges the only model contacted is the Qwen subject).

    Returns:
        ``{case_id, mode, dirs:[str], results:[{...}]}``.  For non-split modes,
        each ``results`` entry carries the dir path, the number of authored
        questions, and the examined success count.
    """
    dirs = split_case(
        prompt,
        ideal,
        ground_truth,
        out_root,
        all_questions=all_questions,
    )

    # Responsible-AI audit trail (--add-audits / ALIBABA_ADD_AUDITS). When on: read the GENERATION
    # per-round trail from the SOURCE case dir (parent of the input prompt/gt), and collect the
    # per-split-dir EXAMINE provenance (rephrase / ideal-strip / latexify) below. Both are threaded
    # into run_case -> write_outputs, which adds the grading trail and writes the `audits` key into
    # results.json + the <case_id>.json template (-> stumped.json). Off => no capture, no key.
    _add_audits = False
    try:
        from .template_export import add_audits_enabled
        _add_audits = add_audits_enabled()
    except Exception:  # noqa: BLE001
        _add_audits = False
    _gen_trail: dict | None = None
    _audit_by_dir: dict[Any, dict] = {}
    if _add_audits:
        try:
            _src = Path(prompt).parent if isinstance(prompt, (str, Path)) else None
            _cm = (_src / "case_metadata.json") if _src is not None else None
            if _cm is not None and _cm.exists():
                _meta = json.loads(_cm.read_text(encoding="utf-8"))
                _gen_trail = _meta.get("audit_trail") or {
                    "note": "per-round trail not recorded (generator --add-audits off)",
                    "final_passed": bool((_meta.get("audit") or {}).get("passed", False)),
                }
        except Exception:  # noqa: BLE001 - never break the split on a trail read
            _gen_trail = None
        _audit_by_dir = {_d: {} for _d in dirs}

    # Client requirement: AFTER the split-dir prompt.md is written (a verbatim copy of
    # the source case) and BEFORE it is examined / sampled below, rewrite it into the
    # approved single-ask Alibaba phrasing -- NO reporting-instructions block, NO "show
    # your full working", ONE self-contained ask. This leaves the SOURCE case under
    # data/... untouched; only the alibaba copy carries the new wording, which still
    # reaches the subject examination and the emitted sample / stumped_v1 "Question"
    # (run_case re-reads the rewritten prompt.md). Gated by ALIBABA_REPHRASE + an API key
    # (no-op otherwise); a numeric + forbidden-phrase guard keeps the original on any
    # risky edit so ground truth is never altered.
    #
    # Removing the prompt's reporting block orphans the gold answer's matching
    # "Declaration of setup" / "Modelling assumptions" preamble (the ideal response
    # emits that declaration to satisfy the now-deleted instruction). So immediately
    # after each prompt.md is rewritten, strip that orphaned preamble from the SAME
    # dir's ideal_response.md -- DETERMINISTICALLY and coupled to the post-rephrase
    # prompt (kept if the prompt still asks for it) -- so the question and answer stay
    # coherent. The worked solution (Calculation / Result / every number) is kept
    # byte-for-byte, and the SOURCE under data/... is again untouched.
    try:
        from .prompt_rephrase import (
            rephrase_enabled,
            rephrase_prompt_file,
            strip_ideal_response_file,
        )
        _rephrase_on = rephrase_enabled()
    except Exception as _imp_exc:  # noqa: BLE001 - a stale build / missing symbol must not abort the split
        # Surface the actual exception (e.g. an ImportError from a stale .pyc) so a
        # silently-skipped pass is distinguishable from a genuine no-op.
        _rephrase_on = False
        print(f"  question rephrase/ideal-strip UNAVAILABLE: {_imp_exc!r}")
    # Planted PROCEDURAL_DIVERSION sentences (use_diversion stressor) must SURVIVE the
    # rewrite verbatim -- they are deliberately planted question text, not a reporting
    # block. Collect them from the SOURCE case's case_metadata.json (stressor_manifest;
    # where_planted holds the exact sentence) and hand them to the rephrase as protected
    # text: the LLM is told to keep them and the guard rejects a rewrite that drops one
    # (original kept). ONLY the diversion is protected; all normal stripping still applies.
    _preserve_texts: list[str] = []
    try:
        _src_prompt = _resolve_prompt_path(prompt)
        _meta_p = (_src_prompt.parent / "case_metadata.json") if _src_prompt is not None else None
        if _meta_p is not None and _meta_p.exists():
            _meta_sm = json.loads(_meta_p.read_text(encoding="utf-8"))
            _preserve_texts = [
                str(s.get("where_planted") or "").strip()
                for s in (_meta_sm.get("stressor_manifest") or [])
                if isinstance(s, dict) and s.get("type") == "PROCEDURAL_DIVERSION"
                and str(s.get("where_planted") or "").strip()
            ]
    except Exception:  # noqa: BLE001 - a manifest read failure must not break the split
        _preserve_texts = []
    if _rephrase_on:
        for _d in dirs:
            # Per-dir isolation: one dir's write failure must not skip the rest.
            try:
                _rw = rephrase_prompt_file(_d / "prompt.md", preserve_texts=_preserve_texts)
                print(f"  question rephrase [{_d.name}]: {_rw['provenance']}"
                      f"{' (rewritten)' if _rw.get('changed') else ''}")
                _ir = strip_ideal_response_file(
                    _d / "ideal_response.md", prompt_path=_d / "prompt.md"
                )
                print(f"  ideal-response strip [{_d.name}]: {_ir['provenance']}"
                      f"{' (stripped)' if _ir.get('changed') else ''}")
                if _add_audits:
                    _rec = _audit_by_dir.setdefault(_d, {})
                    _rec["rephrase"] = _rw
                    _rec["ideal_strip"] = _ir
            except Exception as _rw_exc:  # noqa: BLE001 - skip this dir, keep the others
                print(f"  question rephrase/strip skipped [{_d.name}]: {_rw_exc!r}")

    # LaTeX format pass (Unicode/Markdown math -> LaTeX; words + numbers unchanged, content
    # guard keeps the original on any mismatch). Runs AFTER the rephrase so it formats the
    # final single-ask wording, on the SAME alibaba copy (source under data/... untouched) --
    # so the examined question AND the emitted stumped_v1 "Question"/"Solution" are LaTeX.
    # INDEPENDENT of the rephrase gate: driven by ALIBABA_LATEXIFY (+ an API key), which the
    # general-case pipeline sets from examine.latexify, exactly as it sets ALIBABA_REPHRASE.
    try:
        from .latexify import latexify_enabled, latexify_file
        _latexify_on = latexify_enabled()
    except Exception as _lx_imp:  # noqa: BLE001 - a stale build must not abort the split
        _latexify_on = False
        print(f"  latexify UNAVAILABLE: {_lx_imp!r}")
    if _latexify_on:
        for _d in dirs:
            try:
                _lq = latexify_file(_d / "prompt.md")
                print(f"  latexify prompt [{_d.name}]: {_lq['provenance']}"
                      f"{' (formatted)' if _lq.get('changed') else ''}")
                _li = latexify_file(_d / "ideal_response.md")
                print(f"  latexify ideal [{_d.name}]: {_li['provenance']}"
                      f"{' (formatted)' if _li.get('changed') else ''}")
                if _add_audits:
                    _audit_by_dir.setdefault(_d, {})["latexify"] = {"prompt": _lq, "ideal": _li}
            except Exception as _lx_exc:  # noqa: BLE001 - skip this dir, keep the others
                print(f"  latexify skipped [{_d.name}]: {_lx_exc!r}")

    # Responsible-AI constants check (--add-audits): an LLM verdict on physical-constant handling
    # across the FINAL prompt + golden solution (after rephrase/latexify), added to the examine
    # trail as audits.examine.constants_stated. Runs on EVERY case when add_audits is on.
    if _add_audits:
        try:
            from .template_export import constants_stated_check
            for _d in dirs:
                try:
                    _pt = (_d / "prompt.md").read_text(encoding="utf-8")
                    _it = (_d / "ideal_response.md").read_text(encoding="utf-8")
                    _verdict = constants_stated_check(_pt, _it)
                except Exception as _cc_exc:  # noqa: BLE001 - one dir's failure must not abort
                    _verdict = f"constants check unavailable: {type(_cc_exc).__name__}"
                _audit_by_dir.setdefault(_d, {})["constants_stated"] = _verdict
                print(f"  constants check [{_d.name}]: {_verdict}")
        except Exception as _cc_imp:  # noqa: BLE001 - a stale build must not abort the split
            print(f"  constants check UNAVAILABLE: {_cc_imp!r}")

    gt = _load_gt(ground_truth) if isinstance(ground_truth, (dict,)) else {}
    case_id = ""
    if dirs:
        # Derive case_id from the first dir's ground_truth (authoritative).
        try:
            first_gt = json.loads(
                (dirs[0] / "ground_truth.json").read_text(encoding="utf-8")
            )
            full = str(first_gt.get("case_id", ""))
            case_id = full.rsplit("_", 1)[0] if full else ""
        except OSError:
            case_id = str(gt.get("case_id", ""))

    results: list[dict[str, Any]] = []
    if mode != "split-only":
        # Lazy import: avoids pulling the pipeline (and its deps) for split-only.
        from .pipeline import run_case

        client = None
        if mode == "examine":
            if exam_client is not None:
                # Caller-injected examiner (the factory pipeline injects a
                # Step1bRoutineClient so the subject/judges are called through the
                # SAME routine the eval uses in step 1b — faithful stumping).
                client = exam_client
            else:
                from .openrouter import OpenRouterClient

                client = OpenRouterClient(cfg) if cfg is not None else OpenRouterClient()

        for d in dirs:
            # Combined per-case audit trail (generation + this dir's examine provenance); run_case ->
            # write_outputs adds the grading trail and writes the `audits` key. None when flag off.
            _at = ({"generation": _gen_trail, "examine": _audit_by_dir.get(d, {})}
                   if _add_audits else None)
            if mode == "build-only":
                res = run_case(
                    case_dir=d, out_dir=d, examine=False,
                    authoring_client=None, cfg=cfg, audit_trail=_at,
                )
            elif mode == "mock":
                res = run_case(
                    case_dir=d, out_dir=d, examine=True, mock=True,
                    trials=trials, max_workers=max_workers, cfg=cfg, audit_trail=_at,
                )
            elif mode == "examine":
                res = run_case(
                    case_dir=d, out_dir=d, examine=True, mock=False,
                    trials=trials, max_workers=max_workers,
                    authoring_client=(client if author_with_llm else None),
                    exam_client=client, cfg=cfg, judge_roles=judge_roles, audit_trail=_at,
                )
            else:
                raise ValueError(f"Unknown mode: {mode!r}")

            n_success = sum(1 for q in res.exams if q.success)
            results.append({
                "dir": str(d),
                "case_id": res.case_id,
                "n_questions": len(res.qas),
                "examined": res.examined,
                "n_success": n_success,
                "artifacts": dict(res.artifacts),
            })
    else:
        for d in dirs:
            results.append({"dir": str(d), "n_questions": 1, "examined": False})

    return {
        "case_id": case_id,
        "mode": mode,
        "dirs": [str(d) for d in dirs],
        "results": results,
    }


# --------------------------------------------------------------------------- #
# 5) CLI
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="alibaba_physics.orchestrator",
        description="Split a multi-question Tracer RLVR physics case into N "
                    "standalone single-question case directories, then optionally "
                    "run the alibaba_physics pipeline per directory.",
    )
    p.add_argument("--prompt", required=True, help="Path to prompt.md")
    p.add_argument("--response", "--ideal", dest="ideal", required=True,
                   help="Path to ideal_response.md")
    p.add_argument("--ground-truth", dest="ground_truth",
                   help="Path to ground_truth.json (auto-found beside --prompt).")
    p.add_argument("--out-root", dest="out_root", default=_DEFAULT_OUT_ROOT,
                   help=f"Parent dir for split cases (default {_DEFAULT_OUT_ROOT}).")
    p.add_argument("--split-only", action="store_true",
                   help="Only split into directories; do not run the pipeline.")
    p.add_argument("--build-only", action="store_true",
                   help="Author + validate per dir (deterministic, no network). "
                        "This is the default.")
    p.add_argument("--examine", action="store_true",
                   help="Run the model-stumping battery per dir (needs "
                        "OPENROUTER_API_KEY, or use --mock).")
    p.add_argument("--mock", action="store_true",
                   help="Examine per dir with the offline synthetic client.")
    p.add_argument("--trials", type=int, default=5,
                   help="Trials per model (default 5).")
    p.add_argument("--max-workers", type=int, default=5,
                   help="Thread-pool size for trial fan-out (default 5).")
    p.add_argument("--all-questions", action="store_true",
                   help="Keep every step (skip the bool/recall ALWAYS-DROP policy).")
    return p


def _select_mode(args: argparse.Namespace) -> str:
    """Mode precedence: split-only > mock > examine > build-only(default).

    Falls back to build-only when --examine is requested without an API key and
    without --mock (printing a clear message)."""
    if args.split_only:
        return "split-only"
    if args.mock:
        return "mock"
    if args.examine:
        if os.environ.get("OPENROUTER_API_KEY", "").strip():
            return "examine"
        print(
            "OPENROUTER_API_KEY is not set and --mock was not given; "
            "falling back to BUILD-ONLY (no examination, deterministic authoring).",
            file=sys.stderr,
        )
        return "build-only"
    return "build-only"


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    mode = _select_mode(args)

    summary = run_orchestration(
        args.prompt,
        args.ideal,
        args.ground_truth,
        args.out_root,
        mode=mode,
        trials=args.trials,
        max_workers=args.max_workers,
        all_questions=args.all_questions,
    )

    print(f"Case: {summary['case_id'] or '(unknown)'}")
    print(f"Mode: {summary['mode']}")
    print(f"Created {len(summary['dirs'])} single-question director"
          f"{'y' if len(summary['dirs']) == 1 else 'ies'}:")
    for d in summary["dirs"]:
        print(f"  - {d}")
    if summary["results"] and mode != "split-only":
        print("Per-dir results:")
        for r in summary["results"]:
            line = (f"  - {r['dir']}: {r.get('n_questions', '?')} question(s)")
            if r.get("examined"):
                line += f", {r.get('n_success', 0)} SUCCESS"
            print(line)
    return 0


# Insert the repo root on sys.path so both `python -m alibaba_physics.orchestrator`
# and a direct file path import the package (mirrors __main__.py).
_PKG_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_PKG_DIR)
for _p in (_REPO_ROOT, _PKG_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)


if __name__ == "__main__":
    raise SystemExit(main())
