"""Deterministic LaTeX / structure normalizers for the Alibaba output template.

These are the *fixers* that complement :mod:`alibaba_physics.latex_rules` (the
*detectors*). They are applied to the authored fields just before a per-case
``<case_id>.json`` template is written, so the emitted deliverable conforms to the
LaTeX formatting standards / training guidelines instead of relying on whatever the
upstream ``prompt.md`` / ``ideal_response.md`` happened to contain.

Every transform is conservative and content-preserving:

* delimiter form ``\\(..\\)``->``$..$`` / ``\\[..\\]``->``$$..$$``;
* em/en dash -> hyphen-minus;
* fenced code / stray backticks removed;
* the Final Answer is wrapped in inline ``$...$``;
* inside math spans only: whitespace around ``=`` and slash-fractions ``a/b`` ->
  ``\\frac{a}{b}`` (single-operand each side; exponent fractions like ``r^{1/2}`` and
  compound-unit slashes like ``m/s`` are left untouched);
* the Answer Unit string gets slash compound units rewritten as negative powers
  (``cm^3/s`` -> ``cm^3 s^-1``);
* key points are Title-Cased (reusing the validator's caser) and capped at 5;
* ``question_type`` is mapped onto the spec enum {numerical, latex_formula, mcq};
* ``level`` is coerced onto {Undergraduate, Graduate}.

None of these raise; on anything ambiguous they leave the text unchanged so the
validator (now wired into the emit path) flags the residue rather than a fixer
corrupting physics.
"""

from __future__ import annotations

import re

from .latex_rules import _to_title_case

# SI-ish unit bases that must NOT be turned into \frac when they straddle a slash
# (``m/s`` is a unit, not a fraction; negative-power rewriting handles those).
_UNIT_TOKENS = {
    "m", "s", "kg", "g", "cm", "mm", "km", "nm", "pm", "um", "fm", "N", "J", "W",
    "V", "A", "K", "T", "C", "F", "H", "S", "Pa", "Hz", "mol", "rad", "sr", "cd",
    "GeV", "MeV", "keV", "eV", "min", "h", "hr", "L", "Wb", "lm", "lx", "Bq",
    "Gy", "Sv", "kat", "deg", "yr", "day",
}

_GREEK_WORDS = (
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi "
    "omicron pi rho sigma tau upsilon phi chi psi omega"
).split()


# --------------------------------------------------------------------------- #
# Math-span helpers (brace-aware tokeniser)
# --------------------------------------------------------------------------- #


def _read_group(s: str, i: int, open_c: str, close_c: str) -> int:
    """Return the index just past the balanced group starting at ``s[i]==open_c``,
    or ``-1`` if unbalanced."""
    depth = 0
    j = i
    n = len(s)
    while j < n:
        if s[j] == open_c:
            depth += 1
        elif s[j] == close_c:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return -1


def _tokenize_math(s: str) -> list[str]:
    """Split a math-span body into atoms. Braced groups ``{...}`` and trailing
    ``_{..}`` / ``^{..}`` scripts are folded into a single opaque atom (so a ``/`` or
    ``=`` inside them is hidden); ``\\command``s and alphanumeric runs are atoms;
    every other character (spaces, ``/``, ``=``, ``(``, ``)``, ``+`` ...) is its own
    single-char atom."""
    atoms: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            m = re.match(r"\\[A-Za-z]+|\\.", s[i:])
            base = m.group(0)
            i += len(base)
        elif c == "{":
            j = _read_group(s, i, "{", "}")
            if j < 0:
                atoms.append(c)
                i += 1
                continue
            base = s[i:j]
            i = j
        elif c.isalnum() or c == ".":
            m = re.match(r"[A-Za-z0-9.]+", s[i:])
            base = m.group(0)
            i += len(base)
        else:
            atoms.append(c)
            i += 1
            continue
        # fold trailing subscripts / superscripts into this atom
        while i < n and s[i] in "_^":
            sc = s[i]
            i += 1
            if i < n and s[i] == "{":
                j = _read_group(s, i, "{", "}")
                if j < 0:
                    base += sc
                    break
                base += sc + s[i:j]
                i = j
            elif i < n and s[i] == "\\":
                m = re.match(r"\\[A-Za-z]+|\\.", s[i:])
                base += sc + m.group(0)
                i += len(m.group(0))
            elif i < n:
                base += sc + s[i]
                i += 1
            else:
                base += sc
        atoms.append(base)
    return atoms


_SIMPLE_OPERAND = re.compile(r"^(?:\\[A-Za-z]+|[A-Za-z0-9.]+)(?:[_^].*)?$")


def _is_simple_operand(a: str) -> bool:
    return bool(_SIMPLE_OPERAND.match(a))


_UNIT_ATOM_RE = re.compile(r"^([A-Za-zµμ]+)(?:\^-?\d+|\^\{-?\d+\})?$")

