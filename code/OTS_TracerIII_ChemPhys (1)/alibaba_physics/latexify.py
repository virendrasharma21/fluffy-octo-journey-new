"""LLM *format-only* LaTeX pass for the authored Question and Solution.

The client requires the Question and Solution to be in LaTeX formatting, but
**without changing any word** -- only the formatting. The deterministic
normalizers (``normalize.py``) cannot manufacture LaTeX from Unicode/Markdown
(e.g. ``6.797 × 10²⁶ m⁻³`` -> ``$6.797\\times 10^{26}\\,\\mathrm{m^{-3}}$``), so
this module runs an LLM (claude-opus-4-8, via the same routing as the other
enrichment passes) that is instructed to reformat ONLY.

Safety: every transform is verified by a content-preservation guard
(:func:`content_preserved`) -- the prose WORD sequence must be identical and every
numeric VALUE must be preserved (allowing format changes like ``10²⁶`` ->
``10^{26}`` or ``1e-3`` -> ``10^{-3}``). If the guard fails, the ORIGINAL text is
kept (deterministic fallback), so the LLM can never silently alter content / the
ground truth. The pass is gated by ``ALIBABA_LATEXIFY=1`` and an available API key;
otherwise it is a no-op.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

# Superscript / sub-script Unicode -> ASCII, so a Unicode power and a LaTeX power
# compare equal in the numeric-value guard.
_SUPERSCRIPT = {
    "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6",
    "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "-", "⁺": "+", "ⁿ": "n", "ⁱ": "i",
}
_SUBSCRIPT = {
    "₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
    "₇": "7", "₈": "8", "₉": "9", "₋": "-", "₊": "+",
}
_SUP_RUN = re.compile("[" + "".join(_SUPERSCRIPT) + "]+")
_SUB_RUN = re.compile("[" + "".join(_SUBSCRIPT) + "]+")


def _normalize_unicode_scripts(text: str) -> str:
    """Turn a run of Unicode superscripts into ``^<ascii>`` and subscripts into
    ``_<ascii>`` so ``10²⁶`` reads as ``10^26`` and ``m⁻³`` as ``m^-3``; and fold the
    Unicode minus / dashes to ASCII ``-`` so a signed value like ``−0.5132`` (U+2212)
    compares equal to the LaTeX ``-0.5132``."""
    text = (text.replace("−", "-").replace("–", "-").replace("—", "-")
                .replace("‐", "-").replace("‑", "-"))
    text = _SUP_RUN.sub(lambda m: "^" + "".join(_SUPERSCRIPT.get(c, c) for c in m.group(0)), text)
    text = _SUB_RUN.sub(lambda m: "_" + "".join(_SUBSCRIPT.get(c, c) for c in m.group(0)), text)
    return text


# Math function / Greek-letter names that appear BARE in a gold solution (``exp``,
# ``sin``, ``ln``, ``tau`` ...) but become a LaTeX command (``\exp``, ``\sin``,
# ``\tau``) after formatting. They are excluded from the prose-word check on BOTH
# sides so a faithful command conversion is not mistaken for a dropped word.
_MATH_NAME_WORDS = frozenset((
    "exp ln log lg sin cos tan cot sec csc sinh cosh tanh coth "
    "arcsin arccos arctan arccot sinh cosh lim sup inf max min det dim deg gcd arg "
    "alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa "
    "lambda mu nu xi omicron rho varrho sigma varsigma tau upsilon phi varphi chi "
    "psi omega"
).split())


def content_words(text: str) -> list[str]:
    """The lower-cased sequence of PROSE words (>=2 ASCII letters), after removing
    LaTeX commands (``\\frac``, ``\\mathrm``, ``\\tau`` ...) and Unicode scripts, and
    excluding math function / Greek names (so bare ``exp`` vs ``\\exp`` agree).
    Single-letter tokens are excluded (they are almost always math symbols)."""
    t = _normalize_unicode_scripts(text or "")
    t = re.sub(r"\\[A-Za-z]+", " ", t)          # drop LaTeX command names
    return [w for w in (w.lower() for w in re.findall(r"[A-Za-z]{2,}", t))
            if w not in _MATH_NAME_WORDS]


def numeric_values(text: str) -> list[float]:
    """All numeric VALUES in the text, normalizing the many equivalent notations so
    the SAME value compares equal regardless of formatting:
    ``6.797×10²⁶`` / ``6.797\\times 10^{26}`` / ``6.797e26`` -> 6.797e26; and
    ``1e-3`` / ``10^{-3}`` / ``1\\mathrm{e}{-3}`` -> 1e-3. ``\\frac{1}{2}`` stays two
    numbers (1, 2), not 12 (braces are only unwrapped after ``^`` / ``e``)."""
    t = _normalize_unicode_scripts(text or "")
    t = re.sub(r"\\mathrm\s*\{?\s*[eE]\s*\}?", "e", t)        # \mathrm{e} -> e (sci-notation)
    t = t.replace("\\,", "").replace("\\ ", "").replace("\\!", "")
    t = re.sub(r"\^\s*\{\s*([-+]?\d+)\s*\}", r"^\1", t)        # ^{26} -> ^26
    t = re.sub(r"([eE])\s*\{\s*([-+]?\d+)\s*\}", r"\1\2", t)   # e{-3} -> e-3
    # a (× | x | * | · | \times | \cdot) 10 ^? b  ->  a e b
    t = re.sub(
        r"([-+]?\d+(?:\.\d+)?)\s*(?:\\times|\\cdot|×|·|x|\*)\s*10\s*\^?\s*([-+]?\d+)",
        r"\1e\2", t,
    )
    # standalone 10 ^ b  ->  1 e b
    t = re.sub(r"(?<![\d.eE])10\s*\^\s*([-+]?\d+)", r"1e\1", t)
    vals: list[float] = []
    for m in re.finditer(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", t):
        try:
            vals.append(float(m.group(0)))
        except (ValueError, OverflowError):
            pass
    return sorted(vals)


def _values_match(a: list[float], b: list[float], *, rel: float = 1e-9) -> bool:
    """Numbers preserved under a pure reformat. We compare two things:

    * the multiset of DATA numbers (decimals, scientific, or integers with |v| >= 10)
      must match exactly -- this protects every measured/derived value;
    * the SET of ALL numbers must match -- so no genuinely new/changed value appears.

    The COUNT of tiny structural integers (0..9 -- exponents, ``\\frac{1}{2}``,
    subscripts, indices) is intentionally NOT compared, because a faithful LaTeX
    rendering legitimately introduces/removes such tokens (e.g. ``v^2`` adds a '2',
    ``\\frac{1}{2}`` adds a '1' and '2')."""
    def _data(xs: list[float]) -> list[float]:
        return sorted(v for v in xs if v != round(v) or abs(v) >= 10)

    da, db = _data(a), _data(b)
    if len(da) != len(db):
        return False
    if not all(abs(x - y) <= rel * max(1.0, abs(x), abs(y)) for x, y in zip(da, db)):
        return False
    return {round(v, 9) for v in a} == {round(v, 9) for v in b}


def content_preserved(original: str, candidate: str) -> bool:
    """True iff *candidate* changed only FORMATTING: identical prose-word sequence
    AND every numeric value preserved (format may differ)."""
    return (
        content_words(original) == content_words(candidate)
        and _values_match(numeric_values(original), numeric_values(candidate))
    )


def latexify_enabled() -> bool:
    """Gate: ``ALIBABA_LATEXIFY`` truthy AND an Anthropic/OpenRouter key present."""
    if os.environ.get("ALIBABA_LATEXIFY", "").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip()
                or os.environ.get("OPENROUTER_API_KEY", "").strip())


_LATEXIFY_SYSTEM = (
    "You are a mechanical LaTeX FORMATTER. The user gives you a block of text; you "
    "reproduce that EXACT text, changing ONLY the notation of mathematics into LaTeX. "
    "This is a reformat, NOT a task to perform.\n"
    "ABSOLUTE RULES:\n"
    "- Output the SAME words in the SAME order as the input. Do NOT add, delete, "
    "reword, reorder, summarize, introduce, or explain anything.\n"
    "- If the input is a question or problem, output the question/problem REFORMATTED "
    "-- do NOT answer or solve it, do NOT compute anything, do NOT add a solution or "
    "any new number/value.\n"
    "- Do NOT add a preamble or trailing remark (no 'We are given...', no 'Here is "
    "...'). Begin with the input's own first word and end with its own last word.\n"
    "- Keep every number, variable name, and unit IDENTICAL; only their NOTATION may "
    "become LaTeX.\n"
    "- ONLY change FORMATTING: wrap math/variables/numbers-with-units in $...$ "
    "(inline) or $$...$$ (display); convert Unicode to LaTeX ('×'->'\\times', "
    "'·'->'\\cdot', '−'->'-', '10²⁶'->'10^{26}', 'm⁻³'->'\\mathrm{m^{-3}}', Greek "
    "'τ'->'\\tau'); units as $\\mathrm{...}$ with negative powers (m\\,s^{-1}); "
    "\\frac for fractions; keep headings and bullet/numbered lists as-is.\n"
    "- Output ONLY the reformatted text. No commentary, no code fences."
)

_LATEXIFY_RETRY = (
    "\n\nYour previous attempt CHANGED THE CONTENT (it added words, a preamble, or a "
    "computed answer). Try again: reproduce the input EXACTLY, the SAME words in the "
    "SAME order, converting ONLY math notation to LaTeX. Do not solve it, do not add "
    "any sentence or number. Output only the reformatted text."
)


def _strip_wrapper(text: str) -> str:
    """Remove an accidental ``` code fence or a leading 'Here is ...:' preamble."""
    s = (text or "").strip()
    s = re.sub(r"^```[A-Za-z]*\s*\n?", "", s)
    s = re.sub(r"\n?```$", "", s).strip()
    return s


