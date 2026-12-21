"""LLM question-rephrase pass: rewrite a generated physics prompt into the approved
single-ask "Alibaba" phrasing style.

Client requirement (the client reviewed our generated questions): the submitted
QUESTION must

  1. be a SINGLE self-contained ask -- no multi-step / numbered-task structure;
  2. carry NO "reporting instructions" block -- no frame/coordinate/regime/units
     declaration paragraph and no SI / scientific-notation / significant-figures
     paragraph ("Supply any required physical constants from your own knowledge");
  3. carry NO "Show your full working" / "Show all your steps" instruction;
  4. read in the phrasing TYPE of the client-approved examples
     (``tracer_process/processes/physics/alibaba_questions_examples/...`` column B).

This pass runs an LLM (claude-opus-4-8, via the shared :func:`_call_opus` routing the
other alibaba passes use) that rewrites ``prompt.md`` in that style. It is SURGICAL:
the scenario and EVERY given numeric value/unit are preserved; only the reporting
block and the "show your working" lines are removed, and the multi-step task list is
collapsed into one ask for the final (synthesis) quantity plus one short answer-form
clause.

Safety -- a content guard (:func:`rephrase_guard`) REJECTS any rewrite that leaves a
forbidden element behind, drops/changes a given (data-number OR an assignment small
integer), wholesale-invents a new value, or has no single ask; on rejection the
ORIGINAL prompt is kept (deterministic fallback), so the LLM can never silently alter
the ground-truth inputs. One stricter retry precedes the fallback. The numeric
backstop reuses :func:`alibaba_physics.latexify.numeric_values`.

The pass is gated by ``ALIBABA_REPHRASE=1`` and an available Anthropic/OpenRouter
key; otherwise it is a no-op. It is applied to the SOURCE ``prompt.md`` BEFORE the
alibaba orchestrator splits/copies it into the single-question dirs and examines it,
so the new wording is what the subject (Qwen) is tested on AND what the emitted
sample / ``stumped_v1.json`` "Question" records.

Scope notes:
  * It rewrites the QUESTION, then strips the ANSWER's now-orphaned declaration
    preamble. Removing the prompt's reporting block (the frame / coordinate / regime /
    modelling-assumptions / unit-system instruction) leaves the gold
    ``ideal_response.md``'s leading "Declaration of setup" / "Modelling assumptions"
    sections (§7: the response "emits the declaration first") answering a question that
    is no longer asked. :func:`strip_ideal_response_file` removes exactly those leading
    declaration sections -- DETERMINISTICALLY (no LLM) and coupled to the post-rephrase
    prompt -- while keeping the worked solution (Calculation / Result / every number)
    byte-for-byte, so the question and answer stay coherent. As with the prompt rewrite,
    the SOURCE case under ``data/`` is untouched; only the ``alibaba_physics_examples``
    copy is rewritten.
  * Propagation to the examined/submitted question relies on the DEFAULT deterministic
    authoring path (``AUTHORING_MODEL=None`` -> ``run_case`` copies the rephrased
    ``prompt.md`` verbatim into ``qa.question``). If LLM authoring is later enabled
    (``AUTHORING_MODEL`` set), ``author_question`` re-derives the question and the
    verbatim rephrased text is not adopted -- enable a verbatim-prompt override there
    too if the rephrase must hold in that mode.

The full, exemplar-rich system / retry prompts live in the sibling data files
``_rephrase_system.txt`` and ``_rephrase_retry.txt`` (kept as data, not inlined, so
their heavy LaTeX/Unicode is never mangled by Python string escaping); short
fallbacks below keep the pass functional if those files are missing.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

# Reuse latexify's notation-normalizing numeric extractor so a value compares equal
# regardless of formatting (``6.797×10²⁶`` / ``6.797\times 10^{26}`` / ``6.797e26``),
# and its Unicode-script folder for the assignment-integer scan.
from .latexify import _normalize_unicode_scripts, numeric_values

_PKG_DIR = Path(__file__).resolve().parent
_SYSTEM_FILE = _PKG_DIR / "_rephrase_system.txt"
_RETRY_FILE = _PKG_DIR / "_rephrase_retry.txt"

_ENABLE_ENV = "ALIBABA_REPHRASE"

# Minimal embedded fallbacks if the prompt data files are missing (degraded but
# functional). The full prompts live in the .txt files beside this module.
_FALLBACK_SYSTEM = (
    "You rewrite ONE physics problem prompt (Markdown) into a single self-contained "
    "question in the approved style. You are a SURGICAL rewriter, not a solver.\n"
    "- KEEP the scenario and EVERY given numeric value and unit EXACTLY (copy digits, "
    "exponents, signs, Greek letters, and Unicode super/subscripts character-for-"
    "character). Keep all LaTeX and any figure/image lines in place.\n"
    "- The LaTeX MUST render perfectly: balance every '$' and '$$', pair every '{'/'}', "
    "'\\left'/'\\right', '\\begin{...}'/'\\end{...}'; WRAP every display environment "
    "('\\begin{align}...', matrices, 'cases', ...) in '$$...$$'; never leave a bare "
    "'\\begin{...}' outside math delimiters or a half-written expression.\n"
    "- DELETE any reporting-instructions section: the 'state the reference frame / "
    "coordinate description / physical regime / modelling assumptions / consistent "
    "unit system you will report in' paragraph AND the 'Report ... in SI units / "
    "scientific notation a x 10^n / significant figures / Supply any required physical "
    "constants from your own knowledge' paragraph.\n"
    "- DELETE every 'Show your full working' / 'Show all your steps' / 'Show your work' "
    "instruction.\n"
    "- DELETE any leading 'Problem N' framing header ('**Problem 1.**', '**Problem 1: "
    "Title**', '## Problem 1 - Title', bare 'Problem 1.'): drop the 'Problem N' label and "
    "start at the scenario; you may keep a short descriptive title. Never number it "
    "'Problem 1'.\n"
    "- REPLACE any multi-step structure ('Tasks (work in order; carry results "
    "forward)', numbered 1./2./3. deliverables, (a)(b)(c) parts) with EXACTLY ONE "
    "imperative ask for the single final/synthesis target quantity (name its symbol), "
    "optionally followed by ONE short answer-form clause (e.g. 'Give your answer as a "
    "single numerical value.', 'Express your answer symbolically in terms of ...').\n"
    "- Do NOT solve, compute, or simplify anything. Output ONLY the rewritten Markdown "
    "-- no preamble, no commentary, no code fences."
)
_FALLBACK_RETRY = (
    "RETRY -- your previous rewrite violated a hard rule. Copy every given number and "
    "unit character-for-character; delete the reporting block and all 'show your "
    "working' lines; output exactly ONE ask for ONE quantity (no Tasks / numbered "
    "deliverables / (a)(b)(c) parts); keep all LaTeX and figure lines; do not solve "
    "it; output ONLY the rewritten Markdown."
)


def _load_prompt(path: Path, fallback: str) -> str:
    try:
        txt = path.read_text(encoding="utf-8")
    except OSError:
        return fallback
    return txt if txt.strip() else fallback


_REPHRASE_SYSTEM = _load_prompt(_SYSTEM_FILE, _FALLBACK_SYSTEM)
_REPHRASE_RETRY = _load_prompt(_RETRY_FILE, _FALLBACK_RETRY)


# --------------------------------------------------------------------------- #
# Markers
# --------------------------------------------------------------------------- #

# BROAD directive markers -- used to strip directive LINES from the SOURCE before
# counting required givens, so the directive's OWN formatting numbers (1×10⁻³→0.001,
# 1×10⁴→10000, the "a∈[1,10)" 10) are never demanded of the rewrite, regardless of the
# header wording. This is header-AGNOSTIC: the directive content line always carries
# "scientific notation" / "a∈[1,10)" / a magnitude threshold, so we strip by line
# CONTENT, not by a "Reporting instructions" header (the generator also emits
# "Reporting conventions", "Reporting requirements", "...for your solution", a
# standalone "**Before any calculation**" paragraph, or a bare directive sentence).
_DIRECTIVE_STRIP_MARKERS = re.compile(
    r"(?i)(?:"
    r"reporting\s+(?:instructions|conventions|requirements)"
    r"|before\s+any\s+calculation"
    r"|before\s+(?:solving|you\s+begin)\b"
    r"|(?:state|declare|specify|identify)\s+the\s+(?:reference\s+)?frame"
    r"|coordinate\s+(?:description|system|/?representation)"
    r"|physical\s+regime\s+you\s+are\s+working"
    r"|consistent\s+unit\s+system|consistent\s+units\b"
    r"|unit\s+system\s+(?:in\s+which\s+)?you\s+will\s+report|you\s+will\s+report\s+in"
    r"|scientific\s+notation"
    r"|\ba\s*(?:∈|\\in|\bin\b)\s*\[\s*1\s*,\s*10\s*\)"
    r"|\ba\s*(?:×|·|x|\\times|\\cdot)\s*10\s*(?:ⁿ|\^\s*\{?\s*n\b)"
    r"|magnitude\b.{0,40}?10\s*[\^ⁿ]"
    r"|(?:below|at\s*/?\s*above)\s+\d?\s*[.,]?\d*\s*[×x·]?\s*10\s*[\^⁻]"
    r"|\b\d+\s*(?:significant\s+figures?|sig\.?\s*figs?|s\.?f\.?\b|decimal\s+places?)"
    r"|(?:significant\s+figures?|sig\.?\s*figs?|decimal\s+places?)\b"
    r"|state\s+the\s+unit\s+explicitly"
    r"|supply\s+any\s+required\s+physical\s+constants"
    r"|from\s+your\s+own\s+knowledge"
    r"|this\s+preamble\s+is\s+required"
    r"|convert\s+all\s+inputs\s+into\s+one\s+consistent"
    r")"
)

# NARROW reporting signatures -- used to REJECT a candidate that left a reporting/
# declaration sentence behind, and to decide whether a source even needs rephrasing.
# Deliberately EXCLUDES bare "scientific notation" / "significant figures": those are
# legitimate in an approved answer-form clause ("... in scientific notation to three
# significant figures"). The unambiguous directive signature "a∈[1,10)" IS kept (it
# never appears in a clean answer-form clause).
_REPORTING_FORBIDDEN = re.compile(
    r"(?i)(?:"
    r"reporting\s+(?:instructions|conventions|requirements)"
    r"|before\s+any\s+calculation"
    r"|before\s+(?:solving|you\s+begin)\b"
    r"|(?:state|declare|specify|identify)\s+the\s+(?:reference\s+)?frame"
    r"|coordinate\s+(?:description|system|/?representation)"
    r"|physical\s+regime\s+you\s+are\s+working"
    r"|(?:state|note|specify|identify|declare)\s+the\s+(?:physical\s+)?regime\b"
    r"|modell?ing\s+assumptions?|assumptions?\s+you\s+(?:adopt|make)"
    r"|sign\s+conventions?\s+you\s+(?:adopt|use|choose)"
    r"|consistent\s+unit\s+system|consistent\s+units\b"
    r"|unit\s+system\s+(?:in\s+which\s+)?you\s+will\s+report|you\s+will\s+report\s+in"
    r"|units?\s+you\s+will\s+(?:use|report|work)|state\s+the\s+units?\b"
    r"|\ba\s*(?:∈|\\in|\bin\b)\s*\[\s*1\s*,\s*10\s*\)"
    r"|\ba\s*(?:×|·|x|\\times|\\cdot)\s*10\s*(?:ⁿ|\^\s*\{?\s*n\b)"
    r"|supply\s+any\s+required\s+physical\s+constants"
    r"|from\s+your\s+own\s+knowledge"
    r"|this\s+preamble\s+is\s+required"
    r"|convert\s+all\s+inputs\s+into\s+one\s+consistent"
    r")"
)

_SHOW_WORKING = re.compile(
    r"(?i)show\s+(?:your\s+full\s+working|all\s+your\s+steps|your\s+work(?:ings?)?)"
    r"|derive\s+(?:it\s+)?step[-\s]by[-\s]step"
)

# Multi-step task STRUCTURE phrasing (the connectives of a numbered task list). Tight
# enough not to clip incidental prose like "operators that work in ordered pairs".
_MULTISTEP_MARKERS = re.compile(
    r"(?i)tasks?\b[^\n]{0,40}work\s+in\s+order"
    r"|work\s+in\s+order\s*[;:,(]"
    r"|carry\s+(?:the\s+)?results?\s+forward"
)

_ASK_VERB = re.compile(
    r"(?i)\b(?:determine|calculate|compute|evaluate|find|derive|obtain|estimate"
    r"|express|what\s+is|what\s+are)\b"
)
# A leading numbered DELIVERABLE line that is itself an ask (not an enumerated given).
_NUMBERED_ASK = re.compile(
    r"(?im)^\s*\d+[.)]\s+(?=.*\b(?:determine|calculate|compute|evaluate|find|derive"
    r"|obtain|estimate|express|what\s+is|what\s+are)\b)"
)
_LETTER_PART = re.compile(r"(?im)^\s*\(([a-e])\)\s+\S")

# Illustrative example numbers in an answer-form clause are NOT solver data.
_EG_SPAN = re.compile(r"(?i)\((?:e\.?\s*g\.?|for\s+example|such\s+as|i\.?\s*e\.?)[^)]*\)")
_ILLUSTRATIVE: frozenset[float] = frozenset({1.23, 1.23e30})

# The directive's own sci-notation skeleton numbers -- used ONLY as a last-resort
# backstop if a line-strip over-removes (required would otherwise be empty).
_DIRECTIVE_SKELETON: frozenset[float] = frozenset({10.0, 0.001, 10000.0})

# Small integer GIVENS presented in an assignment context ("n = 5", "Z: 3", "**4**").
_ASSIGN_SMALL_INT = re.compile(r"(?:[=:]|\*\*)\s*([-+]?\d{1,2})\b(?![.\deE^]|\s*[×x·]\s*10)")


# --------------------------------------------------------------------------- #
# Content guard
# --------------------------------------------------------------------------- #


def _strip_directive_lines(md: str) -> str:
    """Source with reporting / show-working / multi-step DIRECTIVE lines removed
    (line-based, header-agnostic). Bounded to matching lines only -- never a greedy
    span -- so it can never swallow a real given bullet or a figure line that follows
    a reporting header."""
    return "\n".join(
        ln for ln in (md or "").splitlines()
        if not (_DIRECTIVE_STRIP_MARKERS.search(ln)
                or _MULTISTEP_MARKERS.search(ln)
                or _SHOW_WORKING.search(ln))
    )


def _strip_eg_spans(text: str) -> str:
    return _EG_SPAN.sub(" ", text or "")


def _data_set(text: str) -> set[float]:
    """Set of DATA numbers: decimals, scientific values, or integers with |v|>=10.
    Tiny structural integers (0..9: exponents, indices, ``1/2``, equation numbers) are
    ignored because a rewrite legitimately moves them around."""
    return {round(v, 9) for v in numeric_values(text) if v != round(v) or abs(v) >= 10}


def _assigned_small_ints(text: str) -> set[float]:
    """Small integer GIVENS (|v|<10) in an assignment context ('n = 5', 'Z: 3', '**4**')
    -- these feed GT but fall below the |v|>=10 data-number floor, so they are guarded
    separately. Structural exponents/indices are not in '=' context, so they are not
    captured."""
    out: set[float] = set()
    for m in _ASSIGN_SMALL_INT.finditer(_normalize_unicode_scripts(text or "")):
        try:
            v = float(m.group(1))
        except ValueError:
            continue
        if v == round(v) and abs(v) < 10:
            out.add(v)
    return out


def _required_data(source_md: str) -> set[float]:
    """The data-numbers a faithful rewrite MUST keep: the source's data-numbers minus
    those that live only on directive lines. Falls back to dropping the directive
    skeleton if a line-strip removed everything (over-strip safety)."""
    required = _data_set(_strip_directive_lines(source_md))
    if not required and _data_set(source_md):
        required = _data_set(source_md) - _DIRECTIVE_SKELETON
    return required


def needs_rephrase(md: str) -> bool:
    """True iff *md* still carries a reporting block, a 'show your working' line, or a
    multi-step task structure -- i.e. the rewrite has work to do. A clean rewrite has
    none of these, so this is also the idempotency check (re-running is a no-op)."""
    return bool(
        _REPORTING_FORBIDDEN.search(md or "")
        or _SHOW_WORKING.search(md or "")
        or _MULTISTEP_MARKERS.search(md or "")
    )


def rephrase_guard(
    source_md: str, candidate_md: str, preserve_texts: list[str] | None = None
) -> tuple[bool, str]:
    """True iff *candidate_md* is a safe rewrite of *source_md*.

    Rejects (-> keep original) when the candidate is empty, leaves a reporting /
    show-working / multi-step element behind, keeps >=2 numbered/lettered deliverables
    or has no ask at all, DROPS or CHANGES a given (data-number OR an assignment small
    integer), invents a new value (illustrative numbers in an 'e.g.' clause are
    excused), or drops a *preserve_texts* sentence (a planted PROCEDURAL_DIVERSION
    stressor -- ONLY that text is protected; all normal stripping still applies).
    Returns ``(ok, reason)``.
    """
    cand = (candidate_md or "").strip()
    if not cand:
        return False, "empty"

    # 0) Preserved sentences (PROCEDURAL_DIVERSION stressor): each must survive VERBATIM
    #    (whitespace-normalized). The diversion is deliberately planted prompt text; a
    #    rewrite that removes or rewords it disarms the stressor.
    cand_norm = " ".join(cand.split())
    for _t in (preserve_texts or ()):
        _tn = " ".join(str(_t).split())
        if _tn and _tn not in cand_norm:
            return False, f"dropped-preserved-text:{_tn[:120]}"

    # 1) No reporting / show-working residue (client rules 2-3), paraphrase-tolerant.
    if _REPORTING_FORBIDDEN.search(cand):
        return False, "forbidden:reporting"
    if _SHOW_WORKING.search(cand):
        return False, "forbidden:show-working"
    if _MULTISTEP_MARKERS.search(cand):
        return False, "forbidden:multistep-phrase"

    # 2) Single self-contained ask (client rule 1): no >=2 numbered/lettered
    #    deliverables, and at least one ask present.
    if len(_NUMBERED_ASK.findall(cand)) >= 2 or len(_LETTER_PART.findall(cand)) >= 2:
        return False, "multi-step-deliverables"
    if not (_ASK_VERB.search(cand) or "?" in cand):
        return False, "no-ask"

    # 3) Numeric integrity: every given preserved (data-numbers + assignment small
    #    integers); no new value invented (illustrative 'e.g.' numbers excused).
    missing = _required_data(source_md) - _data_set(cand)
    if missing:
        return False, f"dropped-or-changed-givens:{sorted(missing)[:6]}"
    missing_ints = _assigned_small_ints(_strip_directive_lines(source_md)) - _assigned_small_ints(cand)
    if missing_ints:
        return False, f"dropped-or-changed-int-givens:{sorted(missing_ints)[:6]}"
    invented = (_data_set(_strip_eg_spans(cand)) - _data_set(source_md)) - _ILLUSTRATIVE
    if invented:
        return False, f"invented-values:{sorted(invented)[:6]}"

    # 4) LaTeX integrity: the rewrite must not BREAK math the source had intact -- an
    #    unbalanced $/$$/brace/\left-\right/\begin-\end makes the question un-renderable.
    #    Only fires when the source itself was well-formed (else it is not the rewrite's
    #    fault, and the deterministic bare-env wrap still repairs the common case).
    cdef = _latex_balance_defect(cand)
    if cdef and not _latex_balance_defect(source_md):
        return False, f"latex-broken:{cdef}"
    return True, "ok"


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def rephrase_enabled() -> bool:
    """Gate: ``ALIBABA_REPHRASE`` truthy AND an Anthropic/OpenRouter key present."""
    if os.environ.get(_ENABLE_ENV, "").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip()
                or os.environ.get("OPENROUTER_API_KEY", "").strip())


def _strip_wrapper(text: str) -> str:
    """Remove an accidental ``` code fence or a leading 'Here is ...:' preamble."""
    s = (text or "").strip()
    s = re.sub(r"^```[A-Za-z]*\s*\n?", "", s)
    s = re.sub(r"\n?```$", "", s).strip()
    return s


