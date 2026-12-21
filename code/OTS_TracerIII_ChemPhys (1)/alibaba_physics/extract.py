"""Answer extraction from free-form LLM response text.

``extract_final_answer(text) -> Extracted`` pulls the single final numeric (or
formula-reducible-to-number) answer out of a model response so it can be graded
against ground truth. It NEVER raises — on total failure it returns
``Extracted(value=None, ...)``.

Extraction priority (highest first):
  1. ``\\boxed{...}`` (last occurrence) — the canonical "final answer" marker.
  2. Text following "Final Answer", "final answer is", "the answer is", etc.
  3. The last display/inline math span (``$$...$$`` or ``$...$``).
  4. The last bare numeric token anywhere in the text.

Normalization handles: surrounding ``$`` / ``\\(...\\)`` / ``\\[...\\]``, units
(``\\mathrm{...}`` / ``\\text{...}`` / thin spaces), scientific notation
(``a \\times 10^{n}``, ``a x 10^n``, ``aEn``), and fractions
(``\\frac/\\tfrac/\\dfrac{a}{b}`` and ``a/b``). Parsing tries ``sympy``'s
``parse_latex`` first, then ``sympy.sympify``, then a regex float fallback.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass

import sympy
from sympy.parsing.latex import parse_latex


@dataclass(slots=True)
class Extracted:
    """Result of extracting a final answer from response text.

    Attributes:
        value: The parsed numeric value, or ``None`` if nothing could be parsed.
        raw: The raw substring the value was extracted from (for debugging).
        looks_integer: True iff the parsed value is a finite whole number.
        unit: A detected unit token (e.g. ``"GeV"``, ``"m"``) or ``None``.
    """

    value: float | None
    raw: str
    looks_integer: bool
    unit: str | None


# --------------------------------------------------------------------------- #
# Regexes
# --------------------------------------------------------------------------- #

# A plain numeric token: optional sign, integer (with optional thousands
# separators), optional decimal, optional exponent, optional %/M/B suffix.
_NUMBER_RE = re.compile(
    r"(?<![\w.])"  # not preceded by word char or dot
    r"[-+]?"
    r"(?:\d{1,3}(?:,\d{3})+|\d+)"
    r"(?:\.\d+)?"
    r"(?:[eE][-+]?\d+)?"
    r"(?:%|M|B)?"  # optional magnitude/percent suffix
    # Disallow a following word char or a dot that begins a fraction digit
    # (e.g. '3.14'), but ALLOW a sentence-ending dot after the number/suffix.
    r"(?![\w]|\.\d)"
)

# Cue phrases that precede the final answer.
_FINAL_CUE_RE = re.compile(
    r"(?:final\s*answer|the\s+answer\s+is|answer\s*[:=]|result\s+is|"
    r"answer\s+is|hence|therefore|thus)\b",
    re.IGNORECASE,
)

# \boxed{...} / \fbox{...} — capture balanced-ish single-level content.
_BOXED_RE = re.compile(r"\\(?:boxed|fbox)\s*\{")

# Unit tokens we recognize after a value. Order matters: longer first.
_UNIT_TOKENS = [
    "GeV", "MeV", "keV", "TeV", "eV",
    "kg", "g",
    "km", "cm", "mm", "nm", "pm", "um",
    "Pa", "kPa", "MPa", "GPa",
    "kJ", "MJ", "mJ",
    "kW", "MW", "mW",
    "kHz", "MHz", "GHz", "THz",
    "mol", "rad", "sr", "cd",
    "AU", "ly", "pc",
    "Hz", "Wb", "Sv", "Gy", "Bq", "lm", "lx", "kat",
    "J", "N", "W", "V", "A", "T", "C", "K", "F", "H", "S",
    "Pa", "Wb",
    "m", "s",
]
# Build a regex that matches an optional SI-derived unit, with optional negative
# powers (e.g. m s^{-2}). Anchored to a unit-token boundary.
_UNIT_AFTER_RE = re.compile(
    r"\\,?\s*\\mathrm\s*\{([^}]+)\}"  # \mathrm{...}
    r"|\\,?\s*\\text\s*\{([^}]+)\}"  # \text{...}
    r"|\s*([A-Za-zµμ]+(?:\^?\{?-?\d+\}?)?(?:\s*[·*]?\s*[A-Za-zµμ]+(?:\^?\{?-?\d+\}?)?)*)",
)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def _find_boxed_spans(text: str) -> list[str]:
    """Return contents of all ``\\boxed{...}`` / ``\\fbox{...}`` with brace
    matching (handles one level of nested braces)."""
    spans: list[str] = []
    for m in _BOXED_RE.finditer(text):
        i = m.end()  # position just after the opening '{'
        depth = 1
        buf: list[str] = []
        while i < len(text) and depth > 0:
            ch = text[i]
            if ch == "{":
                depth += 1
                buf.append(ch)
            elif ch == "}":
                depth -= 1
                if depth > 0:
                    buf.append(ch)
            else:
                buf.append(ch)
            i += 1
        spans.append("".join(buf))
    return spans


def _find_math_spans_with_pos(text: str) -> list[tuple[int, str]]:
    """Return ``(start, content)`` for math spans, display ``$$...$$`` and
    inline ``$...$``, in document order. Also captures ``\\(...\\)`` and
    ``\\[...\\]``."""
    spans: list[tuple[int, str]] = []
    # $$...$$ first (so we can blank them before scanning single $).
    work = text
    for m in re.finditer(r"\$\$(.+?)\$\$", work, re.DOTALL):
        spans.append((m.start(), m.group(1)))
    work = re.sub(r"\$\$(.+?)\$\$", lambda mm: " " * len(mm.group(0)), work, flags=re.DOTALL)
    for m in re.finditer(r"\$(.+?)\$", work, re.DOTALL):
        spans.append((m.start(), m.group(1)))
    for m in re.finditer(r"\\\((.+?)\\\)", text, re.DOTALL):
        spans.append((m.start(), m.group(1)))
    for m in re.finditer(r"\\\[(.+?)\\\]", text, re.DOTALL):
        spans.append((m.start(), m.group(1)))
    spans.sort(key=lambda t: t[0])
    return spans


def _find_math_spans(text: str) -> list[str]:
    """Contents of math spans, in document order (positions discarded)."""
    return [s for _, s in _find_math_spans_with_pos(text)]


def _detect_unit(s: str) -> str | None:
    """Best-effort: detect a trailing unit token in a fragment ``s``.

    Recognizes ``\\mathrm{...}``/``\\text{...}`` wrappers and bare SI tokens
    from ``_UNIT_TOKENS``. Returns a cleaned unit string or ``None``.
    """
    if not s:
        return None
    # \mathrm{...} / \text{...}
    m = re.search(r"\\(?:mathrm|text)\s*\{([^}]*)\}", s)
    if m:
        inner = m.group(1)
        cleaned = _clean_unit_inner(inner)
        if cleaned:
            return cleaned
    # bare token after the number
    tail = s
    # strip leading number-ish chars to look at the tail
    mnum = _NUMBER_RE.search(tail)
    if mnum:
        tail = tail[mnum.end():]
    tail = tail.replace("\\,", " ").replace("$", " ").strip()
    for tok in _UNIT_TOKENS:
        # word boundary match at start of the tail or anywhere as a standalone token
        if re.search(rf"(?<![A-Za-z]){re.escape(tok)}(?![A-Za-z])", tail):
            return tok
    return None


def _clean_unit_inner(inner: str) -> str | None:
    """Turn a ``\\mathrm{...}`` interior into a readable unit token."""
    s = inner
    s = s.replace("\\,", " ").replace("\\;", " ").replace("\\ ", " ")
    s = s.replace("\\cdot", " ").replace("\\times", " ")
    s = re.sub(r"\^\{?-?\d+\}?", "", s)  # drop powers
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s or None


def _strip_for_number(s: str) -> str:
    """Strip LaTeX scaffolding so a fragment can be number-parsed.

    Removes units (``\\mathrm{...}``/``\\text{...}``), dollar signs, math
    delimiters ``\\(\\)\\[\\]``, thin spaces, ``\\left/\\right``, leading
    ``\\approx``/``=`` and trailing punctuation, and normalizes scientific
    notation written as ``a x 10^n`` / ``a \\times 10^{n}`` / ``a \\cdot 10^{n}``.
    """
    t = s
    # remove unit wrappers entirely (allow one level of nested braces, e.g.
    # \mathrm{kg\,m^2\,s^{-1}} contains a nested {-1}).
    t = re.sub(r"\\(?:mathrm|text|operatorname)\s*\{(?:[^{}]|\{[^{}]*\})*\}", " ", t)
    # delimiters & spacing macros
    t = t.replace("$$", " ").replace("$", " ")
    t = t.replace("\\(", " ").replace("\\)", " ")
    t = t.replace("\\[", " ").replace("\\]", " ")
    t = t.replace("\\left", " ").replace("\\right", " ")
    t = t.replace("\\,", " ").replace("\\;", " ").replace("\\!", " ").replace("\\ ", " ")
    t = t.replace("\\quad", " ").replace("\\qquad", " ")
    t = t.replace("\\$", " ")
    # leading relational operators / approx
    t = re.sub(r"^\s*(?:[a-zA-Z_\\][\w\\^{}]*\s*)?(?:=|\\approx|\\simeq|\\sim|≈)\s*", " ", t)
    # normalize "a x 10^n" / "a × 10^{n}" / "a \times 10^{n}" / "a \cdot 10^{n}"
    # -> "a e n" with NO gap between mantissa and exponent so float() parses it.
    t = re.sub(
        r"(\d(?:\.\d+)?)\s*(?:\\times|\\cdot|\\ast|[x×*])\s*10\s*\^\s*\{?\s*([-+]?\d+)\s*\}?",
        r"\1e\2",
        t,
    )
    # also bare "a 10^{n}" with a preceding number and no operator e.g. "3 10^{4}"
    t = re.sub(r"(\d(?:\.\d+)?)\s+10\s*\^\s*\{?\s*([-+]?\d+)\s*\}?", r"\1e\2", t)
    # Drop a bare decimal point that has no fractional digit after it (e.g.
    # "42." or "100. Next") -> "42" / "100 Next". A real decimal always has a
    # digit after the point, so "3.14" is left intact. This protects the
    # sympy.parse_latex path, which mis-tokenizes "42." as 4 and "100." as 0,
    # including when the number is embedded mid-string in a parsed region.
    t = re.sub(r"(\d)\.(?!\d)", r"\1", t)
    # collapse whitespace
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _frac_to_value(s: str) -> float | None:
    """Resolve a single ``\\frac/\\tfrac/\\dfrac{a}{b}`` or ``a/b`` to a float."""
    m = re.search(r"\\[dt]?frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}", s)
    if m:
        try:
            num = float(sympy.sympify(_strip_for_number(m.group(1))))
            den = float(sympy.sympify(_strip_for_number(m.group(2))))
            if den != 0:
                return num / den
        except Exception:
            return None
    # bare a/b of plain numbers -- but NEVER read a '/' that lives inside a unit
    # wrapper or a power exponent as a fraction (e.g. \mathrm{m^{-1/2}} must NOT
    # become -1/2 = -0.5). Strip unit wrappers and ^{...} exponent groups first.
    s_nf = re.sub(r"\\(?:mathrm|text|operatorname)\s*\{[^{}]*\}", " ", s)
    s_nf = re.sub(r"\^\s*\{[^{}]*\}", " ", s_nf)
    m = re.search(r"([-+]?\d+(?:\.\d+)?)\s*/\s*([-+]?\d+(?:\.\d+)?)", s_nf)
    if m:
        try:
            den = float(m.group(2))
            if den != 0:
                return float(m.group(1)) / den
        except ValueError:
            return None
    return None


def _neutralize_bare_decimals(s: str) -> str:
    """Drop bare decimal points (a ``.`` after a digit with no digit after it).

    ``"42."`` -> ``"42"``, ``"100. Next"`` -> ``"100 Next"``, while a real
    decimal such as ``"3.14"`` is untouched (the ``.`` is followed by a digit).
    A trailing ``.`` after a digit carries no numeric value (it is sentence
    punctuation or an empty fractional part), yet ``sympy.parse_latex``
    mis-tokenizes it: ``parse_latex("42.")`` returns ``4`` and
    ``parse_latex("100.")`` returns ``0`` -- and this misfires even when the
    number is embedded mid-string in a parsed region. Removing the bare point
    makes the digits parse correctly. This is value-preserving for numbers.
    """
    return re.sub(r"(\d)\.(?!\d)", r"\1", s)


def _strip_trailing_period(s: str) -> str:
    """Strip a trailing bare decimal point / sentence period from ``s``.

    Thin wrapper kept for the plain-number cross-check; see
    :func:`_neutralize_bare_decimals` for the general case.
    """
    t = s.rstrip()
    while t.endswith(".") and len(t) >= 2 and t[-2].isdigit():
        t = t[:-1].rstrip()
    return t


def _looks_like_plain_number(s: str) -> bool:
    """True iff ``s`` (after trailing-period strip) is a plain decimal literal
    that Python's ``float()`` parses directly (no LaTeX macros, fraction, or
    scientific-notation scaffolding). Used to cross-check ``parse_latex``."""
    candidate = _strip_trailing_period(s).strip()
    if not candidate or "\\" in candidate or "^" in candidate or "/" in candidate:
        return False
    try:
        float(candidate)
        return True
    except ValueError:
        return False


def _parse_number(fragment: str) -> tuple[float | None, str]:
    """Try hard to turn ``fragment`` into a float. Returns ``(value, used_raw)``.

    Strategy: fraction shortcut -> sympy.parse_latex -> sympy.sympify on a
    cleaned string -> regex float (with %/M/B multipliers). Returns ``None`` if
    all fail. Never raises.
    """
    if fragment is None:
        return None, ""
    raw = fragment.strip()
    if not raw:
        return None, raw

    # 1) explicit fraction
    fv = _frac_to_value(raw)
    if fv is not None and math.isfinite(fv):
        return fv, raw

    # 1b) if stripping the LaTeX scaffolding (incl. normalizing 'a \times 10^{n}' -> 'aen'
    #     and dropping \mathrm{...} units) yields a PLAIN float literal, trust that directly.
    #     parse_latex otherwise sometimes parses only the leading mantissa of
    #     'a \times 10^{n} \mathrm{unit}' and silently drops the 10^n exponent (2.551 instead
    #     of 2.551e-10). The stripped form is the reliable scientific-notation reading.
    stripped0 = _strip_for_number(raw)
    if stripped0 and _looks_like_plain_number(stripped0):
        try:
            d0 = float(_strip_trailing_period(stripped0).strip())
            if math.isfinite(d0):
                return d0, raw
        except ValueError:
            pass

    # 2) parse_latex on the original (handles \times 10^{n}, \frac, etc.).
    # Neutralize bare decimal points first: sympy's parse_latex mis-tokenizes
    # "42." -> 4 and "100." -> 0 (even mid-string, e.g. "42. Next sentence.").
    for candidate in (_neutralize_bare_decimals(raw), _neutralize_bare_decimals(_strip_for_number(raw))):
        if not candidate:
            continue
        try:
            expr = parse_latex(candidate)
            val = float(expr)
        except Exception:
            continue
        if not math.isfinite(val):
            continue
        # Sanity cross-check: if the candidate is a plain decimal literal that
        # float() reads directly, trust that reading over parse_latex (defends
        # against any remaining sympy number-tokenization edge cases).
        if _looks_like_plain_number(candidate):
            try:
                direct = float(_strip_trailing_period(candidate).strip())
            except ValueError:
                direct = val
            if math.isfinite(direct):
                return direct, raw
        return val, raw

    # 3) sympify on a cleaned, de-LaTeX'd string
    cleaned = _strip_for_number(raw)
    if cleaned:
        # sympify wants 'e' notation already normalized; also turn caret powers
        sym_src = cleaned.replace("^", "**")
        try:
            expr = sympy.sympify(sym_src)
            val = float(expr)
            if math.isfinite(val):
                return val, raw
        except Exception:
            pass

    # 4) regex float fallback with multiplier suffixes
    cleaned = _strip_for_number(raw)
    m = _NUMBER_RE.search(cleaned)
    if m:
        tok = m.group()
        mult = 1.0
        if tok.endswith("%"):
            tok = tok[:-1]
            mult = 0.01
        elif tok.endswith("M"):
            tok = tok[:-1]
            mult = 1e6
        elif tok.endswith("B"):
            tok = tok[:-1]
            mult = 1e9
        tok = tok.replace(",", "")
        try:
            val = float(tok) * mult
            if math.isfinite(val):
                return val, raw
        except ValueError:
            pass

    return None, raw


def _all_number_tokens(text: str) -> list[str]:
    return [m.group() for m in _NUMBER_RE.finditer(text)]


def _make(value: float | None, raw: str, unit: str | None) -> Extracted:
    looks_int = value is not None and math.isfinite(value) and float(value).is_integer()
    return Extracted(value=value, raw=raw, looks_integer=looks_int, unit=unit)


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


_EXTRACT_LLM_SYSTEM = (
    "You extract the SINGLE FINAL numeric answer from a physics solution, for automated grading. "
    "Return ONLY a JSON object: {\"value\": <number or null>, \"unit\": <string or null>, "
    "\"raw\": <the exact final-answer substring>}. Rules: (1) value = the numeric MAGNITUDE the "
    "response gives as its FINAL answer (prefer a 'Final Answer:' line or a \\boxed{...} if present). "
    "(2) Resolve scientific notation (a x 10^n, a \\times 10^{n}, aEn), \\frac, and a/b fractions to "
    "ONE float. (3) NEVER mistake a UNIT's exponent for the value -- e.g. in '2.551 x 10^{-10} "
    "m^{-1/2}' the value is 2.551e-10 and the unit is 'm^(-1/2)', NOT -0.5. (4) unit = the physical "
    "unit of the final answer (e.g. 'm', 'GeV', 'm^(-1/2)', 'dimensionless'), or null if none is "
    "stated. (5) If the response has NO numeric final answer (purely symbolic/qualitative, or a "
    "refusal/non-answer), use value=null. Output JSON only -- no prose, no code fences."
)


def _json_obj(out: str) -> dict | None:
    """Parse a JSON object from an LLM reply, tolerating ```json fences / surrounding prose."""
    s = (out or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```\w*\s*", "", s)
        s = re.sub(r"\s*```$", "", s).strip()
    try:
        obj = json.loads(s)
        return obj if isinstance(obj, dict) else None
    except Exception:  # noqa: BLE001
        m = re.search(r"\{.*\}", s, re.DOTALL)
        if not m:
            return None
        try:
            obj = json.loads(m.group(0))
            return obj if isinstance(obj, dict) else None
        except Exception:  # noqa: BLE001
            return None


