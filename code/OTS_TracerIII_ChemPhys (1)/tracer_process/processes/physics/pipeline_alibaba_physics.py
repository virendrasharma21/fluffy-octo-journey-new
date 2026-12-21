"""Physics case-factory -> alibaba_physics pipeline (loop-until-target, alibaba PER CASE).

A loop variant of ``select_random_nodes_in_domain_run_evaluation_process_physics.py``.
The run is a WHILE loop: it keeps generating cases until ``stumped_v1.json`` holds
``TARGET_STUMPED_CASES`` stumped cases (the ONLY ending flag). A case whose prompt
asks MORE THAN ONE question is dropped before examination (Qwen is not contacted for
it). On EACH iteration it:

  1. picks a random PHYSICS domain (weighted by equation share);
  2. picks the **mathematically HARDEST** equation in that domain -- many solution
     steps, calculus-heavy (integration / differentiation), exact, and very hard to
     solve from memory WITHOUT the underlying solver. Hardness is a deterministic
     score over DKG node fields (``equation_hardness.deterministic_hardness``),
     optionally re-ranked by **claude-opus-4-8** when ``ANTHROPIC_API_KEY`` is set
     (else deterministic-only). Seeds already used this run are excluded so a
     repeated domain still yields a distinct case;
  3. writes that single equation to ``stacks_dir/case_N.json`` (one equation per case
     -- no dynamical-problem group-mates, no ``y_as_x`` chain);
  4. drives the physics evaluation pipeline in ``orchestrate_evaluation_physics.py``
     **only up to and including** case generation:
        step 0 (flatten stack -> seeds.json)  ->  step 1 (step_1_generate);
  5. and then -- the change from the previous post-loop design -- IMMEDIATELY runs
     the alibaba_physics orchestrator (``alibaba_physics/orchestrator.py``) on the
     case just produced, instead of waiting until all 20 cases are generated.

Step 1 DELIBERATELY STOPS after ``step_1_generate`` -- no model response (step 1b),
no evaluation (step 2), no package assembly (step 3) -- so each surviving case has
its authored ``prompt.md`` / ``ideal_response.md`` / ``ground_truth.json`` but no
RLVR scoring artifacts. The alibaba pass then splits that case into standalone
single-question case directories and runs ``mode="examine"`` (the model-stumping
battery) per dir.

The difficulty mix is the same randomized physics mix as the source driver EXCEPT
that, per request, **stressors and figures are always off** (``use_stressors=False``,
``use_image=False``); ``units-mix`` and the (sparingly applied) coordinate-/frame-
change gates are still randomized.

**Alibaba sample output (per the Training Guidelines PDF).** Every authored
sub-question is emitted by the alibaba pipeline as a training-guideline sample row
(``samples.jsonl`` per split dir) carrying the guideline fields (Level, Primary /
Secondary Discipline, Key Points, Question, Options, Solution Process, Final Answer,
Answer Unit) PLUS two data-spec fields:

  * ``stumped_qwen``       -- did Qwen fail the >=3/5 stumping gate;
  * ``qwen_stumped_count`` -- how many of ``qwen_trials`` Qwen got wrong.

These are emitted **even when the sample did NOT stump Qwen >=3 of 5 trials** (the
threshold is recorded, not used to suppress the row). This driver aggregates every
per-dir ``samples.jsonl`` into one submission-ready ``<out-root>/samples.jsonl``.

WHICH models run is set by the MODEL SELECTION block below: the SUBJECT (Qwen) is
always stumped, the JUDGE models (frontier validators) are configurable and default
to NONE for now, and authoring is deterministic unless a model is named. Examine
uses ``OPENROUTER_API_KEY``; with the key absent it falls back to the deterministic
``build-only`` pass (samples are still emitted, with ``stumped_qwen=False`` and
counts 0 because no examination was run).

Each examine model call goes through the SAME provider routine the evaluation
pipeline uses for the model-under-test in ``step_1b_respond``
(``orchestrate_evaluation_physics._get_response_from_prompt``), via an injected
``Step1bRoutineClient`` — identical provider routing / request body / 429-retry /
finish-reason continuation / response parsing — so a "stumped" verdict is faithful
to the real eval rather than to a parallel re-implementation of the HTTP path.

Run::

    python tracer_process/processes/physics/pipeline_alibaba_physics.py
    # or, as a module:
    python -m tracer_process.processes.physics.pipeline_alibaba_physics

Step 1 authors prose with the configured generator model (claude-opus-4-8) and so
needs ``ANTHROPIC_API_KEY``; the alibaba examine pass needs ``OPENROUTER_API_KEY``;
the opus-4.8 hardest-equation re-rank needs ``ANTHROPIC_API_KEY`` (all read from the
environment, each independently optional -- the pipeline degrades gracefully).
"""
from pathlib import Path
from time import time
import itertools
import os
import sys
import json
import random
import re
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from filelock import FileLock

# Make the repo root importable so `tracer_process.*` AND `alibaba_physics.*` resolve
# whether this file is run as a module or by direct path. This file lives at
# .../tracer_process/processes/physics/<file>.py -> parents[3] = repo root (tracer-iii).
# We also add THIS file's own directory so the sibling `equation_hardness` module
# imports cleanly under either invocation style.
_THIS = Path(__file__).resolve()
_REPO_ROOT = _THIS.parents[3]
for _path_entry in (str(_REPO_ROOT), str(_REPO_ROOT / "python"), str(_THIS.parent)):
    if _path_entry not in sys.path:
        sys.path.insert(0, _path_entry)

from tracer_process.knowledge_graph.orchestrate_knowledge_graph_physics import cli_main as dkg_main
from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import EvaluationOrchestrator, _provider_env_var
from alibaba_physics.orchestrator import (
    run_orchestration as alibaba_run,
    _DEFAULT_OUT_ROOT as _ALIBABA_DEFAULT_OUT_ROOT,
)
from alibaba_physics.config import RoleConfig, load_config as _alibaba_load_config
from alibaba_physics.openrouter import Step1bRoutineClient
from alibaba_physics.template_export import append_case_from_folder, audit_question_type_mix
from alibaba_physics.domain_lookup import lookup as _corpus_domains
from alibaba_physics._concurrency import CappedModelClient, model_call_slot, set_max_concurrent
import _keyabort as ka  # fail-fast key/auth-error abort + auto-cleanup (sibling module)

try:  # package-qualified (python -m ... / namespace packages)
    from tracer_process.processes.physics.old_and_plans.equation_hardness import pick_hardest_equation
except ImportError:  # sibling-dir import (direct path run; _THIS.parent on sys.path)
    from tracer_process.processes.physics.old_and_plans.equation_hardness import pick_hardest_equation


# This file lives at .../tracer_process/processes/physics/<file>.py -> parents[2] = tracer_process
_TRACER_PROCESS = Path(os.environ.get("TRACER_PROCESS_DIR", _THIS.parents[2]))
STACKS_DIR = _TRACER_PROCESS / "stacks_dir"
SEEDS_DIR = _TRACER_PROCESS / "seeds_dir"
CFG_DKG_PATH = str(_TRACER_PROCESS / "knowledge_graph" / "config_knowledge_graph_physics.json")
CFG_EVAL_PATH = str(_TRACER_PROCESS / "evaluation_cases_creation" / "config_evaluation_physics.json")

# The run is no longer a fixed iteration count: it loops until stumped_v1.json holds
# TARGET_STUMPED_CASES cases (see below). How alibaba_physics is driven over the new
# cases is configured by the constants further down.
# "examine" = split each case into single-question dirs and run the model-stumping
# battery per dir (uses OPENROUTER_API_KEY from the environment). Falls back to
# "build-only" (deterministic author+validate, no key) if OPENROUTER_API_KEY is absent.
# Other modes: "build-only", "split-only", "mock".
ALIBABA_MODE = "examine"
ALIBABA_TRIALS = 5            # examine: trials per model
ALIBABA_MAX_WORKERS = 5       # examine: thread-pool size for the trial fan-out
ALIBABA_OUT_ROOT = os.environ.get("ALIBABA_OUT_ROOT") or _ALIBABA_DEFAULT_OUT_ROOT
ALIBABA_STUMP_MIN = 3         # Qwen-stumped threshold (>=) to append to stumped_v1.json
# Controlled stop: keep generating cases until stumped_v1.json holds this many stumped
# cases (the run's ONLY ending flag).  >>> EDIT THIS NUMBER to change the target. <<<
TARGET_STUMPED_CASES = 1000