# --------------------------------------------------------------------------- #
# Leading "Problem N" framing-header strip (deterministic)
# --------------------------------------------------------------------------- #
#
# The RCGS generator's "F6 problem set / exam" format vehicle makes the model open some
# prompts with a "Problem N" framing header -- "**Problem 1.**", "**Problem 1: Title**",
# "## Problem 1 - Title", "**Problem 1 (Title)**", or a bare "Problem 1.". The approved
# single-ask style carries NO such header (0 in the column-B examples), so the rephrase
# removes the "Problem N" LABEL as a final deterministic step, KEEPING any descriptive
# title. It runs even when the LLM rephrase is a no-op (already single-ask, or no key),
# so the header is stripped regardless. It touches only the leading label -- never a
# number (a numeric backstop in the caller refuses any strip that would drop a value).

_PROBLEM_LABEL_RE = re.compile(r"Problem\s+\d+", re.IGNORECASE)


def _problem_title(inner: str) -> str | None:
    """If *inner* (the text inside a leading bold span / heading) begins with a
    ``Problem N`` label, return the descriptive title that follows it (``''`` when the
    header is title-less); return ``None`` when it is NOT a Problem header (leave it be)."""
    stripped = (inner or "").strip()
    m = _PROBLEM_LABEL_RE.match(stripped)
    if not m:
        return None
    rest = re.sub(r"^[\s:.–—-]+", "", stripped[m.end():].strip())  # drop separators
    if rest.startswith("(") and rest.endswith(")"):                         # 'Problem 1 (Title)'
        rest = rest[1:-1].strip()
    return rest.strip(" .")