def latexify_text(text: str, *, kind: str = "", enable: bool | None = None,
                  max_tokens: int = 64000) -> dict[str, str]:
    """Reformat *text* into LaTeX without changing content.

    Returns ``{"text": <result>, "provenance": <...>}``. ``provenance`` is one of
    ``skip`` (disabled/empty), ``no-key``, ``llm`` (transformed + guard-passed),
    ``guard-fallback`` (LLM output rejected -> original kept), or ``error``.
    """
    orig = text or ""
    if enable is None:
        enable = latexify_enabled()
    if not enable or not orig.strip():
        return {"text": orig, "provenance": "skip"}
    if not (os.environ.get("ANTHROPIC_API_KEY", "").strip()
            or os.environ.get("OPENROUTER_API_KEY", "").strip()):
        return {"text": orig, "provenance": "no-key"}
    try:
        # Lazy import to avoid any import cycle; reuses the shared opus routing.
        # Send ONLY the raw text (no header/label) so the model cannot echo an
        # extra token that would trip the content guard.
        from .template_export import _call_opus
        out = _call_opus(_LATEXIFY_SYSTEM, orig, max_tokens=max_tokens)
        cand = _strip_wrapper(out or "")
        if cand and content_preserved(orig, cand):
            return {"text": cand, "provenance": "llm"}
        # One stricter retry if the model changed content (e.g. solved/added text).
        out2 = _call_opus(_LATEXIFY_SYSTEM + _LATEXIFY_RETRY, orig, max_tokens=max_tokens)
        cand2 = _strip_wrapper(out2 or "")
        if cand2 and content_preserved(orig, cand2):
            return {"text": cand2, "provenance": "llm-retry"}
    except Exception:  # noqa: BLE001 - never break reporting on a format pass
        return {"text": orig, "provenance": "error"}
    return {"text": orig, "provenance": "guard-fallback"}