def extract_final_answer_llm(text: str | None, *, answer_unit: str | None = None) -> Extracted:
    """LLM-based final-answer extraction (claude-opus-4-8) -- the robust primary path.

    Uses the shared capped Opus caller (``alibaba_physics.template_export._call_opus`` ->
    ``model_call_slot``); on a missing key or ANY failure it falls back to the deterministic
    :func:`extract_final_answer`. An Opus extraction never mistakes a unit's exponent (``m^{-1/2}``)
    for the value -- the exact failure mode of the regex/sympy parser. Returns an :class:`Extracted`.
    An explicit ``value: null`` from the model (no numeric final answer) is TRUSTED (not re-parsed)."""
    if not text or not str(text).strip():
        return _make(None, "", None)
    try:
        from .template_export import _call_opus
    except Exception:  # noqa: BLE001 - extractor unavailable -> deterministic
        return extract_final_answer(text)
    user = "RESPONSE:\n" + str(text)
    if answer_unit:
        user += (f"\n\n(The expected answer unit is '{answer_unit}'; the model may use a "
                 "dimensionally-equivalent unit. Extract the value as the model stated it.)")
    user += "\n\nReturn the JSON object now."
    try:
        out = _call_opus(_EXTRACT_LLM_SYSTEM, user, max_tokens=4000)
    except Exception:  # noqa: BLE001
        out = None
    if not out:
        return extract_final_answer(text)  # no key / Opus failure -> deterministic fallback
    obj = _json_obj(out)
    if obj is None or "value" not in obj:
        return extract_final_answer(text)
    val = obj.get("value")
    if val is None:
        v: float | None = None
    else:
        try:
            v = float(val)
        except (TypeError, ValueError):
            v = None
        if v is not None and not math.isfinite(v):
            v = None
    unit = obj.get("unit")
    unit = unit if (isinstance(unit, str) and unit.strip() and unit.strip().lower() != "null") else None
    raw = obj.get("raw")
    raw = str(raw)[:200] if raw else str(text)[:120]
    return _make(v, raw, unit)