def _strip_problem_header(text: str) -> str:
    """Remove a leading ``Problem N`` framing header, keeping any descriptive title.
    Conservative: acts only when the very first token (modulo whitespace) is a bold span,
    an ATX heading, or a bare ``Problem N`` prefix that begins with the label."""
    s = text or ""
    if not s.strip():
        return text
    body = s.lstrip()
    # 1) leading **bold** / __bold__ span
    m = re.match(r"(\*\*|__)(.+?)\1[ \t]*", body, re.DOTALL)
    if m:
        title = _problem_title(m.group(2))
        if title is None:
            return text
        rest = body[m.end():]
        return ((f"{m.group(1)}{title}{m.group(1)}" + rest) if title else rest).lstrip()
    # 2) leading ATX heading '## ...'
    m = re.match(r"(#{1,6}[ \t]+)([^\n]*)", body)
    if m:
        title = _problem_title(m.group(2))
        if title is None:
            return text
        rest = body[m.end():]
        return ((m.group(1) + title + rest) if title else rest).lstrip()
    # 3) bare 'Problem N.' prefix, no markup
    m = re.match(r"Problem\s+\d+\s*[:.–—-]?\s*", body, re.IGNORECASE)
    if m:
        return body[m.end():].lstrip()
    return text


def _rephrase_requested(enable: bool | None) -> bool:
    """Whether rephrasing is intended THIS call. Unlike :func:`rephrase_enabled` this does
    NOT require an API key, so the deterministic header strip still runs in the LLM-no-op
    path (already-clean prompt, or no key). An explicit *enable* wins over the env gate."""
    if enable is not None:
        return bool(enable)
    return os.environ.get(_ENABLE_ENV, "").strip().lower() in {"1", "true", "yes", "on"}


# --------------------------------------------------------------------------- #
# LaTeX integrity — balance check + bare-environment wrapping (deterministic)
# --------------------------------------------------------------------------- #
#
# The math must render. Two failure modes seen in the corpus: (1) a rewrite that
# unbalances `$` / `$$` / braces / `\left`-`\right` / `\begin`-`\end` (rejected by the
# guard so the fix pass repairs it or the original is kept); (2) a display environment
# (`\begin{align*}...\end{align*}`, `\begin{cases}`, matrices, ...) left OUTSIDE any math
# delimiter, which renders as raw text -- deterministically wrapped in `$$...$$` here (the
# corpus uses `$`/`$$` only, so `$$` is the right wrapper). Wrapping only ADDS delimiters,
# so it can never touch a number.

# Display / math-mode environments that must live inside a math delimiter.
_MATH_ENV_RE = re.compile(
    r"\\begin\{(align\*?|equation\*?|aligned|gather\*?|multline\*?|flalign\*?"
    r"|cases|pmatrix|bmatrix|vmatrix|Vmatrix|matrix|smallmatrix|array|split)\}"
    r".*?\\end\{\1\}",
    re.DOTALL,
)


def _latex_balance_defect(text: str) -> str | None:
    """Return a short defect string if *text*'s LaTeX is unbalanced, else ``None``.
    Checks `$$`, inline `$`, braces (ignoring `\\{`/`\\}`), `\\left`/`\\right`, and
    `\\begin`/`\\end` environment names."""
    s = re.sub(r"\\\$", "", text or "")                       # drop escaped \$
    if s.count("$$") % 2:
        return "unbalanced $$"
    s2 = re.sub(r"\$\$.*?\$\$", "", s, flags=re.DOTALL)       # remove $$ spans, then count $
    if s2.count("$") % 2:
        return "unbalanced $"
    sb = re.sub(r"\\[{}]", "", s)                              # ignore escaped braces
    if sb.count("{") != sb.count("}"):
        return "unbalanced braces"
    if len(re.findall(r"\\left\b", s)) != len(re.findall(r"\\right\b", s)):
        return r"unbalanced \left/\right"
    if sorted(re.findall(r"\\begin\{([^}]*)\}", s)) != sorted(re.findall(r"\\end\{([^}]*)\}", s)):
        return r"unbalanced \begin/\end"
    return None


def _math_delim_ranges(t: str) -> list[tuple[int, int]]:
    """Character spans covered by a math delimiter (`$$..$$`, `\\[..\\]`, then `$..$`,
    `\\(..\\)`), so a `\\begin{...}` inside one is recognised as already-in-math."""
    ranges: list[tuple[int, int]] = []
    for m in re.finditer(r"\$\$.+?\$\$|\\\[.+?\\\]", t, re.DOTALL):
        ranges.append((m.start(), m.end()))
    masked = list(t)
    for s, e in ranges:
        for k in range(s, e):
            masked[k] = "\0"
    mt = "".join(masked)
    for m in re.finditer(r"\$.+?\$|\\\(.+?\\\)", mt, re.DOTALL):
        ranges.append((m.start(), m.end()))
    return ranges