# ===== PARALLELISM ========================================================
# The while-loop body runs on a pool of LOOP_MAX_WORKERS threads. The heavy case
# generation (step_1_generate) and figure render run in SUBPROCESSES, so threads give
# real parallelism here; the shared objects (pipe / alibaba_cfg / exam_client) are
# read-only per call. All cross-worker shared FILES (case_N.json allocation,
# stumped_v1.json, samples.jsonl) are guarded by an in-process lock + a cross-PROCESS
# filelock, so you may ALSO launch several copies of this script at once and they will
# not collide on a case number or clobber each other's stumped/sample files.
#   >>> EDIT: number of parallel worker threads. <<<
LOOP_MAX_WORKERS = 50
# Global hard cap on how many model (LLM) calls run AT ONCE across every worker. One
# semaphore governs ALL model work: each examine trial (via CappedModelClient), each
# rephrase / ideal-strip / template call (via _call_opus), AND each case-generation
# subprocess (step_1_generate holds one slot while it runs -- it issues ~1 Opus call at a
# time). Without this, 48 workers each running a gen subprocess PLUS up to ALIBABA_TRIALS
# examine trials would peak near ~96-240 simultaneous Opus calls -> provider 429s. The
# existing 429-retry stays as the backstop.  >>> EDIT THIS NUMBER. <<<
MAX_CONCURRENT_MODEL_CALLS = LOOP_MAX_WORKERS * 5
# Clean-vs-resume. False (default, multi-process safe): create the aggregate files if
# absent and RESUME -- every launched copy drives the SAME stumped_v1.json toward
# TARGET_STUMPED_CASES and appends to the SAME samples.jsonl. True: wipe samples.jsonl /
# samples.json / stumped_v1.json once at startup for a clean run -- set True only for a
# SINGLE-process run (a second process starting with True would erase the first's work;
# to start clean in multi-process mode, delete the out-root by hand and keep this False).
#   >>> EDIT: True = wipe and start fresh, False = resume/accumulate. <<<
FRESH_START = False
# ==========================================================================
# ===== RUN MODE ===========================================================
# Two entry points into the SAME pipeline (the former pipeline_alibaba_physics_continue.py
# is folded in here):
#   GENERATE_NEW_CASES = True  (default) -- run orchestrate_evaluation step 0 (flatten) +
#       step 1 (generate a fresh factory case), THEN step 2 (alibaba: rephrase/strip the
#       prompt + ideal_response and run the Qwen stumping battery). Loops until
#       stumped_v3.json holds TARGET_STUMPED_CASES.
#   GENERATE_NEW_CASES = False -- SKIP step 0+1 (generate nothing); run ONLY step 2 on the
#       "undone" factory cases already on disk (every fully-generated data/rlvr_physics/
#       factory leaf with no alibaba_physics_examples/<leaf>_1 folder yet). RESUME: appends
#       to the same aggregates, nothing wiped. Optionally restrict with
#       CONTINUE_ONLY_FILE=<path to newline-delimited leaf names> (narrow-only).
# Runtime override (no source edit): ALIBABA_EXAMINE_ONLY=1 forces examine-only.
#   >>> EDIT THIS: True = generate+examine, False = examine-only over existing cases. <<<
GENERATE_NEW_CASES = True
# ==========================================================================
# Client requirement toggle: pure textbook Q&A (pin format to F6, no email/memo framing in the
# prompt or the ideal response). Threaded into orchestrate's step_1_generate -> generate_rlvr_cases.
# >>> EDIT THIS: True = textbook-only ON, False = OFF.  (bare keyword, NO quotes) <<<
TEXTBOOK_ONLY = True

# LaTeX format pass: when True (and an ANTHROPIC/OPENROUTER key is available) the
# authored QUESTION and SOLUTION are reformatted to LaTeX -- formatting ONLY, verified
# by a content-preserving guard -- in results.json and the <case_id>.json template
# (-> stumped_v1.json). Model responses / samples stay verbatim. Opt out at runtime
# with ALIBABA_LATEXIFY=0.  >>> EDIT THIS: True = on. <<<
ENABLE_LATEXIFY = True

# Question rephrase pass: when True it sets ALIBABA_REPHRASE=1 so the alibaba orchestrator
# rewrites each split-dir prompt.md (under alibaba_physics_examples) into the approved
# phrasing -- ONE self-contained ask, NO "reporting instructions" block, NO "Show your
# full working", NO multi-step task list -- AFTER copying it there and BEFORE examination,
# so the SOURCE case under data/ is left UNTOUCHED while Qwen is tested on (and the emitted
# sample / stumped_v1 "Question" carries) the new wording. Needs an ANTHROPIC/OPENROUTER
# key (no-op otherwise). Surgical: GT/inputs unchanged; a numeric + forbidden-phrase guard
# keeps the original on any risky edit. Opt out at runtime with ALIBABA_REPHRASE=0.
# >>> EDIT THIS: True = rephrase ON. <<<
ENABLE_ALIBABA_REPHRASE = True

# Alibaba domain canonicalization: when True, AFTER the raw domain/subdomain/tertiary_domain
# keys are written (from the physics corpus via alibaba_physics.domain_lookup), an LLM remaps
# subdomain + tertiary_domain to the CLOSEST entry in the client's canonical taxonomy
# spreadsheet (alibaba_domains/physics_domains.xlsx: Domain -> Subdomain -> Tertiary Domain) --
# the actual values Alibaba wants in results.json AND stumped_v3.json. The LLM is given the
# case's RAW subdomain AND its prompt.md (the actual problem statement) -- the corpus subdomain
# alone is too coarse to separate the taxonomy's tertiaries -- and picks the closest canonical
# TERTIARY; the SUBDOMAIN is then that tertiary's PARENT in the sheet. The mapping is computed
# PER CASE (every case now carries its own prompt, so two cases that share a raw pair can map to
# different tertiaries) -- there is NO result cache. If the LLM fails for ANY reason (no key /
# import / call / parse / off-taxonomy choice) a deterministic token-overlap match is used so the
# keys are still canonical; on no confident match the raw pair is kept. Opt out at runtime with
# ALIBABA_DOMAIN_CANONICAL=0.  >>> EDIT THIS: True = ON. <<<
ENABLE_ALIBABA_DOMAIN_CANONICAL = True

# ===== EQUATION SELECTION ==================================================
# Each case is built around ONE equation from the chosen domain.
#   SELECT_HARDEST_EQUATION -- master toggle. When False (default) the seed is a
#                          UNIFORM RANDOM equation from the ENTIRE domain (the
#                          original factory behavior). When True, pick the
#                          mathematically hardest one instead (the two USE_LLM_* /
#                          HARDNESS_* knobs below apply only in that mode).
#   USE_LLM_HARDNESS    -- when True AND ANTHROPIC_API_KEY is set, re-rank the top
#                          deterministic candidates with claude-opus-4-8 (the LLM is
#                          asked which is hardest to solve from memory without its
#                          solver). When False or no key -> deterministic score only.
#   HARDNESS_LLM_TOP_K  -- how many top deterministic candidates the LLM re-ranks.
SELECT_HARDEST_EQUATION = False
USE_LLM_HARDNESS = True
HARDNESS_LLM_TOP_K = 12
# ==========================================================================