def latexify_file(
    path: str | Path, *, kind: str = "", enable: bool | None = None, max_tokens: int = 64000
) -> dict[str, object]:
    """Reformat a Markdown file into LaTeX IN PLACE (format-only; content-preserving).

    The file is written back ONLY on a guard-passing transform (provenance ``llm`` /
    ``llm-retry`` that actually changed the text); on every other outcome (``skip`` /
    ``no-key`` / ``guard-fallback`` / ``error``) it is left untouched. This mirrors
    :func:`alibaba_physics.prompt_rephrase.rephrase_prompt_file`, so the alibaba
    orchestrator can run the LaTeX pass on ``prompt.md`` / ``ideal_response.md`` the same
    way it runs the rephrase. Gated by :func:`latexify_enabled` unless *enable* is given.
    Returns ``{"provenance", "changed"}`` (plus ``"error"`` on a read failure)."""
    p = Path(path)
    try:
        orig = p.read_text(encoding="utf-8")
    except OSError as exc:
        return {"provenance": "error", "changed": False, "error": str(exc)}
    res = latexify_text(orig, kind=kind, enable=enable, max_tokens=max_tokens)
    changed = res["provenance"] in {"llm", "llm-retry"} and res["text"].strip() != orig.strip()
    if changed:
        text = res["text"]
        p.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    return {"provenance": res["provenance"], "changed": changed}