def _wrap_bare_math_envs(text: str) -> str:
    """Wrap any display/math environment (`\\begin{align*}...\\end{align*}`, matrices,
    `cases`, ...) that sits OUTSIDE every math delimiter in `$$...$$`, so it renders.
    Top-level only (a nested env inside a wrapped one is skipped); additive (never edits
    the block's content), so no number is touched."""
    t = text or ""
    ranges = _math_delim_ranges(t)
    pieces: list[str] = []
    last = covered = 0
    changed = False
    for m in _MATH_ENV_RE.finditer(t):
        if m.start() < covered:                                # nested in an env we just wrapped
            continue
        if any(s <= m.start() < e for s, e in ranges):         # already inside a math delimiter
            continue
        pieces.append(t[last:m.start()])
        pieces.append("$$\n" + m.group(0).strip() + "\n$$")
        last = covered = m.end()
        changed = True
    pieces.append(t[last:])
    return "".join(pieces) if changed else t


# --------------------------------------------------------------------------- #
# Ground-truth-integrity audit (the RCGS-binding guard)
# --------------------------------------------------------------------------- #
#
# ``rephrase_guard`` above is deterministic and only protects NUMBERS + structure; it
# cannot see a corruption that leaves the numbers intact -- e.g. a wrong formula
# PROMOTED from an unreliable "from memory" footnote into the authoritative opening, or
# a planted distractor re-framed as fact, contradicting the gold solution. This LLM
# audit enforces the G1-G4 binding in ``_rephrase_system.txt``: it REJECTS a candidate
# that introduced or promoted a formula/method, elevated a hedged/footnote/distractor
# into an authoritative statement, or otherwise changed a statement's meaning/role/
# reliability. A reject -> the candidate is discarded and the ORIGINAL (audited) prompt
# is kept, so the rephrase can never destroy what the generator built.
_REPHRASE_AUDIT_SYSTEM = (
    "You audit a SURGICAL rewrite of a physics exam prompt for ground-truth corruption. You are given "
    "the ORIGINAL prompt and the REWRITE. The rewrite is ALLOWED to: reflow prose into one flowing "
    "scenario, render math ALREADY PRESENT in the original into LaTeX in its SAME role, delete a generic "
    "reporting / 'show your working' block, and collapse a multi-step task list into a single ask. It must "
    "change NOTHING else about the problem's logic, method, data, or the reliability of any statement.\n"
    "REJECT the rewrite if it did ANY of the following:\n"
    "1. INTRODUCED, authored, completed, derived, 'corrected', or stated a formula / governing equation / "
    "law / relation / arrangement-of-terms / method that the ORIGINAL did not itself state -- including "
    "turning 'use the X relation/equation/theorem' into an explicit statement of that formula.\n"
    "2. PROMOTED a hedged, peripheral, or deliberately-unreliable element into an authoritative statement: "
    "a 'from memory' remark, a footnote / lab- or reduction-notebook annotation (e.g. attributed to "
    "initials), a 'provisional / preliminary / superseded / uncalibrated / scoping' value, a casual aside, "
    "an authority-attributed claim, or any planted distractor. Moving such a thing out of its "
    "footnote/appendix/parenthetical, placing it in the opening or the main instruction, presenting it as "
    "'the relation is ...', or stripping the wording that marked it unreliable are ALL rejections -- EVEN "
    "IF the underlying text and numbers are unchanged. A distractor the solver was meant to judge must "
    "stay exactly as unreliable and as peripheral as in the original.\n"
    "3. Otherwise changed the MEANING, ROLE, or RELIABILITY of any statement, or made the prompt assert "
    "something a correct solution would contradict.\n"
    'Return STRICT JSON ONLY (no prose, no code fence): {"action": "accept" | "reject", "reason": "<one '
    'short sentence; quote the offending text if reject>"}.'
)


def rephrase_integrity_audit(
    source_md: str, candidate_md: str, *, max_tokens: int = 1200
) -> tuple[bool, str]:
    """LLM ground-truth-integrity audit of a rephrase candidate (enforces the G1-G4 binding
    in ``_rephrase_system.txt``). Returns ``(ok, reason)``. REJECTS a candidate that introduced
    or promoted a formula/method, elevated a distractor / footnote / unreliable note into an
    authoritative statement, or otherwise changed a statement's meaning/role/reliability.

    On any INFRA failure (no key / call error / unparseable reply) returns ``(True, ...)`` so a
    flaky audit never discards every rewrite -- the deterministic ``rephrase_guard`` still
    applies. Only an explicit 'reject' verdict (a real corruption) fails the candidate, on which
    the caller keeps the original prompt."""
    src = (source_md or "").strip()
    cand = (candidate_md or "").strip()
    if not src or not cand:
        return (True, "audit-skip-empty")
    user = (
        "ORIGINAL PROMPT:\n" + src + "\n\n"
        "----------------------------------------\n\n"
        "REWRITE:\n" + cand + "\n\nReturn the JSON now."
    )
    try:
        from .template_export import _call_opus
        out = _call_opus(_REPHRASE_AUDIT_SYSTEM, user, max_tokens=max_tokens)
    except Exception:  # noqa: BLE001 - never break the pipeline on the audit pass
        return (True, "audit-unavailable")
    obj = _first_json_obj(out or "")
    if not obj:
        return (True, "audit-unparsed")
    action = str(obj.get("action", "")).strip().lower()
    reason = str(obj.get("reason") or "")[:300]
    if action == "reject":
        return (False, reason or "integrity-reject")
    return (True, reason or "ok")


# --------------------------------------------------------------------------- #
# Repair pass: FIX a rejected rephrase instead of discarding it
# --------------------------------------------------------------------------- #
#
# When the deterministic guard OR the integrity audit rejects a candidate, do NOT
# immediately fall back to the (un-rephrased) original -- that keeps the reporting block /
# task list. Instead send the candidate + the specific defect to a targeted FIX call that
# repairs ONLY that defect (delete a kept reporting block, move a promoted distractor back
# to its footnote, restore a dropped number, ...) while KEEPING the rest of the clean
# rewrite. The fixed text is re-checked against BOTH guard and audit and accepted only if
# it now passes both -- so the emitted prompt is always RCGS-valid. This converts a
# near-miss into a clean, valid rewrite rather than a fallback to the raw original.
_REPHRASE_FIX_SYSTEM = (
    "You are given (A) the ORIGINAL physics exam prompt, (B) a REWRITE of it into the single-ask style, "
    "and (C) a DEFECT an automated check found in the REWRITE. Return a CORRECTED rewrite that fixes ONLY "
    "the stated defect, KEEPING everything else about the rewrite (the single imperative ask, the one "
    "answer-form clause, and every preserved number / unit / symbol / figure). Defect -> fix:\n"
    "- 'reporting' / reporting block kept -> DELETE the reporting-instructions block entirely: the "
    "'Before any calculation, state the reference frame / coordinate / regime / modelling assumptions / "
    "unit system' paragraph AND the 'report in scientific notation a x 10^n / significant figures / supply "
    "constants from your own knowledge' paragraph, including the header. (Keep any answer-determining "
    "physical condition -- the regime, a frame that fixes the answer -- folded into the scenario.)\n"
    "- 'show-working' -> DELETE every 'Show your full working' / 'Show all your steps' / 'Show your work' line.\n"
    "- 'multistep' / multiple deliverables -> collapse to exactly ONE ask for the final quantity.\n"
    "- 'dropped-or-changed-givens' / 'invented-values' -> restore EVERY original numeric value and unit "
    "exactly; introduce no new number.\n"
    "- 'integrity' / promoted / distractor / formula introduced -> MOVE the hedged footnote / annotation / "
    "'from memory' / provisional / distractor remark BACK to its original place and unreliable framing (a "
    "footnote stays a footnote), and REMOVE any formula / relation / arrangement / method you stated that "
    "the ORIGINAL did not itself state -- name the relation instead of writing it.\n"
    "- 'latex-broken' / unbalanced or bare math -> make the LaTeX render perfectly: every '$' and '$$' "
    "must open AND close (balance them), every '{'/'}', '\\left'/'\\right', and '\\begin{...}'/'\\end{...}' "
    "must pair, every display environment ('\\begin{align}...\\end{align}', matrices, 'cases', ...) must be "
    "wrapped in '$$...$$', and no expression may be left half-written or truncated. Change no number.\n"
    "- 'dropped-preserved-text' -> the defect names a sentence that MUST appear VERBATIM in the rewrite "
    "(a deliberately planted process-framing sentence): restore that exact sentence from the ORIGINAL, "
    "character-for-character, at a natural position in the scenario; do not reword, merge, or shorten it.\n"
    "Return ONLY the corrected rewritten Markdown -- no preamble, no commentary, no code fences."
)