# ===== MODEL SELECTION (alibaba "examine") =================================
# Editing these three lines is the only thing needed to change which models run.
#
#   SUBJECT_MODEL   -- "Alibaba's" Qwen: the model that must be STUMPED. ALWAYS run
#                      (the whole methodology is built around stumping it).
#   JUDGE_MODELS    -- frontier VALIDATORS, tried in order; the first to clear the
#                      bar (>= ~60% correct over the trials) proves the question is
#                      solvable. [] = NO judges -> a Qwen-only run (current setting).
#                      Add some later, e.g.
#                        ["google/gemini-3.1-pro-preview", "openai/gpt-5.5"]
#                      or any OpenRouter slugs, in any number / order.
#   AUTHORING_MODEL -- rewrites each sub-question into a standalone item. None =
#                      deterministic authoring (NO LLM) so that, with no judges, the
#                      ONLY model contacted is Qwen. Set a slug to author with an LLM.
#
# Slugs are OpenRouter model ids (see alibaba_physics/models_config.toml).
SUBJECT_MODEL = "alibaba/qwen3.7-max-thinking"   # Qwen via Alibaba aiarena (ALIBABA_API_KEY); reasoning_effort=high -> orchestrate._alibaba_complete
JUDGE_MODELS: list[str] = []
AUTHORING_MODEL: str | None = None
# SUBJECT (Qwen) OUTPUT-TOKEN BUDGET. Pins the max_tokens sent on every examine call to the
# Qwen subject, OVERRIDING the eval-config response_generation.max_tokens that
# _build_alibaba_cfg would otherwise mirror onto the subject. A thinking model
# (qwen3.7-max-thinking, reasoning_effort=high) spends many tokens on reasoning; too small a
# budget -> finish_reason "length" -> failed answer extraction -> a FALSE "stumped" verdict.
# Judges (if any) still follow the eval budget; only the subject is pinned here.
# >>> EDIT THIS NUMBER to change the QWEN output budget. <<<
SUBJECT_MAX_TOKENS = 131072
# ==========================================================================


def _load_dkg_index():
    """Load the physics DKG JSON (path from the DKG config) and index its equation
    nodes by func_name. Returns node_by_func (func_name -> node dict)."""
    cfg = json.loads(Path(CFG_DKG_PATH).read_text(encoding="utf-8"))
    proj = cfg.get("project_root") or str(_TRACER_PROCESS.parent)
    dkg_rel = cfg["artifacts"]["phase_I"]["dkg_enriched"]  # data/graph/dkg_enriched_physics.json
    dkg_json = Path(proj) / dkg_rel
    if not dkg_json.is_absolute() and not dkg_json.exists():
        dkg_json = _TRACER_PROCESS.parent / dkg_rel
    dkg = json.loads(dkg_json.read_text(encoding="utf-8"))
    eq_nodes = dkg.get("equations") or []
    node_by_func = {n["func_name"]: n for n in eq_nodes if n.get("func_name")}
    return node_by_func


def _build_alibaba_cfg():
    """Translate the MODEL SELECTION block into an alibaba ``AppConfig``.

    Returns ``(cfg, judge_roles, author_with_llm)``:
      * ``cfg``             -- AppConfig whose ``qwen`` role slug is ``SUBJECT_MODEL``,
        whose ``authoring`` slug is ``AUTHORING_MODEL`` (when set), and with one extra
        role per ``JUDGE_MODELS`` entry (``judge1``, ``judge2``, ... -- frontier
        sampling settings cloned from the stock ``gemini`` role).
      * ``judge_roles``     -- the ordered judge role names (``[]`` when none).
      * ``author_with_llm`` -- ``True`` iff ``AUTHORING_MODEL`` is set (else authoring
        is deterministic, so with no judges the only model contacted is Qwen).
    """
    cfg = _alibaba_load_config()

    # Subject: Qwen is always the stumped model.
    if "qwen" in cfg.roles:
        cfg.roles["qwen"].slug = SUBJECT_MODEL
    else:
        cfg.roles["qwen"] = RoleConfig(
            role="qwen", slug=SUBJECT_MODEL,
            reasoning_effort="high", thinking=True, temperature=0.9, max_tokens=SUBJECT_MAX_TOKENS,
        )

    # Authoring: deterministic (no LLM) unless an explicit model is configured.
    author_with_llm = bool(AUTHORING_MODEL)
    if author_with_llm and "authoring" in cfg.roles:
        cfg.roles["authoring"].slug = AUTHORING_MODEL

    # Judges: one role per configured judge model (frontier settings from "gemini").
    base = cfg.roles.get("gemini")
    judge_roles: list[str] = []
    for i, slug in enumerate(JUDGE_MODELS):
        role_name = f"judge{i + 1}"
        cfg.roles[role_name] = RoleConfig(
            role=role_name, slug=slug,
            reasoning_effort=base.reasoning_effort if base else "high",
            thinking=base.thinking if base else True,
            temperature=base.temperature if base else 0.7,
            max_tokens=base.max_tokens if base else 64000,
        )
        judge_roles.append(role_name)

    # Faithful token budget: give each examine JUDGE the SAME output budget step_1b grants
    # the model-under-test (response_generation.max_tokens), so a thinking judge is not
    # truncated HERE when it would not be in the real eval. Truncation -> finish_reason
    # "length" -> failed answer extraction -> a FALSE verdict; matching the budget removes
    # that divergence. The QWEN SUBJECT is NOT mirrored here -- it is pinned to
    # SUBJECT_MAX_TOKENS just below (intentionally >= the eval budget, so the thinking
    # subject has even more headroom). Falls back to the alibaba role defaults if the eval
    # config is unreadable.
    try:
        _resp_cfg = json.loads(Path(CFG_EVAL_PATH).read_text(encoding="utf-8")).get("response_generation", {})
        _subj_max_tokens = int(_resp_cfg.get("max_tokens", 0))
        _subj_temp = _resp_cfg.get("temperature")
    except Exception:  # noqa: BLE001 - keep the role defaults
        _subj_max_tokens = 0
        _subj_temp = None
    if _subj_max_tokens > 0:
        for _role_name in judge_roles:
            if _role_name in cfg.roles:
                cfg.roles[_role_name].max_tokens = _subj_max_tokens
    # Subject (qwen) temperature mirrors the eval config; judges keep their own grading temp.
    if _subj_temp is not None and "qwen" in cfg.roles:
        cfg.roles["qwen"].temperature = float(_subj_temp)

    # QWEN SUBJECT output budget: PINNED to SUBJECT_MAX_TOKENS, overriding the eval-config
    # mirror used for the judges above. The thinking subject needs ample headroom (truncation
    # -> a FALSE "stumped" verdict), so its budget is fixed and large rather than tied to the
    # smaller eval response budget. See the SUBJECT_MAX_TOKENS knob up top.
    if "qwen" in cfg.roles:
        cfg.roles["qwen"].max_tokens = SUBJECT_MAX_TOKENS

    return cfg, judge_roles, author_with_llm


