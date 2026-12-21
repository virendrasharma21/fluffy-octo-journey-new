"""LaTeX + Alibaba structural rule validation.

``validate_latex(text)`` checks the LaTeX formatting standards
(``_reference/latex_formatting_standards.md``). ``validate_alibaba(qa)`` adds
the structural Q&A rules from ``_reference/alibaba_training_guidelines.md``
(single-question, single-answer, <=50-char inline final answer, SI units,
no proof/judgment/branching, etc.).

Each issue is reported as a :class:`Violation` with ``severity`` ``"error"``
(a hard Alibaba violation) or ``"warning"`` (style). The functions are
heuristic and deterministic; they never raise.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(slots=True)
class Violation:
    """A single rule violation."""

    severity: str  # "error" | "warning"
    code: str
    message: str

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        return f"[{self.severity}:{self.code}] {self.message}"


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #


def _math_spans(text: str) -> list[str]:
    """Return the contents of ``$$...$$`` and ``$...$`` spans."""
    out: list[str] = []
    work = text
    for m in re.finditer(r"\$\$(.+?)\$\$", work, re.DOTALL):
        out.append(m.group(1))
    work = re.sub(r"\$\$(.+?)\$\$", lambda mm: " " * len(mm.group(0)), work, flags=re.DOTALL)
    for m in re.finditer(r"\$(.+?)\$", work, re.DOTALL):
        out.append(m.group(1))
    return out


# Compound-unit slash (m/s, km/h, kg/m^3, J/K ...): both operands are recognized
# SI unit symbols. We don't flag these as fractions (a/b), but the standards
# prefer negative powers, so they become a style warning. Single-letter math
# variables like a/b are NOT units and remain slash-fraction errors.
_UNIT_SYMS = (
    r"(?:m|s|kg|g|cm|mm|km|nm|pm|N|J|W|V|A|K|T|C|F|H|S|Pa|Hz|mol|rad|cd|"
    r"GeV|MeV|keV|eV|min|h|L)"
)
_COMPOUND_UNIT_SLASH = re.compile(
    rf"\b{_UNIT_SYMS}\s*/\s*{_UNIT_SYMS}(?:\s*\^?\{{?-?\d+\}}?)?\b"
)

# A "real" slash fraction between operands (variables/numbers/parens).
_SLASH_FRAC = re.compile(r"[A-Za-z0-9\)\]]\s*/\s*[A-Za-z0-9\(\\]")

# Multiplication via bare asterisk between operands.
_STAR_MUL = re.compile(r"[A-Za-z0-9\)\]]\s*\*\s*[A-Za-z0-9\(\\]")


# --------------------------------------------------------------------------- #
# LaTeX formatting rules (latex_formatting_standards.md)
# --------------------------------------------------------------------------- #


def validate_latex(text: str | None) -> list[Violation]:
    """Validate a text/LaTeX field against the formatting standards.

    Detects: forbidden ``\\(...\\)`` / ``\\[...\\]`` math delimiters; slash
    fractions ``a/b`` inside math; units not wrapped in ``\\mathrm{}``; em dash;
    fenced code blocks; missing whitespace around ``=`` in math.
    """
    violations: list[Violation] = []
    if not text:
        return violations

    # B1: \(...\) inline delimiters
    if re.search(r"\\\(", text) or re.search(r"\\\)", text):
        violations.append(
            Violation("error", "B1_paren_delim",
                      r"Use $...$ for inline math, not \(...\).")
        )
    # B2: \[...\] display delimiters
    if re.search(r"\\\[", text) or re.search(r"\\\]", text):
        violations.append(
            Violation("error", "B2_bracket_delim",
                      r"Use $$...$$ for display math, not \[...\].")
        )

    # B7: fenced code blocks (``` or ~~~)
    if re.search(r"`{3,}", text) or re.search(r"~{3,}", text):
        violations.append(
            Violation("error", "B7_fenced_code", "Fenced code blocks are not allowed.")
        )

    # B6: em dash
    if "—" in text or re.search(r"(?<!-)---(?!-)", text):
        violations.append(
            Violation("error", "B6_em_dash", "Use '-' for subtraction/ranges, not an em dash.")
        )

    # B5: bare asterisk multiplication inside math
    for span in _math_spans(text):
        if _STAR_MUL.search(span):
            violations.append(
                Violation("warning", "B5_star_mul",
                          r"Use \times or \cdot for multiplication, not '*'.")
            )
            break

    # B4: slash fractions inside math (excluding compound-unit slashes, which
    # become a separate style warning).
    for span in _math_spans(text):
        # strip compound-unit slashes first so they don't trip the frac check
        stripped = _COMPOUND_UNIT_SLASH.sub(" ", span)
        if _SLASH_FRAC.search(stripped):
            violations.append(
                Violation("error", "B4_slash_fraction",
                          r"Use \frac{a}{b} (or \tfrac/\dfrac), not slash fractions a/b.")
            )
            break
    for span in _math_spans(text):
        if _COMPOUND_UNIT_SLASH.search(span):
            violations.append(
                Violation("warning", "B4b_unit_slash",
                          r"Prefer negative powers (m\,s^{-1}) over m/s for compound units.")
            )
            break

    # B3: units not wrapped in \mathrm — number followed by a short bare letter
    # token outside math-mode unit wrapping (e.g. '3 m', '10 cm').
    bare_unit = re.compile(
        r"\b\d+(?:\.\d+)?\s+(?:m|s|kg|g|cm|mm|km|N|J|W|V|A|K|Pa|Hz|mol|GeV|MeV|eV|rad)\b"
    )
    # Only flag if it's NOT already inside a \mathrm somewhere near; simple pass:
    for m in bare_unit.finditer(text):
        frag = text[max(0, m.start() - 12): m.end() + 2]
        if "\\mathrm" not in frag and "\\text" not in frag:
            violations.append(
                Violation("warning", "B3_unit_mathrm",
                          r"Wrap units in \mathrm{...} with a thin space, e.g. 3\,\mathrm{m}.")
            )
            break

    # B10: missing whitespace around '=' inside math (style)
    for span in _math_spans(text):
        if re.search(r"[A-Za-z0-9\)\}]=[A-Za-z0-9\(\\]", span):
            violations.append(
                Violation("warning", "B10_equals_space",
                          r"Maintain whitespace around '=' in math: $x = y$, not $x=y$.")
            )
            break

    # ----- additional standards (§1 §4 §5 §7 §8 §9 §11) ------------------- #
    # B11: math / scientific notation / LaTeX commands left OUTSIDE any $...$.
    _outside = re.sub(r"\$\$.+?\$\$", " ", text, flags=re.DOTALL)
    _outside = re.sub(r"\$.+?\$", " ", _outside, flags=re.DOTALL)
    if (re.search(r"(?<!\\)\\[A-Za-z]{2,}", _outside)
            or re.search(r"\b\d+(?:\.\d+)?\s*[x×]\s*10\s*\^?\s*-?\d+", _outside)
            or re.search(r"[A-Za-z0-9]\^\{?-?\d", _outside)):
        violations.append(
            Violation("warning", "B11_undelimited_math",
                      "Math, scientific notation, and Greek/LaTeX symbols must be inside $...$.")
        )

    # B12: an SI prefix COMMAND (\mu, \micro) placed inside \mathrm{...}.
    if re.search(r"\\mathrm\{[^}]*\\(?:mu|micro)[^}]*\}", text):
        violations.append(
            Violation("warning", "B12_prefix_in_mathrm",
                      r"Put SI prefixes outside \mathrm: $30\,\mu\mathrm{m}$, not $30\,\mathrm{\mu m}$.")
        )

    # B13: sentence punctuation captured INSIDE a $...$ span.
    if re.search(r"[,.;:]\$(?!\$)", text):
        violations.append(
            Violation("warning", "B13_punct_in_math",
                      "Place punctuation OUTSIDE $...$: '$E = mc^2$,' not '$E = mc^2,$'.")
        )

    _TRIG = (r"sin|cos|tan|cot|sec|csc|sinh|cosh|tanh|coth|"
             r"arcsin|arccos|arctan")
    for span in _math_spans(text):
        # B14: derivative written with italic d instead of upright \mathrm{d}.
        if re.search(r"\\[dt]?frac\s*\{\s*d[A-Za-z]", span):
            violations.append(
                Violation("warning", "B14_upright_d",
                          r"Use upright \mathrm{d} in derivatives: \frac{\mathrm{d}y}{\mathrm{d}x}.")
            )
            break
    for span in _math_spans(text):
        # B15: integral without a thin space '\,' before the differential.
        if "\\int" in span and "\\," not in span:
            violations.append(
                Violation("warning", "B15_integral_thin_space",
                          r"Add a thin space before the differential: \int f(x)\,\mathrm{d}x.")
            )
            break
    for span in _math_spans(text):
        # B16: trig/hyperbolic function name without a leading backslash.
        if re.search(rf"(?<![\\A-Za-z])(?:{_TRIG})\s*[\(\^]", span):
            violations.append(
                Violation("warning", "B16_trig_command",
                          r"Use backslashed trig commands: \sin, \cos, \tanh, ...")
            )
            break
    for span in _math_spans(text):
        # B17: log/exp without a leading backslash.
        if re.search(r"(?<![\\A-Za-z])(?:ln|log|exp)\s*[\(\s]", span):
            violations.append(
                Violation("warning", "B17_log_command",
                          r"Use backslashed commands: \ln, \log, \exp.")
            )
            break
    for span in _math_spans(text):
        # B18: a multi-letter sub/superscript word not wrapped in \mathrm/\text.
        if re.search(r"[_^]\{[A-Za-z]{2,}\}", span):
            violations.append(
                Violation("warning", "B18_script_mathrm",
                          r"Multi-letter sub/superscripts upright: $E_{\mathrm{avg}}$, not $E_{avg}$.")
            )
            break
    for span in _math_spans(text):
        # B19: a plain '(' wrapping a tall construct (should be \left( ... \right)).
        if re.search(r"(?<!\\left)\(\s*\\(?:d?frac|tfrac|sum|prod|int)\b", span):
            violations.append(
                Violation("warning", "B19_scalable_brackets",
                          r"Use scalable brackets around tall expressions: \left(\frac{a}{b}\right).")
            )
            break
    for span in _math_spans(text):
        # B20: an align environment nested inside $...$ / $$...$$ (forbidden).
        if "\\begin{align" in span:
            violations.append(
                Violation("error", "B20_align_in_math",
                          r"Do not wrap \begin{align} inside $...$/$$...$$ (it is already math mode).")
            )
            break

    # B21: a chemical reaction written without mhchem \ce{...} (rare in physics).
    if "\\ce{" not in text and re.search(r"[A-Za-z]\d*\s*\+\s*[A-Za-z]\d*[^$\n]*?->", text):
        violations.append(
            Violation("warning", "B21_mhchem",
                      r"Write chemical species/reactions with \ce{...} (mhchem).")
        )

    return violations


# SI base + derived units (and the dimensionless empty string). Used by the A4b
# allowlist check; common SI prefixes are stripped before the lookup.
_SI_UNITS = {
    "m", "kg", "g", "s", "A", "K", "mol", "cd", "rad", "sr",
    "Hz", "N", "Pa", "J", "W", "C", "V", "F", "ohm", "S", "Wb", "T", "H",
    "lm", "lx", "Bq", "Gy", "Sv", "kat", "L", "min", "h", "d",
}
_SI_PREFIXES = ("Y", "Z", "E", "P", "T", "G", "M", "k", "h", "da",
                "d", "c", "m", "u", "µ", "μ", "n", "p", "f", "a", "z", "y")


def _unit_token_is_si(tok: str) -> bool:
    """True if a single unit token (optionally SI-prefixed, optional exponent) is
    an SI/SI-derived unit."""
    base = re.sub(r"\^?-?\d+$", "", tok).strip()
    base = base.replace("{", "").replace("}", "")
    if not base:
        return True
    if base in _SI_UNITS:
        return True
    for p in sorted(_SI_PREFIXES, key=len, reverse=True):
        if base.startswith(p) and base[len(p):] in _SI_UNITS:
            return True
    return False


# --------------------------------------------------------------------------- #
# Alibaba structural rules (alibaba_training_guidelines.md)
# --------------------------------------------------------------------------- #

# Multi-part / sub-question markers.
_MULTIPART_PATTERNS = [
    (re.compile(r"\(\s*[a-d]\s*\)"), "part labels like (a)/(b)"),
    (re.compile(r"\(\s*(?:i{1,3}|iv|v|vi{0,3})\s*\)", re.IGNORECASE), "roman-numeral parts (i)/(ii)"),
    (re.compile(r"\bpart\s+\d+\b", re.IGNORECASE), "explicit 'Part N'"),
    (re.compile(r"\bsub[- ]?question", re.IGNORECASE), "'sub-question'"),
    (re.compile(r"\banswer\s+in\s+order\b", re.IGNORECASE), "'answer in order'"),
    (re.compile(r"\beach\s+building\s+on\s+the\s+previous\b", re.IGNORECASE),
     "'each building on the previous'"),
    (re.compile(r"\b(?:also|then)\s+(?:find|determine|calculate|compute)\b", re.IGNORECASE),
     "secondary ask (also/then find...)"),
    (re.compile(r"\bdeterminations\b", re.IGNORECASE), "'determinations' (multiple asks)"),
]

# Proof / judgment / subjective phrasing (not permitted).
_FORBIDDEN_ASK = [
    (re.compile(r"\bprove\b", re.IGNORECASE), "proof requested ('prove')"),
    (re.compile(r"\bshow\s+that\b", re.IGNORECASE), "proof requested ('show that')"),
    (re.compile(r"\bjustify\b", re.IGNORECASE), "justification requested ('justify')"),
    (re.compile(r"\btrue\s+or\s+false\b", re.IGNORECASE), "true/false judgment"),
    (re.compile(r"\bstate\s+whether\b", re.IGNORECASE), "true/false judgment ('state whether')"),
    (re.compile(r"\bdo\s+you\s+agree\b", re.IGNORECASE), "subjective ('do you agree')"),
    (re.compile(r"\bin\s+your\s+opinion\b", re.IGNORECASE), "subjective ('in your opinion')"),
]

# External-reference phrasing (not self-contained).
_EXTERNAL_REF = [
    (re.compile(r"\bas\s+shown\b", re.IGNORECASE), "'as shown'"),
    (re.compile(r"\bsee\s+(?:the\s+)?figure\b", re.IGNORECASE), "'see figure'"),
    (re.compile(r"\bfigure\s+\d", re.IGNORECASE), "'Figure N'"),
    (re.compile(r"\bin\s+the\s+figure\b", re.IGNORECASE), "'in the figure'"),
    (re.compile(r"\b(?:table|figure)\s+below\b", re.IGNORECASE), "'table/figure below'"),
    (re.compile(r"\busing\s+the\s+table\b", re.IGNORECASE), "'using the table'"),
    (re.compile(r"\balready\s+(?:known|shown)\b", re.IGNORECASE), "'already known/shown'"),
    (re.compile(r"\beasy\s+to\s+(?:know|see)\b", re.IGNORECASE), "'easy to know/see'"),
]

# Branching / case-analysis phrasing.
_BRANCHING = [
    (re.compile(r"\bdepend(?:s|ing)?\s+on\b", re.IGNORECASE), "'depends on' (branching)"),
    (re.compile(r"\bif\b.+\belse\b", re.IGNORECASE | re.DOTALL), "if/else case branching"),
    (re.compile(r"\bcase\s+\d", re.IGNORECASE), "explicit 'Case N' branching"),
]

# Non-SI unit hints.
_NON_SI = [
    (re.compile(r"\berg\b", re.IGNORECASE), "erg (CGS)"),
    (re.compile(r"\bdyne\b", re.IGNORECASE), "dyne (CGS)"),
    (re.compile(r"\bstatcoulomb\b", re.IGNORECASE), "statcoulomb (CGS)"),
    (re.compile(r"\bgauss\b", re.IGNORECASE), "gauss (CGS)"),
    (re.compile(r"\b(?:lb|lbs|pound)\b", re.IGNORECASE), "pound (Imperial)"),
    (re.compile(r"\b(?:ft|feet|foot)\b", re.IGNORECASE), "foot (Imperial)"),
    (re.compile(r"\b(?:inch|inches)\b", re.IGNORECASE), "inch (Imperial)"),
    (re.compile(r"\bmph\b", re.IGNORECASE), "mph (Imperial)"),
    (re.compile(r"\bcalorie(?:s)?\b", re.IGNORECASE), "calorie (non-SI)"),
]


def _count_question_marks(text: str) -> int:
    return text.count("?")


def validate_alibaba(qa: "object") -> list[Violation]:
    """Validate a fully-authored :class:`~alibaba_physics.schema.AlibabaQA`.

    Combines LaTeX formatting checks on the question/solution/final-answer
    fields with the Alibaba structural rules (single question, single inline
    answer under 50 chars, SI units, no proof/judgment/branching/external refs,
    numbered steps, MCQ option count).
    """
    # Import locally to avoid a hard import cycle at module import time.
    from .schema import AlibabaQA

    violations: list[Violation] = []
    if not isinstance(qa, AlibabaQA):
        violations.append(Violation("error", "TYPE", "Object is not an AlibabaQA."))
        return violations

    q = qa.question or ""

    # ---- LaTeX formatting on the text fields ----
    for field_name, text in (
        ("question", q),
        ("solution_process", qa.solution_process or ""),
        ("final_answer", qa.final_answer or ""),
    ):
        for v in validate_latex(text):
            violations.append(
                Violation(v.severity, f"{v.code}@{field_name}", v.message)
            )

    # ---- A1: single question (no multi-part markers) ----
    for pat, label in _MULTIPART_PATTERNS:
        if pat.search(q):
            violations.append(
                Violation("error", "A1_multi_question",
                          f"Multi-part / sequential structure detected: {label}.")
            )
            break
    if _count_question_marks(q) > 1:
        violations.append(
            Violation("warning", "A1_multi_qmark",
                      f"Question contains {_count_question_marks(q)} '?' marks; "
                      "should ask exactly one thing.")
        )

    # ---- A12: no proof / judgment / subjective ----
    for pat, label in _FORBIDDEN_ASK:
        if pat.search(q):
            violations.append(
                Violation("error", "A12_forbidden_ask",
                          f"Disallowed question style: {label}.")
            )
            break

    # ---- A6: self-containment (no external refs) ----
    for pat, label in _EXTERNAL_REF:
        if pat.search(q):
            violations.append(
                Violation("error", "A6_external_ref",
                          f"Question is not self-contained: {label}.")
            )
            break

    # ---- A7: no case branching ----
    for pat, label in _BRANCHING:
        if pat.search(q):
            violations.append(
                Violation("warning", "A7_branching",
                          f"Possible scenario branching: {label}.")
            )
            break

    # ---- A2 / A3 / A14: final answer single, inline, <=50 chars ----
    fa = (qa.final_answer or "").strip()
    if not (fa.startswith("$") and fa.endswith("$")):
        violations.append(
            Violation("error", "A14_inline_answer",
                      "Final answer must be a single inline math expression in $...$.")
        )
    if fa.startswith("$$"):
        violations.append(
            Violation("error", "A14_display_answer",
                      "Final answer must be inline ($...$), not display ($$...$$).")
        )
    body = qa.final_answer_body
    if len(body) > 50:
        violations.append(
            Violation("error", "A3_answer_len",
                      f"Final answer is {len(body)} chars (> 50 limit).")
        )
    if re.search(r"\bor\b", body, re.IGNORECASE) or "," in body:
        violations.append(
            Violation("warning", "A2_single_answer",
                      "Final answer should be a single value/formula (no disjunction).")
        )

    # ---- A4: SI units only (denylist of common non-SI units) ----
    for pat, label in _NON_SI:
        if pat.search(qa.answer_unit or "") or pat.search(q):
            violations.append(
                Violation("error", "A4_non_si_unit",
                          f"Non-SI unit detected: {label}.")
            )
            break
    # ---- A4b: answer_unit should resolve to SI base/derived units (allowlist) ----
    _au = (qa.answer_unit or "").strip()
    if _au:
        _toks = re.split(r"[\s*/·]+", _au.replace("\\,", " ").replace("\\cdot", " "))
        _unknown = [t for t in _toks if t and not _unit_token_is_si(t)]
        if _unknown:
            violations.append(
                Violation("warning", "A4b_non_si_unit",
                          f"Answer unit '{_au}' has non-SI/unrecognized token(s): "
                          f"{', '.join(_unknown)}.")
            )

    # ---- A13: numbered solution steps ----
    if qa.solution_process and not re.search(r"Step\s+\d+\s*:", qa.solution_process):
        violations.append(
            Violation("warning", "A13_numbered_steps",
                      "Solution should use numbered 'Step N:' headers.")
        )

    # ---- key points: 3-5 title-case topic names ----
    if qa.key_points:
        if not (3 <= len(qa.key_points) <= 5):
            violations.append(
                Violation("warning", "KP_count",
                          f"Key points should number 3-5 (got {len(qa.key_points)}).")
            )
        for kp in qa.key_points:
            if kp != _to_title_case(kp):
                violations.append(
                    Violation("warning", "KP_title_case",
                              f"Key point '{kp}' should be Title Case.")
                )
                break

    # ---- MCQ option count ----
    if qa.question_type == "mcq":
        if qa.options is None or len(qa.options) != 10:
            violations.append(
                Violation("error", "A9_mcq_options",
                          "MCQ must have exactly 10 options (A..J).")
            )

    return violations


def _to_title_case(s: str) -> str:
    """Title-case helper that keeps short joiner words lowercase."""
    small = {"of", "the", "and", "in", "to", "a", "an", "for", "on", "at", "by", "with"}
    words = s.split()
    out: list[str] = []
    for i, w in enumerate(words):
        lw = w.lower()
        # Single-letter words are almost always physics symbols/labels (A, B,
        # Q, n, ...). Preserve their original case at any position rather than
        # treating "a" as a lowercased joiner word.
        if len(lw) == 1:
            out.append(w)
        elif i != 0 and lw in small:
            out.append(lw)
        else:
            out.append(w[:1].upper() + w[1:] if w else w)
    return " ".join(out)


# --------------------------------------------------------------------------- #
# Per-deliverable validation (the emitted <case_id>.json template object)
# --------------------------------------------------------------------------- #


def validate_template_object(obj: dict) -> list[Violation]:
    """Validate an emitted per-case template dict against the LaTeX + structural
    standards (the checks that apply to the deliverable's authored fields:
    input_text / solution_process / final_answer / question_type / level /
    knowledge_points / answer_unit). Returns the list of Violations (never raises);
    the emit path logs these to a ``<case_id>.violations.json`` sidecar."""
    out: list[Violation] = []

    for name in ("input_text", "solution_process", "final_answer"):
        text = obj.get(name, "")
        if isinstance(text, str):
            for v in validate_latex(text):
                out.append(Violation(v.severity, f"{v.code}@{name}", v.message))

    fa = (obj.get("final_answer") or "").strip()
    if fa and not (fa.startswith("$") and fa.endswith("$") and not fa.startswith("$$")):
        out.append(Violation("error", "A14_inline_answer@final_answer",
                             "Final answer must be a single inline $...$ expression."))
    body = fa[1:-1].strip() if fa.startswith("$") and fa.endswith("$") else fa
    if len(body) > 50:
        out.append(Violation("error", "A3_answer_len@final_answer",
                             f"Final answer body is {len(body)} chars (> 50)."))

    qt = str(obj.get("question_type", "")).strip()
    if qt not in {"numerical", "latex_formula", "mcq"}:
        out.append(Violation("error", "QTYPE_enum@question_type",
                             f"question_type '{qt}' must be numerical/latex_formula/mcq."))

    lvl_field = obj.get("level")
    lvl = lvl_field.get("name") if isinstance(lvl_field, dict) else lvl_field
    if str(lvl or "") not in {"Undergraduate", "Graduate"}:
        out.append(Violation("warning", "LEVEL_enum@level",
                             f"level '{lvl}' must be Undergraduate/Graduate."))

    kps = obj.get("knowledge_points") or []
    if not (3 <= len(kps) <= 5):
        out.append(Violation("warning", "KP_count@knowledge_points",
                             f"knowledge_points should number 3-5 (got {len(kps)})."))
    for kp in kps:
        if str(kp) != _to_title_case(str(kp)):
            out.append(Violation("warning", "KP_title_case@knowledge_points",
                                 f"knowledge point '{kp}' should be Title Case."))
            break

    au = str(obj.get("answer_unit", "") or "").strip()
    if au:
        for pat, label in _NON_SI:
            if pat.search(au):
                out.append(Violation("error", "A4_non_si_unit@answer_unit",
                                     f"Non-SI unit: {label}."))
                break
        toks = re.split(r"[\s*/·]+", au.replace("\\,", " ").replace("\\cdot", " "))
        unknown = [t for t in toks if t and not _unit_token_is_si(t)]
        if unknown:
            out.append(Violation("warning", "A4b_non_si_unit@answer_unit",
                                 f"answer_unit '{au}' non-SI token(s): {', '.join(unknown)}."))
    return out