def rephrase_fix(source_md: str, candidate_md: str, defect: str, *, max_tokens: int = 64000) -> str:
    """Repair a rephrase candidate the guard/audit rejected, fixing ONLY the named *defect*
    while keeping the rest of the rewrite. Returns the corrected (stripped) text, or '' on any
    failure (the caller then keeps the original)."""
    src = (source_md or "").strip()
    cand = (candidate_md or "").strip()
    if not src or not cand or not (defect or "").strip():
        return ""
    user = ("ORIGINAL PROMPT:\n" + src + "\n\n----------------------------------------\n\n"
            "REWRITE TO CORRECT:\n" + cand + "\n\n----------------------------------------\n\n"
            "DEFECT TO FIX: " + defect + "\n\nReturn ONLY the corrected rewritten Markdown.")
    try:
        from .template_export import _call_opus
        out = _call_opus(_REPHRASE_FIX_SYSTEM, user, max_tokens=max_tokens)
    except Exception:  # noqa: BLE001 - never break the pipeline on the fix pass
        return ""
    return _strip_wrapper(out or "")


def _accept_or_fix(
    orig: str, cand: str, *, max_tokens: int = 64000,
    preserve_texts: list[str] | None = None,
) -> str | None:
    """Accept *cand* if it passes the guard + integrity audit; if it fails EITHER, send it to
    one targeted :func:`rephrase_fix` repairing the named defect and accept the result only if
    it then passes BOTH. Returns the accepted (possibly repaired) text, or None to fall through
    (caller retries / keeps the original). The emitted text therefore always passes guard+audit."""
    g_ok, g_r = rephrase_guard(orig, cand, preserve_texts)
    if g_ok:
        a_ok, a_r = rephrase_integrity_audit(orig, cand)
        if a_ok:
            return cand
        defect = "integrity: " + a_r
    else:
        defect = g_r
    fixed = rephrase_fix(orig, cand, defect, max_tokens=max_tokens)
    if (fixed and rephrase_guard(orig, fixed, preserve_texts)[0]
            and rephrase_integrity_audit(orig, fixed)[0]):
        return fixed
    return None


def rephrase_prompt_md(
    md: str, *, enable: bool | None = None, max_tokens: int = 64000,
    preserve_texts: list[str] | None = None,
) -> dict[str, str]:
    """Rewrite prompt markdown into the approved single-ask style, then deterministically
    (a) strip a leading ``Problem N`` framing header (§F6 artifact) and (b) wrap any bare
    display-math environment in ``$$...$$`` so the LaTeX renders.

    Thin wrapper over :func:`_rephrase_prompt_md_core`: both deterministic normalizations
    run in EVERY outcome (including ``skip-clean`` / ``no-key`` / ``guard-fallback``)
    whenever rephrasing is requested, so they apply even when the LLM rewrite is a no-op.
    A numeric backstop refuses any change that would drop a data value or an assignment
    small-integer, so ground-truth inputs can never be lost. The provenance gains
    ``+deprob`` (header stripped) and/or ``+latexwrap`` (bare env wrapped).

    ``preserve_texts`` (planted PROCEDURAL_DIVERSION sentences) must survive VERBATIM:
    the LLM is told to keep them, the guard rejects a rewrite that drops one (original
    kept), and ONLY that text is protected -- all normal stripping still applies."""
    res = _rephrase_prompt_md_core(md, enable=enable, max_tokens=max_tokens,
                                   preserve_texts=preserve_texts)
    if _rephrase_requested(enable):
        cur = res.get("text") or ""
        t1 = _strip_problem_header(cur)
        t2 = _wrap_bare_math_envs(t1)
        if (t2.strip() != cur.strip()
                and not (_data_set(cur) - _data_set(t2))                        # no data number lost
                and not (_assigned_small_ints(cur) - _assigned_small_ints(t2))):  # no int given lost
            tag = ("+deprob" if t1 != cur else "") + ("+latexwrap" if t2 != t1 else "")
            res = {**res, "text": t2, "provenance": str(res.get("provenance", "")) + tag}
    return res


def _rephrase_prompt_md_core(
    md: str, *, enable: bool | None = None, max_tokens: int = 64000,
    preserve_texts: list[str] | None = None,
) -> dict[str, str]:
    """Rewrite prompt markdown into the approved single-ask style.

    Returns ``{"text": <result>, "provenance": <...>}``. ``provenance`` is one of
    ``skip`` (disabled/empty), ``skip-clean`` (already compliant -> no LLM call),
    ``no-key``, ``llm`` (rewritten + guard-passed), ``llm-retry``, ``guard-fallback``
    (LLM output rejected -> original kept), or ``empty-output`` (model returned
    nothing both times -> original kept).
    """
    orig = md or ""
    if enable is None:
        enable = rephrase_enabled()
    if not enable or not orig.strip():
        return {"text": orig, "provenance": "skip"}
    # Idempotency + cost: a prompt with no reporting/show-working/multi-step content is
    # already compliant; do not call the LLM (this also makes re-runs no-ops).
    if not needs_rephrase(orig):
        return {"text": orig, "provenance": "skip-clean"}
    if not (os.environ.get("ANTHROPIC_API_KEY", "").strip()
            or os.environ.get("OPENROUTER_API_KEY", "").strip()):
        return {"text": orig, "provenance": "no-key"}
    saw_output = False
    # Planted-diversion protection: the LLM is TOLD to keep the sentence(s) verbatim, and the
    # guard (in _accept_or_fix) rejects any rewrite that drops one. Only these sentences are
    # protected -- the reporting block / show-working / multi-step stripping is unaffected.
    _preserve = [" ".join(str(t).split()) for t in (preserve_texts or ()) if str(t).strip()]
    _preserve_block = ""
    if _preserve:
        _preserve_block = (
            "\n\nPRESERVE VERBATIM -- the following sentence(s) are a deliberately planted part "
            "of the question and MUST appear in your rewrite character-for-character (do NOT "
            "delete, reword, merge, shorten, or relocate them into an instruction block):\n"
            + "\n".join(f"- {t}" for t in _preserve)
        )
    try:
        # Lazy import to avoid any import cycle; reuses the shared opus routing.
        from .template_export import _call_opus
        out = _call_opus(_REPHRASE_SYSTEM + _preserve_block, orig, max_tokens=max_tokens)
        cand = _strip_wrapper(out or "")
        if cand:
            saw_output = True
            # Accept if the candidate passes guard + integrity audit; if it fails EITHER,
            # repair only that defect (rephrase_fix) and accept the result if it then passes
            # both -- so a kept reporting block or a promoted distractor becomes a clean, valid
            # rewrite instead of a fallback to the raw original.
            _acc = _accept_or_fix(orig, cand, max_tokens=max_tokens, preserve_texts=_preserve)
            if _acc is not None:
                return {"text": _acc, "provenance": "llm"}
        # One stricter retry if the model dropped a given, kept a forbidden element,
        # or solved it.
        out2 = _call_opus(
            _REPHRASE_SYSTEM + _preserve_block + "\n\n" + _REPHRASE_RETRY, orig,
            max_tokens=max_tokens
        )
        cand2 = _strip_wrapper(out2 or "")
        if cand2:
            saw_output = True
            _acc2 = _accept_or_fix(orig, cand2, max_tokens=max_tokens, preserve_texts=_preserve)
            if _acc2 is not None:
                return {"text": _acc2, "provenance": "llm-retry"}
    except Exception:  # noqa: BLE001 - never break the pipeline on a rephrase pass
        return {"text": orig, "provenance": "error"}
    return {"text": orig, "provenance": "guard-fallback" if saw_output else "empty-output"}


def rephrase_prompt_file(
    path: str | Path, *, enable: bool | None = None, max_tokens: int = 64000,
    preserve_texts: list[str] | None = None,
) -> dict[str, object]:
    """Rephrase a ``prompt.md`` file IN PLACE.

    The file is written back ONLY on a guard-passing rewrite (provenance ``llm`` /
    ``llm-retry`` that actually changed the text); on every other outcome the file is
    left untouched. ``preserve_texts`` (planted PROCEDURAL_DIVERSION sentences) must
    survive the rewrite verbatim -- see :func:`rephrase_prompt_md`. Returns
    ``{"provenance", "changed"}`` (plus ``"error"`` on a read failure).
    """
    p = Path(path)
    try:
        orig = p.read_text(encoding="utf-8")
    except OSError as exc:
        return {"provenance": "error", "changed": False, "error": str(exc)}
    res = rephrase_prompt_md(orig, enable=enable, max_tokens=max_tokens,
                             preserve_texts=preserve_texts)
    # Write back on an LLM rewrite OR any deterministic post-edit (a '+' tag: +deprob /
    # +latexwrap). Base provenances never contain '+', so it cleanly flags a real change.
    changed = (
        res["text"].strip() != orig.strip()
        and (res["provenance"] in {"llm", "llm-retry"} or "+" in str(res["provenance"]))
    )
    if changed:
        text = res["text"]
        p.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    return {"provenance": res["provenance"], "changed": changed}