def extract_final_answer(text: str | None) -> Extracted:
    """Extract the single final numeric answer from a model response.

    Returns an :class:`Extracted`. ``value is None`` means nothing parseable was
    found. This function never raises.
    """
    if not text:
        return _make(None, "", None)

    # ---- 1) \boxed{...} (last occurrence wins) -------------------------------
    boxed = _find_boxed_spans(text)
    if boxed:
        frag = boxed[-1]
        val, raw = _parse_number(frag)
        if val is not None:
            return _make(val, raw, _detect_unit(frag))

    # ---- 2) text after a "Final Answer" cue ----------------------------------
    cue_iters = list(_FINAL_CUE_RE.finditer(text))
    if cue_iters:
        # take the LAST cue and look at what follows it (rest of that line + a bit)
        last = cue_iters[-1]
        tail = text[last.end():]
        # restrict to the same paragraph/line region (first 200 chars or to blank line)
        para = re.split(r"\n\s*\n", tail, maxsplit=1)[0]
        region = para[:300]
        # prefer a boxed or math span inside the region
        rb = _find_boxed_spans(region)
        if rb:
            val, raw = _parse_number(rb[-1])
            if val is not None:
                return _make(val, raw, _detect_unit(rb[-1]))
        rms = _find_math_spans_with_pos(region)
        if rms:
            for pos, frag in reversed(rms):
                val, raw = _parse_number(frag)
                if val is not None:
                    unit = _detect_unit(frag)
                    if unit is None:
                        tail = region[pos + len(frag): pos + len(frag) + 18]
                        unit = _detect_unit("0 " + tail)
                    return _make(val, raw, unit)
        # else parse the region directly
        val, raw = _parse_number(region)
        if val is not None:
            return _make(val, raw, _detect_unit(region))

    # ---- 3) last math span anywhere ------------------------------------------
    spans = _find_math_spans_with_pos(text)
    if spans:
        for pos, frag in reversed(spans):
            val, raw = _parse_number(frag)
            if val is not None:
                unit = _detect_unit(frag)
                if unit is None:
                    # look just past the closing delimiter for a trailing unit
                    tail = text[pos + len(frag): pos + len(frag) + 18]
                    unit = _detect_unit("0 " + tail)
                return _make(val, raw, unit)

    # ---- 3.5) a bare \frac/\tfrac/\dfrac anywhere (not inside $...$) ----------
    frac_iters = list(
        re.finditer(r"\\[dt]?frac\s*\{[^{}]+\}\s*\{[^{}]+\}", text)
    )
    if frac_iters:
        frag = frac_iters[-1].group()
        val, raw = _parse_number(frag)
        if val is not None:
            return _make(val, raw, _detect_unit(text[frac_iters[-1].start():]))

    # ---- 4) last bare numeric token ------------------------------------------
    toks = list(_NUMBER_RE.finditer(text))
    if toks:
        for m in reversed(toks):
            tok = m.group()
            val, raw = _parse_number(tok)
            if val is not None:
                # detect a unit immediately following this token in the source
                unit = _detect_unit(text[m.start(): m.end() + 16])
                return _make(val, raw, unit)

    return _make(None, text[:80], None)