# Single-symbol units that are ALSO common physics variables (Ampere/area,
# Farad/force, Tesla/temperature, ...). When a slash has these on BOTH sides we
# treat it as a variable ratio (-> \frac), not a unit, unless the other side is an
# unambiguous unit.
_AMBIG_UNITS = {"A", "C", "F", "H", "J", "K", "L", "N", "S", "T", "V", "W", "G",
                "m", "g", "h"}


def _unit_base(a: str) -> str | None:
    m = _UNIT_ATOM_RE.match(a)
    if not m or m.group(1) not in _UNIT_TOKENS:
        return None
    return m.group(1)


def _is_unit_atom(a: str) -> bool:
    """True only for a BARE unit symbol with an optional integer exponent
    (``m``, ``s``, ``m^2``, ``s^-1``). A subscript (``L_0``, ``C_{A0}``) means a
    physical variable, NOT a unit, so it is fraction-eligible."""
    return _unit_base(a) is not None


def _is_clear_unit(a: str) -> bool:
    """A bare unit that is NOT also a common variable symbol (so ``s``/``kg``/``Pa``
    yes, but ``A``/``F``/``m`` no)."""
    base = _unit_base(a)
    return base is not None and base not in _AMBIG_UNITS


def _prev_nonspace_idx(lst: list[str]) -> int:
    k = len(lst) - 1
    while k >= 0 and lst[k].strip() == "":
        k -= 1
    return k


def _next_nonspace(atoms: list[str], start: int) -> str:
    j = start
    while j < len(atoms) and atoms[j].strip() == "":
        j += 1
    return atoms[j] if j < len(atoms) else ""


def _apply_frac(atoms: list[str]) -> list[str]:
    """Convert ``op / op`` (single simple operands) to ``\\frac{op}{op}``. Skips
    compound-unit slashes and chained ``a/b/c``."""
    res: list[str] = []
    k = 0
    n = len(atoms)
    while k < n:
        a = atoms[k]
        if a == "/":
            pi = _prev_nonspace_idx(res)
            nj = k + 1
            while nj < n and atoms[nj].strip() == "":
                nj += 1
            num = res[pi] if pi >= 0 else ""
            den = atoms[nj] if nj < n else ""
            # chained a/b/c on either side -> leave the whole thing alone
            qi = pi - 1
            while qi >= 0 and res[qi].strip() == "":
                qi -= 1
            prev_before = res[qi] if qi >= 0 else ""
            chained = _next_nonspace(atoms, nj + 1) == "/" or prev_before == "/"
            unit_slash = (
                _is_unit_atom(num)
                and _is_unit_atom(den)
                and (_is_clear_unit(num) or _is_clear_unit(den))
            )
            if (
                num
                and den
                and _is_simple_operand(num)
                and _is_simple_operand(den)
                and not unit_slash
                and not chained
            ):
                res = res[: pi + 1]  # drop spaces between numerator and '/'
                res[pi] = f"\\frac{{{num}}}{{{den}}}"
                k = nj + 1
                continue
        res.append(a)
        k += 1
    return res


def _space_equals(atoms: list[str]) -> list[str]:
    """Ensure a single space around a top-level ``=`` (atoms hide any ``=`` inside
    ``{...}``). Leaves relational compounds (``<=`` ``>=`` ``==`` ``!=`` ``:=``)
    alone."""
    out: list[str] = []
    n = len(atoms)
    for i, a in enumerate(atoms):
        if a == "=":
            pk = _prev_nonspace_idx(out)
            prev = out[pk] if pk >= 0 else ""
            nxt = atoms[i + 1] if i + 1 < n else ""
            if prev in {"<", ">", "!", ":", "="} or nxt == "=":
                out.append(a)
                continue
            while out and out[-1].strip() == "":
                out.pop()
            out.append(" ")
            out.append("=")
            out.append(" ")
        else:
            if a.strip() == "" and out and out[-1] == " ":
                continue  # collapse runs of space
            out.append(a)
    return out


def _normalize_span_body(body: str) -> str:
    atoms = _tokenize_math(body)
    atoms = _apply_frac(atoms)
    atoms = _space_equals(atoms)
    return "".join(atoms)


_SPAN_RE = re.compile(r"(\$\$.+?\$\$|\$.+?\$)", re.DOTALL)


def _process_spans(text: str) -> str:
    """Apply the in-math normalizers to each ``$...$`` / ``$$...$$`` span, leaving
    prose untouched."""
    def repl(m: re.Match) -> str:
        s = m.group(0)
        if s.startswith("$$"):
            inner = s[2:-2]
            return "$$" + _normalize_span_body(inner) + "$$"
        inner = s[1:-1]
        return "$" + _normalize_span_body(inner) + "$"
    return _SPAN_RE.sub(repl, text)


# --------------------------------------------------------------------------- #
# Whole-text normalizers
# --------------------------------------------------------------------------- #