# --------------------------------------------------------------------------- #
# Ideal-response declaration-preamble strip (the ANSWER counterpart of the prompt
# reporting-block removal -- keeps the question and answer coherent)
# --------------------------------------------------------------------------- #
#
# The §3 "Before any calculation, state the reference frame / coordinate description /
# physical regime / modelling assumptions / unit system" instruction is removed from
# ``prompt.md`` by the rephrase pass above. The gold ``ideal_response.md`` ANSWERS that
# instruction with a leading "Declaration of setup" / "Modelling assumptions" preamble
# (§7: the response "emits the declaration first"). Once the instruction is gone, that
# preamble answers a question nobody asked -- so this pass removes it.
#
# It is DETERMINISTIC (no LLM) and purely SUBTRACTIVE: it deletes the contiguous run of
# leading declaration SECTIONS and keeps everything from the first worked-solution
# section (Calculation / Result / ...) onward BYTE-FOR-BYTE. The client asked to
# "simply remove" the orphaned parts; removing whole leading sections -- never
# rewriting solution prose -- is both faithful to that and incapable of altering the
# gold numbers. Two independent guards make over-removal essentially impossible: the
# heading vocabulary is restricted to unambiguous declaration words (bare "Setup" /
# "Method" match only when paired with a declaration word), and a declaration-titled
# section whose BODY reads as a worked computation is KEPT, not removed.

# Markdown ATX heading (H1-H6); group(2) is the heading TEXT. Mirrors
# ``template_export._HEADING_RE`` so section boundaries match the downstream
# Solution-Process segmenter (``_deterministic_solution_steps``).
_MD_HEADING_RE = re.compile(r"(?m)^[ \t]{0,3}(#{1,6})[ \t]+(.+?)[ \t]*$")

# A fenced-code-block opener/closer (``` or ~~~, 3+). Heading detection must ignore
# lines INSIDE a code fence: a '#'-comment inside a fence (e.g. "# reference value") is
# NOT a Markdown section boundary, and treating it as one would mis-place the
# declaration/solution split and could cut a code block in half.
_FENCE_RE = re.compile(r"(?m)^[ \t]{0,3}(`{3,}|~{3,})")


def _fenced_spans(text: str) -> list[tuple[int, int]]:
    """Character spans covered by fenced code blocks, so headings inside them are not
    treated as section boundaries. A fence opens on the first ```/~~~ line and closes on
    the next line that starts with the same fence character; an unclosed fence runs to
    end of text."""
    spans: list[tuple[int, int]] = []
    open_pos: int | None = None
    open_ch: str | None = None
    for m in _FENCE_RE.finditer(text):
        ch = m.group(1)[0]
        if open_pos is None:
            open_pos, open_ch = m.start(), ch
        elif ch == open_ch:
            spans.append((open_pos, m.end()))
            open_pos, open_ch = None, None
    if open_pos is not None:
        spans.append((open_pos, len(text)))
    return spans


def _headings_outside_fences(text: str) -> list[re.Match]:
    """``_MD_HEADING_RE`` matches that are NOT inside a fenced code block."""
    fenced = _fenced_spans(text)
    return [
        m for m in _MD_HEADING_RE.finditer(text)
        if not any(s <= m.start() < e for s, e in fenced)
    ]

# A heading that BELONGS to the §3 declaration preamble. Header-AGNOSTIC by content
# word, because the generator lets the model choose the exact heading ("Declaration of
# setup", "Modelling assumptions", "Reference frame and coordinates", "Modeling
# assumptions" (US spelling), "Assumptions", "Conventions", ...). Bare ambiguous words
# ("Setup", "Method") are EXCLUDED on purpose -- they match only when paired with a
# declaration word -- so a solution section is never removed on its title alone.
_DECL_HEADING_RE = re.compile(
    r"(?i)\b(?:"
    r"declarations?"
    r"|preambles?"
    r"|modell?ing\s+assumptions?"
    r"|assumptions?"
    r"|approximations?"
    r"|sign\s+conventions?|conventions?"
    r"|(?:reference\s+)?frames?|frames?\s+of\s+reference"
    r"|coordinates?|coordinate\s+(?:system|description)"
    r"|regimes?|limits?\s+and\s+regimes?"
    r"|unit\s+systems?|units?\s+and\s+conventions?"
    r"|(?:declaration|problem|physical|experimental)\s+(?:of\s+)?set[-\s]?up"
    r"|set[-\s]?up\s+and\s+conventions?"
    r")\b"
)

# A heading that BEGINS the worked solution -- the preamble run STOPS here and this
# section (plus everything after it) is ALWAYS kept. Hard guard: a heading that also
# tripped ``_DECL_HEADING_RE`` (e.g. "Results and assumptions") is kept when it matches
# here, so solution content is never removed on its title.
_SOLUTION_HEADING_RE = re.compile(
    r"(?i)\b(?:"
    r"calculations?|computations?|solutions?|derivations?"
    r"|workings?\b(?!\s+assumptions?)"  # "Working assumptions" is a declaration, not solution
    r"|methods?|analysis|evaluation|results?|answers?|conclusions?|summary"
    r"|equations?|formulae|formulas?|relations?|governing"  # equation-named worked sections
    r"|step\s*\d+|part\s*\d+"
    r")\b"
)

# Worked-computation signature in a section BODY -- a SECONDARY veto so a
# declaration-titled section that actually holds the derivation (a rare
# "## Assumptions" carrying the algebra) is KEPT, not removed. Solution verbs and LaTeX
# math operators are strong signals absent from a qualitative declaration; a lone
# regime ratio ("v/c = 0.1 ⇒ non-relativistic") does NOT trip it (no verb / operator /
# second equation), so a declaration that cites one dimensionless number is still
# removed.
_COMPUTATION_BODY_RE = re.compile(
    r"(?im)(?:"
    r"\\frac|\\int\b|\\sum\b|\\sqrt|\\partial|\\cdot\s*10"
    r"|\d[\d.,]*\s*[×xX·*]\s*10"  # Unicode/ASCII scientific notation, e.g. 2.672×10⁷
    r")"
)

# Computation VERBS. These are a signal ONLY when an actual value/equation co-occurs in
# the same section -- a verb ALONE is qualitative declaration intent prose ("the givens
# are first converted to SI", "we compute the regime") that must NOT veto removal of the
# declaration. (This is why a §3 declaration mentioning unit conversion is still
# stripped, while a worked step that substitutes numbers is kept.)
_COMPUTATION_VERB_RE = re.compile(
    r"(?i)\bsubstitut\w*|\bevaluat\w*|\bplug\w*\s+in\b|\bcarr(?:y|ied)\s+out\b"
    r"|\bcomputed?\b|\bcomputing\b|\bcalculat\w*\b|\bconvert\w*\b"
)

# A SYMBOLIC equation/relation (X = expr): an "=" whose right side begins with a
# letter, LaTeX command, or non-ASCII symbol (Greek), i.e. the relation is between
# symbols, not "= <a number>". §7.3 grades the symbolic governing equation as worked
# content, so a section carrying one is solution, not a declaration. A numeric RHS
# ("= 36.5627", "= −2.4e17") is excluded — those are guarded by the numeric backstop.
_SYMBOLIC_EQ_RE = re.compile(
    r"=\s*[-+(−±]*\s*(?:[A-Za-z\\]|[^\x00-\x7F\d\s])"
)

# Pre-heading §3 declaration prose written in the bold-label format
# ("**Reference frame:** ...", "**Coordinates:** ..."). Used ONLY to drop a declaration
# that was written BEFORE the first heading; needs >=2 distinct labels and no
# computation, so it never clips a solution intro. group(1) is the label keyword.
_DECL_PROSE_LABEL_RE = re.compile(
    r"(?im)\*\*\s*("
    r"(?:reference\s+)?frame|coordinates?|coordinate\s+system|regime"
    r"|unit\s+system|units?|sign\s+convention|assumptions?|approximations?"
    r")\b[^*\n]*\*\*"
)


def _looks_like_computation(body: str) -> bool:
    """True iff a section body reads as a worked computation (so a declaration-titled
    section that actually holds the derivation is kept, not removed). Triggers on a
    computation verb / LaTeX operator / scientific notation, a SYMBOLIC equation
    (``X = expr`` between symbols), or two-or-more ``= <number>`` evaluation lines. One
    stray ``= <number>`` (a regime ratio) is tolerated -- the numeric backstop in
    :func:`strip_ideal_declaration` is the final guard against ever dropping a value."""
    b = body or ""
    # Strong standalone signals: LaTeX operators, scientific notation, a symbolic
    # equation (X = expr between symbols).
    if _COMPUTATION_BODY_RE.search(b) or _SYMBOLIC_EQ_RE.search(b):
        return True
    eq_nums = re.findall(r"=\s*[-+(]*\s*\d", b)
    # An evaluation chain (>=2 "= number"), or a single "= number" alongside a
    # computation verb (a verb without any value is qualitative declaration prose).
    if len(eq_nums) >= 2:
        return True
    return bool(eq_nums) and bool(_COMPUTATION_VERB_RE.search(b))