def _count_unified_cases(path: Path) -> int:
    """Number of cases currently in ``stumped_v1.json`` (0 when absent/unreadable)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return 0
    return len(data) if isinstance(data, list) else 0


def _question_count(gt: dict) -> int:
    """How many distinct questions a generated case asks.

    A case is single-question iff it has exactly one ground-truth step whose answer
    is a single scalar. ``> 1`` means multi-question: either multiple steps, or a
    single multi-output step whose GT is a dict / vector (``components`` list, e.g.
    the double-well 'parts (a)-(e)') — those prompts enumerate several deliverables.
    A pre-calculation frame/coordinate/regime DECLARATION is prose, not a GT
    component, so it is never counted here.

    TWO EXCEPTIONS, both declared by the generator as a verified marker in
    ``ground_truth.json`` (never inferred here, so this driver and the general-case driver
    cannot drift apart on the same case):

    * ``multistep.verified`` -- a routed chain has >= 2 GT steps by construction but
      REVEALS only the sink question; it is graded on the sink's final value alone.
    * ``asked_component.verified`` -- a multi-output equation (dict / vector / tensor /
      complex GT) has several frozen components but asks ONE of them, the terminal
      deliverable, with the siblings hidden as implicit waypoints (system-prompt §3b).
    """
    if (gt.get("multistep") or {}).get("verified"):
        return 1
    if (gt.get("asked_component") or {}).get("verified"):
        return 1
    steps = gt.get("steps") or []
    if len(steps) != 1:
        return len(steps)
    og = steps[0].get("output_gt") or {}
    comps = og.get("components")
    if isinstance(comps, list) and comps:
        return len(comps)
    out = steps[0].get("output")
    if isinstance(out, dict):
        return max(2, len(out))
    return 1


def _collect_samples(summary: dict) -> list[dict]:
    """Return every per-dir ``samples.jsonl`` row (PDF fields + the ``stumped_qwen`` /
    ``qwen_stumped_count`` / ``qwen_trials`` fields, built by
    ``alibaba_physics.report.pdf_sample_row``) produced by ONE alibaba run.

    The schema lives in one place (alibaba), so this driver only reads the rows back;
    the CALLER writes the run-level aggregate (so parallel runs never contend on it).
    """
    rows: list[dict] = []
    for res in summary.get("results", []):
        sample_path = (res.get("artifacts") or {}).get("samples")
        if not sample_path:
            continue
        try:
            text = Path(sample_path).read_text(encoding="utf-8")
        except OSError:
            continue
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


# --------------------------------------------------------------------------- #
# Canonical Alibaba taxonomy remap + domain tagging.
#
# MOVED to `domain_tagging.py` (same directory) so the GENERAL driver
# (general_case/pipeline_physics_general.py) can use it too -- it shipped every case untagged.
# The implementation is unchanged; only its home moved. `_THIS.parent` is already on sys.path
# from the bootstrap above, so this is a plain sibling import.
# --------------------------------------------------------------------------- #
from domain_tagging import (                      # noqa: E402  (after the sys.path bootstrap)
    _resolve_domains_for_dir,
    _augment_summary_results,
    _augment_stumped_entry,
)

# --------------------------------------------------------------------------- #
# Parallel-safe shared-file helpers (atomic across threads AND separate OS processes)
# --------------------------------------------------------------------------- #

# Serializes case-number allocation among THIS process's threads; the FileLock inside
# _allocate_stack serializes it across separate OS processes.
_ALLOC_TLOCK = threading.Lock()


def _allocate_stack(stack_obj: dict) -> Path:
    """Atomically claim the next free ``stacks_dir/case_N.json`` and write *stack_obj*
    into it, so no two workers (threads OR processes) can ever pick the same N.

    The scan (max existing N) and the write happen INSIDE both an in-process lock and a
    cross-process filelock, and the write is atomic (temp + os.replace), so the instant
    the lock releases the new ``case_N.json`` is already visible to the next scanner.
    Every downstream name (seeds file, factory dir, alibaba case_id / split dir) is a
    deterministic function of this N, so making this one integer atomic makes the whole
    derived tree collision-free.
    """
    STACKS_DIR.mkdir(parents=True, exist_ok=True)
    with _ALLOC_TLOCK, FileLock(str(STACKS_DIR / ".alloc.lock")):
        existing = [
            int(f.stem.split("_")[-1])
            for f in STACKS_DIR.iterdir()
            if f.suffix == ".json" and f.stem.startswith("case_")
            and f.stem.split("_")[-1].isdigit()
        ]
        n = max(existing, default=0) + 1
        path = STACKS_DIR / f"case_{n}.json"
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(json.dumps(stack_obj, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    return path


def _rebuild_samples_json(jsonl_path: Path, json_path: Path) -> None:
    """Rebuild the pretty ``samples.json`` array from the on-disk ``samples.jsonl`` (the
    live, append-only source of truth). Reading from disk -- never from a per-process
    in-memory list -- is what makes the aggregate correct across both threads and
    separate OS processes. Atomic write. Caller holds the samples lock."""
    rows: list[dict] = []
    try:
        text = jsonl_path.read_text(encoding="utf-8")
    except OSError:
        text = ""
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    tmp = json_path.with_suffix(json_path.suffix + ".tmp")
    tmp.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, json_path)


# --------------------------------------------------------------------------- #
# EXAMINE-ONLY ("continue") target resolution -- the undone factory cases.
# Used only when GENERATE_NEW_CASES is False / ALIBABA_EXAMINE_ONLY=1: re-run step 2
# (Qwen stumping) on every fully-generated factory case NOT yet in alibaba_physics_examples
# (folded in from the former pipeline_alibaba_physics_continue.py).
# --------------------------------------------------------------------------- #
FACTORY_ROOT = _TRACER_PROCESS.parent / "data" / "rlvr_physics" / "factory"
CONTINUE_ONLY_FILE = os.environ.get("CONTINUE_ONLY_FILE", "").strip()  # optional narrow-only subset
_RESOLVED_TARGETS_FILE = _THIS.parent / "_continue_resolved.txt"       # written each examine-only run


def _factory_case_dirs() -> list[Path]:
    """Every fully-generated factory case leaf (has prompt.md + ideal_response.md + ground_truth.json)."""
    out: list[Path] = []
    for d in sorted(FACTORY_ROOT.glob("case_*_seeds/case_*_seeds_case_*")):
        if d.is_dir() and (d / "prompt.md").exists() and (d / "ideal_response.md").exists() \
                and (d / "ground_truth.json").exists():
            out.append(d)
    return out


def _needs_examine(d: Path) -> bool:
    """True iff this factory case has no examples folder yet. examine emits '<leaf>_<qnum>' dirs;
    a single-question case -> '<leaf>_1'. A missing '<leaf>_1' means never examined / pruned."""
    return not (Path(ALIBABA_OUT_ROOT) / f"{d.name}_1").exists()


def _resolve_examine_targets() -> list[Path]:
    """The 'undone' factory cases: every fully-generated factory leaf with NO examples folder yet
    (``<leaf>_1`` missing under alibaba_physics_examples). Recomputed fresh from disk each run, so
    an already-examined case is never re-done. If CONTINUE_ONLY_FILE is set, the undone set is
    further restricted to the leaf names it lists (narrow-only -- it cannot re-add a done case)."""
    undone = [d for d in _factory_case_dirs() if _needs_examine(d)]
    if CONTINUE_ONLY_FILE and Path(CONTINUE_ONLY_FILE).exists():
        names = {ln.strip() for ln in Path(CONTINUE_ONLY_FILE).read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.startswith("#")}
        undone = [d for d in undone if d.name in names]
        print(f"  (CONTINUE_ONLY_FILE: restricted to {len(names)} names -> {len(undone)} undone)")
    return undone


if __name__ == '__main__':

    # Windows consoles default to cp1252; physics prompts carry unicode (a×10ⁿ, Greek
    # letters, etc.), so force UTF-8 on stdout/stderr to avoid UnicodeEncodeError.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    # Turn the LaTeX format pass on for this run (opt out with ALIBABA_LATEXIFY=0).
    if ENABLE_LATEXIFY:
        os.environ.setdefault("ALIBABA_LATEXIFY", "1")

    # Turn the question-rephrase pass on for this run (opt out with ALIBABA_REPHRASE=0).
    if ENABLE_ALIBABA_REPHRASE:
        os.environ.setdefault("ALIBABA_REPHRASE", "1")

    # Install the global cap on simultaneous model calls (no-op if <=0). Must be set
    # BEFORE the worker pool launches so every examine trial + rephrase/strip call routes
    # through the same semaphore.
    set_max_concurrent(MAX_CONCURRENT_MODEL_CALLS)

    # RUN MODE: GENERATE_NEW_CASES (default) runs orchestrate step 0+1 (generate a fresh case)
    # THEN step 2 (alibaba examine); examine-only SKIPS 0+1 and runs step 2 on the undone
    # factory cases already on disk (the folded-in "continue" path). ALIBABA_EXAMINE_ONLY=1
    # forces examine-only at runtime without editing the constant.
    _examine_only_env = os.environ.get("ALIBABA_EXAMINE_ONLY", "").strip().lower() in {"1", "true", "yes", "on"}
    generate_new = GENERATE_NEW_CASES and not _examine_only_env

    # Generation needs the DKG index + the orchestrator pipeline (step_0_flatten +
    # step_1_generate); examine-only skips all of that -- the cases already exist.
    # The pipeline object holds no per-call mutable state (step_0/step_1 only read self.*
    # and shell out to a fresh subprocess per stack), so it is shared read-only across the
    # worker threads; per-stack writes are isolated by the atomic case number.
    node_by_func = _load_dkg_index() if generate_new else {}
    pipe = EvaluationOrchestrator(CFG_EVAL_PATH).pipeline if generate_new else None

    # ----------------------------------------------------------------------- #
    # Resolve the alibaba run settings ONCE (stable across iterations) so the
    # orchestrator can run immediately after each case is generated.
    # ----------------------------------------------------------------------- #
    alibaba_mode = ALIBABA_MODE
    # The subject's provider key is DERIVED from SUBJECT_MODEL (alibaba/ -> ALIBABA_API_KEY,
    # qwen/ -> OPENROUTER_API_KEY, claude -> ANTHROPIC_API_KEY) so the examine gate matches the
    # actual call routing in orchestrate._get_response_from_prompt.
    _subj_key = _provider_env_var(SUBJECT_MODEL)
    _have_subj_key = bool(os.environ.get(_subj_key, "").strip())
    if generate_new:
        if alibaba_mode == "examine" and not _have_subj_key:
            print(f"{_subj_key} not set; falling back to alibaba_physics build-only (deterministic).")
            alibaba_mode = "build-only"
    else:
        # examine-only: there is nothing to build; the subject key is REQUIRED (else the whole
        # point -- testing the subject -- cannot run). Mirror the former continue driver.
        if not _have_subj_key:
            print(f"ERROR: {_subj_key} is not set -- examine-only mode needs the subject "
                  f"({SUBJECT_MODEL}) key. Aborting.")
            sys.exit(1)
        if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
            print("WARNING: ANTHROPIC_API_KEY not set -- judges/rephrase/answer-extraction "
                  "degrade (opus-4.8 calls fall back / no-op). Continuing.")
    alibaba_cfg, judge_roles, author_with_llm = _build_alibaba_cfg()
    # In examine mode, call the subject/judges through the SAME routine the eval uses
    # for the model-under-test in step_1b (orchestrate_evaluation_physics
    # ._get_response_from_prompt), so a "stumped" verdict is faithful to the real eval
    # (identical provider routing / request body / retry / parsing). temperature stays
    # per-role (>0) so the trials remain independent samples. CappedModelClient wraps it
    # so every .complete() across all worker + examine-trial threads takes a global slot
    # (<= MAX_CONCURRENT_MODEL_CALLS in flight). It is stateless per call -> thread-safe.
    exam_client = (
        CappedModelClient(Step1bRoutineClient(alibaba_cfg))
        if alibaba_mode == "examine" else None
    )
    _llm_hardness_live = USE_LLM_HARDNESS and bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())
    print(f"RUN MODE: {'GENERATE + examine (orchestrate step 0+1+2)' if generate_new else 'EXAMINE-ONLY (step 2 on undone factory cases)'}")
    print(f"alibaba mode: {alibaba_mode} | out-root: {ALIBABA_OUT_ROOT}")
    print(f"Parallel: {LOOP_MAX_WORKERS} worker thread(s) | "
          f"<= {MAX_CONCURRENT_MODEL_CALLS} concurrent model call(s) | "
          f"{'FRESH start (wipe aggregates)' if (generate_new and FRESH_START) else 'RESUME/accumulate'}")
    print(f"Models: subject={SUBJECT_MODEL} | judges={JUDGE_MODELS or '(none)'} | "
          f"authoring={AUTHORING_MODEL or 'deterministic'}")
    _rephrase_live = ENABLE_ALIBABA_REPHRASE and bool(
        os.environ.get("ANTHROPIC_API_KEY", "").strip()
        or os.environ.get("OPENROUTER_API_KEY", "").strip()
    )
    print(f"Question rephrase: {'on' if ENABLE_ALIBABA_REPHRASE else 'off'} "
          f"({'live (opus-4.8)' if _rephrase_live else 'no-op without ANTHROPIC/OPENROUTER key'})")
    if generate_new:
        if SELECT_HARDEST_EQUATION:
            print(f"Equation selection: hardest "
                  f"({'opus-4.8 re-rank (ANTHROPIC_API_KEY set)' if _llm_hardness_live else 'deterministic only'})")
        else:
            print("Equation selection: uniform random over the entire domain")

    # Aggregate Alibaba samples across EVERY case -> one submission-ready JSONL
    # (compact, append-only, the LIVE source of truth) plus a PRETTY samples.json
    # (rebuilt FROM the jsonl on disk, at the end and after each worker finishes -- never
    # from per-process memory, so it is correct across threads AND separate processes).
    agg_jsonl_path = Path(ALIBABA_OUT_ROOT) / "samples.jsonl"
    agg_json_path = Path(ALIBABA_OUT_ROOT) / "samples.json"
    stumped_v1_path = Path(ALIBABA_OUT_ROOT) / "stumped_v3.json"
    agg_jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    if generate_new and FRESH_START:
        # examine-only always resumes (never wipe what we are appending to).
        # Single-process clean run only (a 2nd process starting fresh would erase the
        # first's work -- see the FRESH_START note up top).
        agg_jsonl_path.write_text("", encoding="utf-8")
        agg_json_path.write_text("[]", encoding="utf-8")
        stumped_v1_path.unlink(missing_ok=True)
    else:
        if not agg_jsonl_path.exists():
            agg_jsonl_path.write_text("", encoding="utf-8")
        if not agg_json_path.exists():
            agg_json_path.write_text("[]", encoding="utf-8")

    # ----------------------------------------------------------------------- #
    # Shared state + coordination for the worker pool.
    #   * select_lock     - domain/equation sampling + the used_seeds set + the per-domain
    #                       func cache (numpy/pandas .sample is not thread-safe).
    #   * counts_lock     - the run-summary counters.
    #   * print_lock      - flush each iteration's log as ONE block so 48 workers don't
    #                       interleave lines.
    #   * *_thread_lock + *_filelock - serialize each shared-file read-modify-write across
    #                       THIS process's threads (thread lock) AND across separate OS
    #                       processes (filelock): stumped_v1.json append, samples.jsonl
    #                       append. (case_N.json allocation is guarded inside
    #                       _allocate_stack the same way.)
    # ----------------------------------------------------------------------- #
    select_lock = threading.Lock()
    counts_lock = threading.Lock()
    print_lock = threading.Lock()
    stumped_thread_lock = threading.Lock()
    samples_thread_lock = threading.Lock()
    stumped_filelock = FileLock(str(stumped_v1_path) + ".lock")
    samples_filelock = FileLock(str(agg_jsonl_path) + ".lock")

    # Domain table loaded ONCE (was reloaded twice per iteration -> ~96 concurrent
    # full-graph JSON loads at 48 workers); per-domain equation lists cached on first use.
    # Generation-only: examine-only never selects an equation, so skip the heavy graph load.
    domains_df = dkg_main(argv=["--config", CFG_DKG_PATH, "domains"]) if generate_new else None
    domain_funcs_cache: dict[str, list[str]] = {}

    used_seeds: set[str] = set()      # func_names already built this run (avoid duplicates)
    stop_event = threading.Event()
    key_abort = ka.KeyAbort()         # tripped on any worker's key/auth/limit error -> abort + clean
    iter_counter = itertools.count(1)
    # "stumped_high_water" = the largest length the unified file was ever reported to have BY THE
    # WRITER HOLDING ITS LOCK. Distinct from "stumped" (a row counter): a live count BELOW the
    # mark means entries that were demonstrably written are gone. See _stump_loss.
    stats = {"samples": 0, "stumped": 0, "iterations": 0, "examined_skipped": 0,
             "examined_failed": 0, "stumped_high_water": 0}

    def _emit(lines: list[str]) -> None:
        with print_lock:
            print("\n".join(lines))

    def _count_stumped() -> int:
        # Serialize the count READ against the appender: on Windows os.replace fails if
        # another thread/process holds the destination open, so a lock-free read colliding
        # with the atomic append would make the append raise -> a stumped row silently
        # dropped and the termination counter stalled. Reading under the SAME lock the
        # appender uses removes the collision entirely.
        with stumped_thread_lock, stumped_filelock:
            return _count_unified_cases(stumped_v1_path)

    def _note_stump_total(appended) -> None:
        """Raise the high-water mark to the file length the locked writer just reported."""
        if not appended:
            return
        with counts_lock:
            _t = int(appended.get("total") or 0)
            if _t > int(stats.get("stumped_high_water") or 0):
                stats["stumped_high_water"] = _t

    def _stump_loss() -> int:
        """Entries the unified stumped file has LOST since the last append, else 0.

        Twin of ``_stump_loss`` in pipeline_physics_general; see it for the full rationale. In
        short: compare against the writer-reported high-water mark, NOT against a row counter,
        because an append that UPDATES an existing case_id in place bumps the counter without
        growing the file and would false-positive on every re-run. Checked in the worker loop so
        a loss halts the run in seconds instead of surfacing (or not) in the closing summary."""
        with counts_lock:
            mark = int(stats.get("stumped_high_water") or 0)
        if not mark:
            return 0
        return max(0, mark - _count_stumped())

    def _select_domain_and_equation():
        """Pick a weighted-random domain and one equation in it, avoiding seeds already
        used this run. Serialized (numpy/pandas .sample + the shared used_seeds set are
        not thread-safe). Returns (domain, seed, rationale) or (None, None, None)."""
        with select_lock:
            domain = domains_df.sample(n=1, weights="probability").iloc[0]["domain"]
            funcs = domain_funcs_cache.get(domain)
            if funcs is None:
                eqs = dkg_main(argv=["--config", CFG_DKG_PATH, "list", "--domain", domain])
                funcs = [f for f in pd.DataFrame(eqs).func_name.to_list() if f in node_by_func]
                domain_funcs_cache[domain] = funcs
            if not funcs:
                return domain, None, None  # keep the chosen domain for the skip log
            if SELECT_HARDEST_EQUATION:
                # NB: with USE_LLM_HARDNESS this calls the LLM while holding select_lock,
                # serializing selection across workers; tolerable because the default is
                # the fast random path below.
                seed, rationale = pick_hardest_equation(
                    funcs, node_by_func,
                    exclude=used_seeds, use_llm=USE_LLM_HARDNESS, top_k=HARDNESS_LLM_TOP_K,
                )
            else:
                avail = [f for f in funcs if f not in used_seeds] or funcs
                seed = random.choice(avail)
                rationale = {
                    "method": "random(domain)", "chosen": seed, "chosen_score": 0.0,
                    "n_candidates": len(avail), "deterministic_top": [],
                }
            used_seeds.add(seed)
            return domain, seed, rationale

    def _run_iteration(worker_id: int, iteration: int) -> None:
        # Count every ATTEMPT (matches the original loop, which counted at the top of every
        # pass, including no-usable-equation skips and case-generation failures).
        with counts_lock:
            stats["iterations"] += 1
        log: list[str] = []
        have = _count_stumped()
        log.append(f"\n===== [w{worker_id}] iter {iteration} | stumped {have}/{TARGET_STUMPED_CASES} =====")
        start = time()

        domain, seed, rationale = _select_domain_and_equation()
        if domain is None or seed is None:
            log.append(f"  (no usable equations in {domain}; skipping)")
            _emit(log)
            return
        log.append(f"  domain={domain} | equation [{rationale['method']}, "
                   f"score={rationale['chosen_score']}]: {seed}")

        # Atomically claim the next case_N.json (cross thread + cross process).
        stack_obj = {"domain": domain, "dynamical_problem": "", "equations": [seed]}
        stack_path = _allocate_stack(stack_obj)
        log.append(f"  stack -> {stack_path.name}")

        # PHYSICS difficulty mix (no stressors, no images per request); the two transform
        # gates are applied sparingly (they reject slices that are not coord/frame-dependent).
        units_mix = "off"
        require_coordinate_transform = False
        require_frame_change = False
        r = random.random()
        if r < 0.15:
            require_coordinate_transform = True
        elif r < 0.30:
            require_frame_change = True

        # Drive orchestrate_evaluation_physics: step 0 -> step 1, then STOP. Pre-seed the
        # seeds path so cleanup works even if step 0 fails before returning.
        seeds_file = SEEDS_DIR / f"{stack_path.stem}_seeds.json"
        try:
            seeds_file = pipe.step_0_flatten(stack_path)
            # Hold one global model-call slot for the whole case-generation subprocess (it
            # issues Opus calls the in-process semaphore cannot otherwise see), so total
            # concurrent Opus (gen + examine + strip) stays under MAX_CONCURRENT_MODEL_CALLS.
            with model_call_slot():
                factory = pipe.step_1_generate(
                    seeds_file,
                    combined=True,
                    use_stressors=False,                  # per request: no stressors
                    units_mix=units_mix,
                    require_coordinate_transform=require_coordinate_transform,
                    require_frame_change=require_frame_change,
                    use_image=False,                      # per request: no images
                    phys_constants_state=True,            # always: every physical constant given with its value
                    round_order_to_state=True,            # always: state the rounding order / sig figs
                    textbook_only=TEXTBOOK_ONLY,          # ALIBABA_TEXTBOOK_ONLY=1 -> pure textbook Q&A
                )
        except Exception as exc:  # noqa: BLE001 - one bad slice must not kill the worker
            if ka.is_key_error(str(exc)) and key_abort.trip(f"key/auth error (generation): {exc}"):
                stop_event.set()
                log.append("  !!! KEY/AUTH ERROR (generation, Anthropic) -> ABORTING run")
            log.append(f"  !!! case generation failed for {stack_path.stem}: {exc} "
                       f"(deleting stack + seeds)")
            stack_path.unlink(missing_ok=True)
            seeds_file.unlink(missing_ok=True)
            _emit(log)
            return

        produced = [
            d for d in sorted(factory.iterdir())
            if d.is_dir()
            and (d / "prompt.md").exists()
            and (d / "ideal_response.md").exists()
            and (d / "ground_truth.json").exists()
        ] if factory.exists() else []
        log.append(f"  step 1 produced {len(produced)} case dir(s) under {factory.name}")

        for case_dir in produced:
            prompt_md = case_dir / "prompt.md"
            ideal_md = case_dir / "ideal_response.md"
            gt_json = case_dir / "ground_truth.json"

            # LIMITATION 1: a prompt with MORE THAN ONE question is dropped here -- not
            # split, not authored, Qwen not contacted. (The frame/coordinate/regime
            # declaration is prose, not a question; see _question_count.)
            try:
                _gt_obj = json.loads(gt_json.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                _gt_obj = {}
            _nq = _question_count(_gt_obj)
            if _nq != 1:
                log.append(f"  SKIP {case_dir.name} (multi-question: {_nq}) -> Qwen not contacted")
                continue

            # The question-rephrase + ideal-response strip passes run INSIDE alibaba_run
            # (orchestrator.run_orchestration), on the alibaba_physics_examples COPY only;
            # the SOURCE prompt/ideal here are left untouched. Enabled via ALIBABA_REPHRASE.
            try:
                summary = alibaba_run(
                    prompt_md, ideal_md, gt_json, ALIBABA_OUT_ROOT,
                    mode=alibaba_mode,
                    trials=ALIBABA_TRIALS,
                    max_workers=ALIBABA_MAX_WORKERS,
                    cfg=alibaba_cfg,
                    exam_client=exam_client,            # capped, step_1b-faithful client
                    judge_roles=judge_roles,
                    author_with_llm=author_with_llm,
                )
            except Exception as exc:  # noqa: BLE001 - one bad case must not kill the worker
                tb = traceback.format_exc()
                if ka.is_key_error(str(exc)) and key_abort.trip(f"key/auth error (examine): {exc}"):
                    stop_event.set()
                    log.append("  !!! KEY/AUTH ERROR (examine, Qwen/Anthropic) -> ABORTING run")
                log.append(f"  !!! alibaba_physics failed for {case_dir.name}: {exc!r}")
                try:
                    (case_dir / "error.txt").write_text(tb, encoding="utf-8")
                except OSError:
                    pass
                continue

            # Resolve+write each produced results.json's CANONICAL subdomain/tertiary_domain
            # (domain stays "physics"); the returned {dir: (sub, tert)} map is reused below for the
            # stumped entry so the prompt-driven remap runs ONCE per case. Annotation only -- never GT.
            _domain_map = _augment_summary_results(summary)

            rows = _collect_samples(summary)
            # Append to the LIVE samples.jsonl under the cross-thread + cross-process lock.
            with samples_thread_lock, samples_filelock:
                with agg_jsonl_path.open("a", encoding="utf-8") as _agg:
                    for _r in rows:
                        _agg.write(json.dumps(_r, ensure_ascii=False) + "\n")
            n_emitted = len(rows)
            n_stumped = sum(1 for _r in rows if _r.get("stumped_qwen"))
            with counts_lock:
                stats["samples"] += n_emitted
                stats["stumped"] += n_stumped

            dirs = summary.get("dirs", [])
            # Fail-fast: a case "failed" if >=3 trials hit a key/auth error or came back empty.
            # record() trips only on a sustained failure RATE (a broken provider), not on a single
            # transient empty -> a working run is never wiped by one bad case.
            _failed_case = any(ka.case_failed(Path(_dd), ALIBABA_TRIALS) for _dd in dirs)
            if key_abort.record(_failed_case, dirs[0] if dirs else "(no dirs)"):
                stop_event.set()
                log.append("  !!! PROVIDER BROKEN (sustained failure rate) -> ABORTING run")
            results = summary.get("results", [])
            n_examined = sum(1 for rr in results if rr.get("examined"))
            n_success = sum(rr.get("n_success", 0) for rr in results)
            log.append(f"  case {summary.get('case_id') or '(unknown)'} -> "
                       f"{len(dirs)} dir(s) [{summary.get('mode')}]; emitted {n_emitted} "
                       f"sample(s) ({n_stumped} stumped Qwen >=3/{ALIBABA_TRIALS})"
                       + (f"; examined {n_examined}, {n_success} SUCCESS" if n_examined else ""))

            # Per-dir APPEND to the unified stumped_v1.json, serialized across threads AND
            # processes so concurrent appends never lose a row or duplicate an id.
            for d in dirs:
                case_json = Path(d) / f"{Path(d).name}.json"
                # Reuse the canonical (subdomain, tertiary_domain) already resolved for this dir's
                # results.json (computed BEFORE the lock -- the LLM remap must never run while the
                # stumped file lock is held). Fall back to a fresh per-dir resolve if it's missing.
                _sub_d, _tert_d = _domain_map.get(str(Path(d))) or _resolve_domains_for_dir(d)
                try:
                    with stumped_thread_lock, stumped_filelock:
                        appended = append_case_from_folder(
                            case_json, stumped_v1_path, min_stumped=ALIBABA_STUMP_MIN
                        )
                        # Overwrite the freshly-appended stumped_v3 entry's domain keys with the
                        # SAME canonical pair, under the same lock (append copied the raw keys).
                        if appended is not None:
                            # case_dir -> graduate_level comes from the RAW corpus domain, not
                            # from _sub_d (canonical_remap may have rewritten it).
                            _augment_stumped_entry(
                                stumped_v1_path, appended["id"], _sub_d, _tert_d,
                                case_dir=Path(d)
                            )
                except Exception as exc:  # noqa: BLE001 - append must not kill the worker
                    log.append(f"    !! stumped_v1 append failed for {Path(d).name}: {exc!r}")
                    appended = None
                if appended is not None:
                    _note_stump_total(appended)
                    log.append(f"    stumped_v1: {appended['action']} id={appended['id']} "
                               f"(total {appended['total']}) <- {Path(d).name}")

        elapsed = time() - start
        minutes, seconds = divmod(elapsed, 60)
        log.append(f"  [w{worker_id}] {stack_path.stem} done in {int(minutes)}m {seconds:.1f}s")
        _emit(log)

    def _worker(worker_id: int) -> None:
        # Generate cases until stumped_v1.json holds TARGET_STUMPED_CASES (the ONLY ending
        # flag). _count_stumped() reads under the append lock (see its note). Up to
        # ~LOOP_MAX_WORKERS iterations may already be in flight when the target is crossed,
        # so the final count can overshoot by roughly the worker count -- those extra
        # stumped cases are still valid output and are kept (discarding paid work is worse).
        while not stop_event.is_set():
            # A file that has SHRUNK is run-fatal: every further iteration appends onto a set that
            # already lost entries, and the shipped file drifts further from the run's real yield.
            # Nothing is unrecoverable -- each stumped case is complete in its own dir.
            _lost = _stump_loss()
            if _lost:
                key_abort.trip(f"unified stumped file lost {_lost} entrie(s) -- rebuild the set "
                               f"from the case dirs; no case data is lost")
                stop_event.set()
                break
            if _count_stumped() >= TARGET_STUMPED_CASES:
                stop_event.set()
                break
            iteration = next(iter_counter)
            try:
                _run_iteration(worker_id, iteration)
            except Exception:  # noqa: BLE001 - a crashed iteration must not kill the worker
                with print_lock:
                    print(f"[w{worker_id}] iteration {iteration} crashed:\n{traceback.format_exc()}")
            if _stump_loss():
                stop_event.set()
                break
            if _count_stumped() >= TARGET_STUMPED_CASES:
                stop_event.set()
                break

    # ----------------------------------------------------------------------- #
    # EXAMINE-ONLY worker (folded-in continue driver): run step 2 (rephrase/strip +
    # Qwen stumping) on ONE already-generated factory case. Shares the SAME exam_client /
    # cfg / locks / key_abort as the generate path; the early key_abort skip + single-
    # question gate + sustained-failure-rate abort all match _run_iteration's examine half.
    # ----------------------------------------------------------------------- #
    def _examine_target(d: Path) -> None:
        log = [f"[{d.name}]"]
        try:
            if key_abort.is_set():
                with counts_lock:
                    stats["examined_skipped"] += 1
                log.append("  SKIP (run aborted by a key/auth error)")
                return
            prompt_md = d / "prompt.md"
            ideal_md = d / "ideal_response.md"
            gt_json = d / "ground_truth.json"
            try:
                _gt = json.loads(gt_json.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                _gt = {}
            if _question_count(_gt) != 1:
                with counts_lock:
                    stats["examined_skipped"] += 1
                log.append("  SKIP (multi-question -> Qwen not contacted)")
                return

            summary = alibaba_run(
                prompt_md, ideal_md, gt_json, ALIBABA_OUT_ROOT,
                mode=alibaba_mode,
                trials=ALIBABA_TRIALS,
                max_workers=ALIBABA_MAX_WORKERS,
                cfg=alibaba_cfg,
                exam_client=exam_client,
                judge_roles=judge_roles,
                author_with_llm=author_with_llm,
            )

            _dirs = summary.get("dirs", [])
            # Same fail-fast as the generate path: a case "failed" when >=3 trials hit a
            # key/auth error or came back empty; record() trips only on a sustained failure
            # RATE (a broken provider), never on a single transient -> one bad case never wipes.
            _failed_case = any(ka.case_failed(Path(_dd), ALIBABA_TRIALS) for _dd in _dirs)
            if key_abort.record(_failed_case, d.name):
                stop_event.set()
                log.append("  !!! PROVIDER BROKEN (sustained failure rate) -> ABORTING run")

            # Resolve+write each results.json's CANONICAL subdomain/tertiary_domain (domain stays
            # "physics"); reuse the returned map for the stumped entry so the prompt-driven remap
            # runs ONCE per case. Annotation only -- never GT.
            _domain_map = _augment_summary_results(summary)
            rows = _collect_samples(summary)
            with samples_thread_lock, samples_filelock:
                with agg_jsonl_path.open("a", encoding="utf-8") as _agg:
                    for _r in rows:
                        _agg.write(json.dumps(_r, ensure_ascii=False) + "\n")
            n_stump = sum(1 for _r in rows if _r.get("stumped_qwen"))
            for _dd in _dirs:
                case_json = Path(_dd) / f"{Path(_dd).name}.json"
                # Reuse the canonical pair resolved for this dir's results.json (computed BEFORE the
                # lock -- the LLM remap must never run while the stumped file lock is held).
                _sub_d, _tert_d = _domain_map.get(str(Path(_dd))) or _resolve_domains_for_dir(_dd)
                try:
                    with stumped_thread_lock, stumped_filelock:
                        _appended = append_case_from_folder(case_json, stumped_v1_path, min_stumped=ALIBABA_STUMP_MIN)
                        # Overwrite the freshly-appended stumped_v3 entry's domain keys (same lock).
                        if _appended is not None:
                            _augment_stumped_entry(stumped_v1_path, _appended["id"], _sub_d,
                                                   _tert_d, case_dir=Path(_dd))
                            _note_stump_total(_appended)
                except Exception as exc:  # noqa: BLE001 - append must not kill the worker
                    log.append(f"  !! stumped_v3 append failed for {Path(_dd).name}: {exc!r}")
            with counts_lock:
                stats["samples"] += len(rows)
                stats["stumped"] += n_stump
                stats["iterations"] += 1
            log.append(f"  examined -> {len(rows)} sample(s), {n_stump} stumped Qwen "
                       f">= {ALIBABA_STUMP_MIN}/{ALIBABA_TRIALS}")
        except Exception as exc:  # noqa: BLE001 - one bad case must not kill the pool
            if ka.is_key_error(str(exc)):
                if key_abort.trip(f"key/auth error: {exc}"):
                    stop_event.set()
                    log.append("  !!! KEY/AUTH ERROR (exception) -> ABORTING run")
            elif key_abort.record(True, f"exception: {exc}"):
                stop_event.set()
                log.append("  !!! PROVIDER BROKEN (sustained failure rate) -> ABORTING run")
            with counts_lock:
                stats["examined_failed"] += 1
            log.append(f"  !!! FAILED: {exc!r}")
            try:
                (d / "continue_error.txt").write_text(traceback.format_exc(), encoding="utf-8")
            except OSError:
                pass
        finally:
            _emit(log)

    # In examine-only mode, resolve the undone-target list up front (so the banner can
    # report it and the pool has a fixed work list). No-op in generate mode.
    examine_targets: list[Path] = []
    if not generate_new:
        examine_targets = _resolve_examine_targets()
        try:
            _RESOLVED_TARGETS_FILE.write_text(
                "\n".join(t.name for t in examine_targets) + ("\n" if examine_targets else ""),
                encoding="utf-8")
        except OSError:
            pass
        print(f"EXAMINE-ONLY: {len(examine_targets)} undone factory case(s) "
              f"(no alibaba_physics_examples/<leaf>_1 yet); resolved list -> {_RESOLVED_TARGETS_FILE.name}")
        if not examine_targets:
            print("  Nothing to do (every factory case already examined).")

    overall_start = time()
    pool = ThreadPoolExecutor(max_workers=LOOP_MAX_WORKERS)
    try:
        if generate_new:
            futures = [pool.submit(_worker, w) for w in range(LOOP_MAX_WORKERS)]
            for fut in futures:
                fut.result()  # surface any unexpected worker-level exception
        else:
            list(pool.map(_examine_target, examine_targets))  # fixed undone-target work list
    except KeyboardInterrupt:
        print("\n!! interrupted -- signalling workers to stop after their in-flight iteration...")
    finally:
        # Always: stop the workers, wait for in-flight iterations, and rebuild the pretty
        # samples.json from the on-disk jsonl -- so even on Ctrl-C / a worker error the
        # aggregate reflects what was actually produced (the rows live in samples.jsonl).
        stop_event.set()
        pool.shutdown(wait=True)
        with samples_thread_lock, samples_filelock:
            _rebuild_samples_json(agg_jsonl_path, agg_json_path)
        if key_abort.is_set():
            # A worker hit a key/auth/limit error (Qwen subject OR Anthropic gen/judge) -> delete
            # every folder that did not finish cleanly (incomplete or key-error), prune+renumber
            # stumped_v3.json and re-sync samples, so a dead/exhausted key leaves no false stumps.
            print("\n" + "!" * 78)
            print(f"RUN ABORTED -- key/auth error: {key_abort.reason}")
            print("Cleaning up unfinished + key-error folders, stumped_v3.json, and samples ...")
            _summ = ka.cleanup_unfinished(ALIBABA_OUT_ROOT, stumped_v1_path, ALIBABA_TRIALS)
            print(f"  removed {_summ['removed_folders']} folder(s) | "
                  f"stumped_v3: pruned {_summ['stumped_pruned']} -> {_summ['stumped_now']} | "
                  f"samples: dropped {_summ['samples_dropped']} -> {_summ['samples_now']}")
            print("!" * 78)

    # ----------------------------------------------------------------------- #
    # Run summary.
    # ----------------------------------------------------------------------- #
    try:
        _disk_total = len(json.loads(agg_json_path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError):
        _disk_total = None
    total_samples = stats["samples"]
    total_stumped = stats["stumped"]
    _final_stumped = _count_unified_cases(stumped_v1_path)
    _wall = time() - overall_start
    _wm, _ws = divmod(_wall, 60)
    if generate_new:
        _scope = f" across {stats['iterations']} iteration(s) ({len(used_seeds)} distinct seed(s))"
    else:
        _scope = (f" across {stats['iterations']} examined case(s) "
                  f"(skipped {stats['examined_skipped']}, failed {stats['examined_failed']})")
    print(f"\n========== DONE: {total_samples} sample(s) added this run"
          + (f" ({_disk_total} total in samples.jsonl)" if _disk_total is not None else "")
          + _scope
          + f" in {int(_wm)}m {_ws:.1f}s on {LOOP_MAX_WORKERS} worker(s) ==========")
    print(f"Aggregated samples (readable): {agg_json_path}")
    print(f"Aggregated samples (JSONL):    {agg_jsonl_path}")
    print(f"Unified stumped cases:         {stumped_v1_path}")
    if generate_new:
        _tgt = ("-> TARGET REACHED." if _final_stumped >= TARGET_STUMPED_CASES
                else f"(target {TARGET_STUMPED_CASES}).")
        print(f"  Stumped cases in stumped_v3.json: {_final_stumped} {_tgt}")
    else:
        print(f"  Stumped cases in stumped_v3.json: {_final_stumped} (examine-only; no target).")
    # Last line of defence, mirroring pipeline_physics_general: never let a truncated set look
    # finished. The in-loop _stump_loss check should already have halted; if it somehow did not,
    # say so here rather than print a plausible number and ship it.
    _mark = int(stats.get("stumped_high_water") or 0)
    if _mark and _final_stumped < _mark:
        print(f"  !! WARNING: this file once held {_mark} entries but now holds {_final_stumped} "
              f"-- {_mark - _final_stumped} were LOST. Every stumped case is still complete in "
              f"its own dir; rebuild the set from there before shipping it.")
    # Name the model that actually ran: SUBJECT_MODEL is configurable and the literal "Qwen"
    # is wrong the moment it is not a Qwen (and doubly so once the case examiner is enabled,
    # since THAT is typically the Qwen).
    print(f"  Subject {SUBJECT_MODEL} stumped (>=3/{ALIBABA_TRIALS}) on "
          f"{total_stumped} of {total_samples} sample(s).")

    # Set-level question-type proportions (guidelines §3.2: MCQ < 40%, numerical/formula > 60%).
    _mix = audit_question_type_mix(stumped_v1_path)
    print(f"  Question-type mix ({_mix['n']} case(s)): {_mix['counts']} | "
          f"MCQ {_mix['pct_mcq']:.1f}% ({'OK' if _mix['mcq_under_40'] else 'VIOLATED <40%'}), "
          f"numerical+formula {_mix['pct_numerical_formula']:.1f}% "
          f"({'OK' if _mix['numerical_over_60'] else 'VIOLATED >60%'})")
    for _iss in _mix["issues"]:
        print(f"  !! question-type mix: {_iss}")
    if total_samples and alibaba_mode == "build-only":
        print("  NOTE: build-only run (no OPENROUTER_API_KEY) -> no examination was performed, "
              "so stumped_qwen=False and qwen_stumped_count=0 on every sample. "
              "Re-run with OPENROUTER_API_KEY set to populate the stumping fields.")