def _fix_delimiters(text: str) -> str:
    text = text.replace("\\(", "$").replace("\\)", "$")
    text = text.replace("\\[", "$$").replace("\\]", "$$")
    return text


def _fix_dashes(text: str) -> str:
    # em/en dash -> hyphen-minus; a literal '---'/'--' run -> single hyphen.
    text = text.replace("—", "-").replace("–", "-")
    text = re.sub(r"(?<!-)-{2,3}(?!-)", "-", text)
    return text


def _strip_fences(text: str) -> str:
    # drop whole ```/~~~ fence lines, then remove any stray backticks (no fenced
    # code / inline code is permitted in submissions).
    text = re.sub(r"(?m)^[ \t]*(?:`{3,}|~{3,}).*$\n?", "", text)
    text = text.replace("`", "")
    return text


def normalize_text(text: str | None) -> str:
    """Full normalize pass for a prose+LaTeX field (question / solution)."""
    if not text:
        return text or ""
    out = _fix_delimiters(text)
    out = _fix_dashes(out)
    out = _strip_fences(out)
    out = _process_spans(out)
    return out


def ensure_inline_answer(s: str | None) -> str:
    """Guarantee the Final Answer is a single inline ``$...$`` expression
    (LaTeX §6 / guidelines §3.3a). Down-converts ``$$..$$`` display form, wraps a
    bare body, and normalizes ``=`` / slash-fractions inside it."""
    s = (s or "").strip()
    if not s:
        return s
    s = _fix_dashes(_strip_fences(s))
    if s.startswith("$$") and s.endswith("$$"):
        body = s[2:-2].strip()
    elif s.startswith("$") and s.endswith("$"):
        body = s[1:-1].strip()
    else:
        body = s
    body = _normalize_span_body(body)
    return f"${body}$" if body else ""


_UNIT_DEN_RE = re.compile(r"^([A-Za-zµμ]+)(\^?-?\d+)?$")


def normalize_answer_unit(unit: str | None) -> str:
    """Rewrite simple slash compound units to SI negative-power form for the bare
    Answer Unit metadata field: ``cm^3/s`` -> ``cm^3 s^-1``, ``m/s^2`` -> ``m s^-2``.
    Leaves anything with parentheses / multiple-token denominators unchanged."""
    u = (unit or "").strip()
    if not u or "/" not in u or "(" in u or ")" in u:
        return u
    parts = u.split("/")
    num = parts[0].strip()
    out = [num] if num else []
    for den in parts[1:]:
        den = den.strip()
        toks = den.split()
        if len(toks) != 1:
            return u  # too complex to be safe
        m = _UNIT_DEN_RE.match(toks[0])
        if not m:
            return u
        base, exp = m.group(1), m.group(2)
        if not exp:
            out.append(f"{base}^-1")
        else:
            e = exp.lstrip("^")
            try:
                out.append(f"{base}^{-int(e)}")
            except ValueError:
                return u
    return " ".join(out)


def title_case_points(points: list[str] | None, *, cap: int = 5) -> list[str]:
    """Title-Case each key point (validator caser, preserves physics symbols) and
    cap the count at ``cap`` (LaTeX §12 / guidelines §6.3)."""
    if not points:
        return []
    out = [_to_title_case(str(p).strip()) for p in points if str(p).strip()]
    return out[:cap]


def coerce_level_name(name: object) -> str:
    """Map any level string onto the spec vocabulary {Undergraduate, Graduate}
    (PhD/Doctorate/Postgraduate/Master -> Graduate)."""
    s = str(name or "").strip().lower()
    if "under" in s or s in {"ug", "bachelor", "bachelors", "bsc"}:
        return "Undergraduate"
    return "Graduate"


def classify_question_type(final_answer: str | None, declared: object = None) -> str:
    """Pick the spec question type {numerical, latex_formula, mcq}.

    ``essay-style`` (and any non-enum value) is mapped, not passed through:
    an MCQ stays MCQ; otherwise the answer body decides — a pure number is
    ``numerical``, anything symbolic (LaTeX command, letters, fraction) is
    ``latex_formula``.
    """
    d = str(declared or "").strip().lower().replace(" ", "_").replace("-", "_")
    if d in {"mcq", "multiple_choice", "multiple_choice_question", "multiplechoice"}:
        return "mcq"
    body = (final_answer or "").strip()
    if body.startswith("$") and body.endswith("$"):
        body = body[1:-1].strip()
    # a pure (possibly scientific-notation / decimal / signed) number?
    numeric = re.fullmatch(
        r"[+-]?\d+(?:\.\d+)?(?:\s*\\times\s*10\^\{?-?\d+\}?)?", body
    )
    if numeric:
        return "numerical"
    if d in {"numerical", "numeric", "number", "value"} and not body:
        return "numerical"
    return "latex_formula"