def _is_declaration_prose(pre: str) -> bool:
    """True iff a pre-heading chunk is §3 declaration prose (>=2 distinct bold
    frame/coordinate/regime/unit labels) and carries no computation."""
    if not (pre or "").strip():
        return False
    labels = {
        re.sub(r"\s+", " ", m.group(1).lower())
        for m in _DECL_PROSE_LABEL_RE.finditer(pre)
    }
    if len(labels) < 2:
        return False
    return not _looks_like_computation(pre)


def strip_ideal_declaration(ideal_md: str) -> dict[str, str]:
    """Remove the leading §3 declaration preamble from an ideal-response markdown.

    Removes the contiguous run of leading declaration sections (Declaration of setup,
    Modelling assumptions, reference-frame / coordinate / regime / unit-system
    sections) and an optional pre-heading declaration paragraph, and KEEPS everything
    from the first worked-solution section (Calculation / Result / ...) onward
    byte-for-byte.

    Returns ``{"text", "provenance"}``. ``provenance`` is one of ``stripped`` (preamble
    removed), ``skip`` (empty input), ``skip-no-headings``, ``skip-no-preamble``
    (nothing leading looked like a declaration -- also the idempotency no-op), or
    ``skip-no-solution`` (every section looked like a declaration -> refuse to empty the
    response; original kept).
    """
    text = ideal_md or ""
    if not text.strip():
        return {"text": ideal_md, "provenance": "skip"}

    headings = _headings_outside_fences(text)
    if not headings:
        return {"text": ideal_md, "provenance": "skip-no-headings"}

    # Classify each section: (start, end, is_declaration, is_solution). A section is a
    # declaration ONLY when its heading matches the (restricted) declaration vocabulary,
    # is not a solution heading, and its body is not a worked computation.
    sections: list[tuple[int, int, bool, bool]] = []
    for i, h in enumerate(headings):
        start = h.start()
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        title = h.group(2)
        is_sol = bool(_SOLUTION_HEADING_RE.search(title))
        is_decl = (
            not is_sol
            and bool(_DECL_HEADING_RE.search(title))
            and not _looks_like_computation(text[h.end():end])
        )
        sections.append((start, end, is_decl, is_sol))

    # Boundary = where the worked solution begins: the first solution-headed section,
    # else the first non-declaration section AFTER a declaration (an unlabeled solution
    # body). A leading title/intro BEFORE any declaration does not end the preamble.
    sol_boundary: int | None = None
    seen_decl = False
    for idx, (_s, _e, is_decl, is_sol) in enumerate(sections):
        if is_sol:
            sol_boundary = idx
            break
        if is_decl:
            seen_decl = True
            continue
        if seen_decl:
            sol_boundary = idx  # unlabeled solution body after the declaration
            break
        # leading non-declaration heading before any declaration -> keep scanning

    pre = text[: headings[0].start()]
    drop_pre = _is_declaration_prose(pre)

    if sol_boundary is None:
        # No solution section: every section is a declaration -> refuse to empty the
        # response; or nothing was declaration-like -> nothing to do.
        return {
            "text": ideal_md,
            "provenance": "skip-no-solution" if seen_decl else "skip-no-preamble",
        }

    removed_any = drop_pre or any(
        sections[idx][2] for idx in range(sol_boundary)
    )
    if not removed_any:
        return {"text": ideal_md, "provenance": "skip-no-preamble"}

    # Reassemble VERBATIM spans: a kept non-declaration pre-chunk (e.g. a title), each
    # kept non-declaration leading section (titles/intros), then the solution onward as
    # one slice. Only whole declaration sections (and a declaration pre-chunk) are
    # dropped; no surviving character is altered.
    parts: list[str] = []
    if pre.strip() and not drop_pre:
        parts.append(pre.strip())
    for idx in range(sol_boundary):
        s, e, is_decl, _is_sol = sections[idx]
        if not is_decl:
            parts.append(text[s:e].strip())
    parts.append(text[sections[sol_boundary][0]:].strip())

    kept = "\n\n".join(p for p in parts if p).strip()
    if not kept or kept == text.strip():
        return {"text": ideal_md, "provenance": "skip-no-preamble"}

    # Decisive safety backstop: NEVER let the strip drop a data number. If any data
    # number present in the original is absent from the kept solution, a section being
    # removed was carrying a real value (a given, an intermediate, or the answer) -- so
    # refuse the strip and keep the whole response. This makes over-removal of any
    # number impossible regardless of the heading/body heuristics above, and is a no-op
    # on conforming gold (where the declaration is purely qualitative: 0 of the real
    # corpus files drop a number).
    if _data_set(text) - _data_set(kept):
        return {"text": ideal_md, "provenance": "skip-would-drop-number"}
    return {"text": kept + "\n", "provenance": "stripped"}


# --------------------------------------------------------------------------- #
# LLM variant of the ideal-response declaration strip
# --------------------------------------------------------------------------- #
#
# The DETERMINISTIC strip above is conservative by design: a declaration / assumptions
# section is KEPT whenever its body holds a number, a symbolic equation, or scientific
# notation (``_looks_like_computation``), and the whole strip is REFUSED if it would
# drop any data number (``skip-would-drop-number``). That is exactly the case the client
# hit: when the declaration / modelling-assumptions preamble carries numbers (a regime
# justification like ``Re = 1500``, ``v/c = 0.1``, ``F ≫ 1``, ``R_out = 10⁵·R_in``) the
# preamble is left in place even though those numbers are NOT needed to compute the
# answer. A deterministic rule cannot tell a removable regime-justification number from a
# load-bearing one, so this LLM variant makes that judgement.
#
# SAFETY (defense in depth — the strip can never alter ground truth):
#   1. The model NEVER rewrites solution prose. It only returns the INDICES of leading
#      sections to remove (plus the numbers it is removing); this function keeps every
#      surviving section BYTE-FOR-BYTE.
#   2. Structural guards: never drop a worked-solution section, never drop a section
#      at/after the first solution section (the whole worked solution stays verbatim),
#      never drop the last section. Section identity is by INDEX, so a duplicated heading
#      title can never fan out to the wrong span. Headings inside fenced code blocks are
#      ignored, so a '#'-comment in code cannot mis-place the cut.
#   3. WHOLE-DOCUMENT numeric backstop: every number (decimals, scientific, AND small
#      integers) that the strip would remove MUST be explicitly enumerated by the model
#      in ``droppable_numbers`` as a non-load-bearing regime/justification quantity. Any
#      number lost that the model did NOT enumerate -> the strip is refused. This bounds
#      deletion to numbers the model deliberately classified as droppable, and makes a
#      silent loss of a load-bearing value impossible (the deterministic strip's
#      conservatism, relaxed only for explicitly-named regime numbers).
# On any skip the caller falls back to the deterministic strip, so behaviour never
# regresses below the (safe) deterministic pass.

_IDEAL_STRIP_LLM_ENV = "ALIBABA_IDEAL_STRIP_LLM"  # opt OUT of the LLM variant with =0


def _numset(s: str) -> set[float]:
    """ALL numeric values in *s* (decimals, scientific, AND small integers), rounded for
    stable comparison. Unlike :func:`_data_set` this does NOT drop |v|<10 integers: for a
    purely SUBTRACTIVE strip (whole sections kept byte-for-byte or removed) a small-int
    answer/quantity in a removed section must also be protected, and there is no
    'rewrite moved the number' false positive to avoid."""
    return {round(v, 9) for v in numeric_values(s or "")}


_IDEAL_STRIP_SYSTEM = (
    "You clean the GOLD solution of a physics problem for a question bank. The problem "
    "was rewritten into a single direct question that NO LONGER asks the solver to state "
    "a reference frame / coordinate system / physical regime / modelling assumptions / "
    "unit-system declaration before solving. The gold solution still OPENS with that "
    "DECLARATION preamble (one or more leading sections such as 'Declaration of setup', "
    "'Modelling assumptions', 'Reference frame', 'Conventions', 'Regime'). Remove the "
    "LEADING declaration/assumption sections so the solution begins at the actual worked "
    "calculation. You are given the sections as a numbered list '[i] heading'.\n"
    "RULES:\n"
    "- REMOVE leading sections that merely set up the problem: reference frame, coordinate "
    "choice, physical regime and its dimensionless justification (e.g. Re=..., v/c=..., "
    "F>>1, ratios), generic modelling assumptions / idealizations, 'SI units throughout'. "
    "These are removable EVEN IF they contain dimensionless regime/justification numbers.\n"
    "- NEVER remove a section that contains the worked calculation, an intermediate or "
    "final numeric result, the final answer, or a governing equation that is actually "
    "evaluated (headings like Calculation, Computation, Derivation, Result, Answer, "
    "Solution, Step N, Part N).\n"
    "- NEVER remove a section that states an INPUT VALUE used by the computation (any "
    "number carrying a UNIT, e.g. '13.6 eV', '1240 m', or a value assigned to a symbol the "
    "solution uses), or a CONVENTION the final answer's value/sign depends on (metric "
    "signature, sign convention, potential-energy zero, Fourier phase, axis orientation), "
    "or the chosen UNIT SYSTEM / REGIME that changes the numeric answer. If a section you "
    "would otherwise remove contains any such thing, do NOT remove it.\n"
    "- In 'droppable_numbers' you MUST list EVERY number that appears in the sections you "
    "remove (copy each verbatim). Each MUST be a dimensionless regime/justification "
    "quantity not used by the worked solution. If you cannot honestly list a removed "
    "section's numbers as all-droppable, do not remove that section.\n"
    "Return STRICT JSON ONLY (no prose, no code fence): "
    '{"action": "strip" | "keep", "drop_indices": [<integer section index>, ...], '
    '"droppable_numbers": ["<verbatim number removed>", ...], "reason": "<short>"}. '
    "Use action 'keep' with empty lists if there is no removable leading preamble or if "
    "you are unsure."
)


def _first_json_obj(text: str) -> dict | None:
    """First balanced ``{...}`` object parseable as JSON in *text* (tolerates a code
    fence or surrounding prose)."""
    s = text or ""
    depth = 0
    start = -1
    for i, ch in enumerate(s):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
                if depth == 0 and start >= 0:
                    try:
                        obj = json.loads(s[start : i + 1])
                        return obj if isinstance(obj, dict) else None
                    except json.JSONDecodeError:
                        start = -1
    return None


def strip_ideal_declaration_llm(
    ideal_md: str, prompt_md: str | None = None
) -> dict[str, str]:
    """LLM variant of :func:`strip_ideal_declaration` that CAN drop declaration/
    assumptions sections even when they carry regime/justification numbers (which the
    deterministic pass conservatively refuses), while remaining incapable of altering the
    gold solution.

    The model returns the INDICES of leading sections to remove plus the numbers it is
    removing; this function keeps every surviving section BYTE-FOR-BYTE and enforces the
    structural + whole-document numeric guards documented above. Returns
    ``{"text", "provenance"}``; ``provenance`` is ``stripped-llm`` on a successful,
    guard-passing strip, or a ``skip-llm-*`` reason (caller falls back to the
    deterministic strip).
    """
    text = ideal_md or ""
    if not text.strip():
        return {"text": ideal_md, "provenance": "skip-llm-empty"}
    if not (os.environ.get("ANTHROPIC_API_KEY", "").strip()
            or os.environ.get("OPENROUTER_API_KEY", "").strip()):
        return {"text": ideal_md, "provenance": "skip-llm-no-key"}

    headings = _headings_outside_fences(text)
    if not headings:
        return {"text": ideal_md, "provenance": "skip-llm-no-headings"}

    sections: list[dict[str, object]] = []
    for i, h in enumerate(headings):
        start = h.start()
        end = headings[i + 1].start() if i + 1 < len(headings) else len(text)
        title = h.group(2)
        sections.append({
            "start": start, "end": end, "title": title,
            "is_solution": bool(_SOLUTION_HEADING_RE.search(title)),
        })
    sol_idx = next((i for i, s in enumerate(sections) if s["is_solution"]), None)

    user = ""
    if prompt_md and prompt_md.strip():
        user += "QUESTION NOW ASKED:\n" + prompt_md.strip() + "\n\n"
    user += "GOLD SOLUTION SECTIONS (index in brackets):\n"
    user += "\n".join(f"[{i}] {s['title']}" for i, s in enumerate(sections))
    user += "\n\nFULL GOLD SOLUTION:\n" + text

    try:
        from .template_export import _call_opus
        out = _call_opus(_IDEAL_STRIP_SYSTEM, user, max_tokens=64000)
    except Exception:  # noqa: BLE001 - never break the pipeline on the strip pass
        return {"text": ideal_md, "provenance": "skip-llm-error"}

    obj = _first_json_obj(out or "")
    if not obj or str(obj.get("action", "")).strip().lower() != "strip":
        return {"text": ideal_md, "provenance": "skip-llm-keep"}
    drop_raw = obj.get("drop_indices")
    if not isinstance(drop_raw, list) or not drop_raw:
        return {"text": ideal_md, "provenance": "skip-llm-nodrop"}
    drop_idx: set[int] = set()
    for x in drop_raw:
        try:
            i = int(x)
        except (TypeError, ValueError):
            continue
        if 0 <= i < len(sections):
            drop_idx.add(i)
    if not drop_idx:
        return {"text": ideal_md, "provenance": "skip-llm-nomatch"}

    # ---- structural guards: the worked solution is preserved verbatim no matter what --
    last_idx = len(sections) - 1
    if any(sections[i]["is_solution"] for i in drop_idx):
        return {"text": ideal_md, "provenance": "skip-llm-drops-solution"}
    if last_idx in drop_idx:
        return {"text": ideal_md, "provenance": "skip-llm-drops-last"}
    if sol_idx is not None:
        if any(i >= sol_idx for i in drop_idx):
            return {"text": ideal_md, "provenance": "skip-llm-drops-past-solution"}
    else:
        # No solution heading detected -> only allow a leading CONTIGUOUS prefix to be
        # dropped, and keep at least the final section.
        k = max(drop_idx) + 1
        if drop_idx != set(range(k)) or k > last_idx:
            return {"text": ideal_md, "provenance": "skip-llm-noncontig"}

    # ---- reassemble VERBATIM: drop chosen sections, keep the rest byte-for-byte -------
    pre = text[: headings[0].start()]
    parts: list[str] = []
    if pre.strip() and not _is_declaration_prose(pre):
        parts.append(pre.strip())
    for i, s in enumerate(sections):
        if i in drop_idx:
            continue
        parts.append(text[int(s["start"]):int(s["end"])].strip())
    kept = "\n\n".join(p for p in parts if p).strip()
    if not kept or kept == text.strip():
        return {"text": ideal_md, "provenance": "skip-llm-noop"}

    # ---- whole-document numeric backstop: no invented number, and every REMOVED number
    #      must be explicitly enumerated by the model as droppable (regime/justification).
    if _numset(kept) - _numset(text):
        return {"text": ideal_md, "provenance": "skip-llm-invented-number"}
    droppable: set[float] = set()
    for s in (obj.get("droppable_numbers") or []):
        droppable |= _numset(str(s))
    lost = _numset(text) - _numset(kept)
    if lost - droppable:
        return {"text": ideal_md, "provenance": "skip-llm-would-drop-number"}
    return {"text": kept + "\n", "provenance": "stripped-llm"}


def strip_ideal_response_file(
    path: str | Path,
    *,
    prompt_path: str | Path | None = None,
    enable: bool | None = None,
) -> dict[str, object]:
    """Strip the declaration preamble from an ``ideal_response.md`` file IN PLACE.

    Coupled to the prompt for coherence: when ``prompt_path`` is given and that prompt
    STILL carries a reporting block (the rephrase fell back or was a no-op), the
    preamble is KEPT -- the prompt still asks for it. With no ``prompt_path`` the strip
    is unconditional (caller asserts the prompt was already cleaned). Gated by
    ``enable`` (defaults to :func:`rephrase_enabled`); the file is written back ONLY on
    an actual strip. Returns ``{"provenance", "changed"}`` (plus ``"error"`` on a read
    failure).
    """
    p = Path(path)
    try:
        ideal = p.read_text(encoding="utf-8")
    except OSError as exc:
        return {"provenance": "error", "changed": False, "error": str(exc)}
    if enable is None:
        enable = rephrase_enabled()
    if not enable:
        return {"provenance": "skip", "changed": False}
    prompt_txt: str | None = None
    if prompt_path is not None:
        try:
            prompt_txt = Path(prompt_path).read_text(encoding="utf-8")
        except OSError:
            # Cannot confirm the prompt was cleaned -> keep the preamble (safe default:
            # never strip the answer when the coupling cannot be verified).
            return {"provenance": "skip-prompt-unreadable", "changed": False}
        # If the prompt still asks for the declaration, keep the answer's preamble.
        if _REPORTING_FORBIDDEN.search(prompt_txt):
            return {"provenance": "skip-prompt-has-reporting", "changed": False}

    # Primary: the LLM strip (handles declarations that carry regime/justification
    # numbers, which the deterministic pass refuses). Falls back to the deterministic
    # strip when the LLM variant is opted out (ALIBABA_IDEAL_STRIP_LLM=0), unavailable
    # (no key), or declines / fails any guard -- so behaviour never regresses.
    res: dict[str, str] | None = None
    if os.environ.get(_IDEAL_STRIP_LLM_ENV, "1").strip().lower() not in {"0", "false", "no", "off"}:
        llm_res = strip_ideal_declaration_llm(ideal, prompt_md=prompt_txt)
        if llm_res.get("provenance") == "stripped-llm":
            res = llm_res
    if res is None:
        res = strip_ideal_declaration(ideal)
    changed = (
        res["provenance"] in {"stripped", "stripped-llm"}
        and res["text"].strip() != ideal.strip()
    )
    if changed:
        out = res["text"]
        p.write_text(out if out.endswith("\n") else out + "\n", encoding="utf-8")
    return {"provenance": res["provenance"], "changed": changed}
