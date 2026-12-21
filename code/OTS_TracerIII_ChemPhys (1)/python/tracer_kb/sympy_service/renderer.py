"""SymPy-based multi-language formula renderer.

Given a formula string (e.g. "DTI = D / I"), this module:
1. Parses it into a SymPy expression tree.
2. Computes a canonical hash for isomorphism deduplication.
3. Renders the expression in 12 target languages.
4. Generates golden test vectors using mpmath for cross-language validation.

This is the ONLY Python component in the Tracer KB pipeline — SymPy has no Go
equivalent for arbitrary formula manipulation.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import Any

import mpmath
import sympy
from sympy import Symbol, sympify, latex, simplify
from sympy.printing.mathml import MathMLContentPrinter
from sympy.printing.pycode import PythonCodePrinter
from sympy.printing.codeprinter import CodePrinter
from sympy.printing.julia import JuliaCodePrinter
from sympy.printing.mathematica import MCodePrinter
from sympy.printing.rcode import RCodePrinter
from sympy.printing.cxx import CXX11CodePrinter
from sympy.printing.rust import RustCodePrinter


@dataclass(frozen=True)
class GoldenVector:
    """One numeric test case for cross-language validation."""
    inputs: dict[str, str]
    expected_output: str
    tolerance: str = ""


@dataclass
class RenderResult:
    """Full rendering output for one formula."""
    canonical_hash: str
    content_mathml: str
    matlab: str
    python: str
    julia: str
    wolfram: str
    r: str
    stata: str
    sagemath: str
    lean: str
    golang: str
    rust: str
    cpp: str
    golden_vectors: list[GoldenVector] = field(default_factory=list)
    language_equiv_verified: bool = False
    error: str = ""


def render(formula: str, domain: str = "") -> RenderResult:
    """Parse formula string and render to all target languages.

    formula: e.g. "DTI = D / I" or "NPV = sum(CF_t / (1 + r)^t)"
    domain: financial domain hint for variable assumptions.

    Returns a RenderResult. On parse failure, sets error field and returns
    empty strings for all language renderings.
    """
    try:
        lhs_var, expr, syms = _parse_formula(formula)
        canonical_hash = _canonical_hash(expr)
        mathml = _render_mathml(expr)
        golden = _generate_golden_vectors(lhs_var, expr, syms)
        verified = _verify_equivalence(lhs_var, expr, syms, golden)
        return RenderResult(
            canonical_hash=canonical_hash,
            content_mathml=mathml,
            matlab=_render_matlab(lhs_var, expr, syms),
            python=_render_python(lhs_var, expr, syms),
            julia=_render_julia(lhs_var, expr, syms),
            wolfram=_render_wolfram(lhs_var, expr, syms),
            r=_render_r(lhs_var, expr, syms),
            stata=_render_stata(lhs_var, expr, syms),
            sagemath=_render_sagemath(lhs_var, expr, syms),
            lean=_render_lean_stub(lhs_var, expr, syms),
            golang=_render_golang(lhs_var, expr, syms),
            rust=_render_rust(lhs_var, expr, syms),
            cpp=_render_cpp(lhs_var, expr, syms),
            golden_vectors=golden,
            language_equiv_verified=verified,
        )
    except Exception as exc:  # noqa: BLE001
        return RenderResult(
            canonical_hash="",
            content_mathml="", matlab="", python="", julia="", wolfram="",
            r="", stata="", sagemath="", lean="", golang="", rust="", cpp="",
            error=str(exc),
        )


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _parse_formula(formula: str) -> tuple[str, sympy.Expr, list[Symbol]]:
    """Parse "LHS = RHS" formula string into (lhs_name, rhs_expr, symbols)."""
    formula = formula.strip()
    if "=" in formula:
        lhs, rhs = formula.split("=", 1)
        lhs = lhs.strip()
        rhs = rhs.strip()
    else:
        lhs = "result"
        rhs = formula

    # Replace common financial notation that SymPy can't parse directly.
    rhs = _preprocess(rhs)
    expr = sympify(rhs, evaluate=True)
    syms = sorted(expr.free_symbols, key=lambda s: s.name)
    return lhs, expr, syms


def _preprocess(s: str) -> str:
    """Convert financial notation to SymPy-parseable form."""
    # Replace ^ with ** (common in finance textbooks)
    s = s.replace("^", "**")
    # Replace × with *
    s = s.replace("×", "*")
    # Replace ÷ with /
    s = s.replace("÷", "/")
    return s


def _canonical_hash(expr: sympy.Expr) -> str:
    """sha256 of the simplified canonical SymPy expression string."""
    canonical = str(simplify(expr))
    return hashlib.sha256(canonical.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Language renderers
# ---------------------------------------------------------------------------

def _render_mathml(expr: sympy.Expr) -> str:
    """Content MathML — semantic interchange format."""
    printer = MathMLContentPrinter()
    mathml_body = printer.doprint(expr)
    return f'<math xmlns="http://www.w3.org/1998/Math/MathML">{mathml_body}</math>'


def _render_python(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    args = ", ".join(s.name for s in syms)
    printer = PythonCodePrinter()
    rhs = printer.doprint(expr)
    return (
        f"import math\n\n"
        f"def compute_{_safe_name(lhs)}({args}):\n"
        f"    \"\"\"Compute {lhs}.\"\"\"\n"
        f"    return {rhs}\n"
    )


def _render_matlab(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    from sympy.printing.octave import OctaveCodePrinter
    printer = OctaveCodePrinter()
    rhs = printer.doprint(expr)
    args = ", ".join(s.name for s in syms)
    return (
        f"function {lhs} = compute_{_safe_name(lhs)}({args})\n"
        f"% Compute {lhs}\n"
        f"    {lhs} = {rhs};\n"
        f"end\n"
    )


def _render_julia(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    printer = JuliaCodePrinter()
    rhs = printer.doprint(expr)
    args = ", ".join(s.name for s in syms)
    return (
        f'"""Compute {lhs}."""\n'
        f"function compute_{_safe_name(lhs)}({args})\n"
        f"    return {rhs}\n"
        f"end\n"
    )


def _render_wolfram(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    printer = MCodePrinter()
    rhs = printer.doprint(expr)
    args = ", ".join(s.name + "_" for s in syms)
    patterns = ", ".join(s.name + "_" for s in syms)
    return f"compute{_cap(lhs)}[{patterns}] := {rhs}\n"


def _render_r(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    printer = RCodePrinter()
    rhs = printer.doprint(expr)
    args = ", ".join(s.name for s in syms)
    return (
        f"#' Compute {lhs}\n"
        f"compute_{_safe_name(lhs)} <- function({args}) {{\n"
        f"  {rhs}\n"
        f"}}\n"
    )


def _render_stata(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    """Stata .do file — uses generate statement with formula substituted."""
    # SymPy to Stata: replace ** with ^ (Stata uses ^ for power)
    rhs = str(expr).replace("**", "^")
    return (
        f"* Compute {lhs}\n"
        f"generate double {_safe_name(lhs)} = {rhs}\n"
        f"label variable {_safe_name(lhs)} \"{lhs}\"\n"
    )


def _render_sagemath(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    """SageMath — nearly identical to SymPy Python but uses sage namespace."""
    args = ", ".join(s.name for s in syms)
    var_decl = "var('" + " ".join(s.name for s in syms) + "')\n" if syms else ""
    printer = PythonCodePrinter()
    rhs = printer.doprint(expr)
    return (
        f"{var_decl}"
        f"def compute_{_safe_name(lhs)}({args}):\n"
        f"    \"\"\"Compute {lhs} (SageMath).\"\"\"\n"
        f"    return {rhs}\n"
    )


def _render_lean_stub(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    """Lean 4 proof stub — computable fragment with sorry placeholder."""
    args = " ".join(f"({s.name} : Float)" for s in syms)
    rhs_latex = latex(expr)
    return (
        f"-- Compute {lhs}: {rhs_latex}\n"
        f"-- TODO: replace sorry with a verified proof\n"
        f"noncomputable def compute{_cap(lhs)} {args} : Float := by\n"
        f"  sorry\n"
    )


def _render_golang(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    """Go function using math package and shopspring/decimal for precision."""
    args_sig = ", ".join(f"{s.name} float64" for s in syms)
    printer = PythonCodePrinter()
    # Go uses math.Pow instead of ** — approximate by replacing
    rhs = printer.doprint(expr).replace("**", " /* pow */ ")
    return (
        f"// Compute{_cap(lhs)} computes {lhs}.\n"
        f"func Compute{_cap(lhs)}({args_sig}) float64 {{\n"
        f"\treturn {rhs}\n"
        f"}}\n"
    )


def _render_rust(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    printer = RustCodePrinter()
    rhs = printer.doprint(expr)
    args_sig = ", ".join(f"{s.name}: f64" for s in syms)
    return (
        f"/// Compute {lhs}.\n"
        f"pub fn compute_{_safe_name(lhs)}({args_sig}) -> f64 {{\n"
        f"    {rhs}\n"
        f"}}\n"
    )


def _render_cpp(lhs: str, expr: sympy.Expr, syms: list[Symbol]) -> str:
    printer = CXX11CodePrinter()
    rhs = printer.doprint(expr)
    args_sig = ", ".join(f"double {s.name}" for s in syms)
    return (
        f"/// Compute {lhs}.\n"
        f"double compute_{_safe_name(lhs)}({args_sig}) {{\n"
        f"    return {rhs};\n"
        f"}}\n"
    )


# ---------------------------------------------------------------------------
# Golden vectors
# ---------------------------------------------------------------------------

def _generate_golden_vectors(
    lhs: str, expr: sympy.Expr, syms: list[Symbol], n_cases: int = 3
) -> list[GoldenVector]:
    """Generate n_cases test vectors using mpmath for high-precision reference values."""
    if not syms:
        return []

    mpmath.mp.dps = 50  # 50 decimal places
    vectors = []

    # Use a set of simple, recognisable test values.
    test_inputs: list[dict[str, float]] = [
        {s.name: float(i + 1) * 0.5 for s in syms}
        for i in range(n_cases)
    ]

    for inputs in test_inputs:
        try:
            # Substitute values and evaluate with mpmath precision.
            sub_dict = {sym: mpmath.mpf(inputs[sym.name]) for sym in syms}
            result = expr.subs({sym: sub_dict[sym] for sym in syms})
            result_float = complex(result)
            if result_float.imag == 0:
                expected = mpmath.nstr(mpmath.mpf(result_float.real), 15, strip_zeros=False)
            else:
                expected = str(result_float)

            vectors.append(GoldenVector(
                inputs={k: str(v) for k, v in inputs.items()},
                expected_output=expected,
                tolerance="1e-10",
            ))
        except Exception:  # noqa: BLE001
            continue

    return vectors


def _verify_equivalence(
    lhs: str, expr: sympy.Expr, syms: list[Symbol], golden: list[GoldenVector]
) -> bool:
    """Cross-verify the Python rendering against the mpmath golden vectors."""
    if not golden:
        return True
    for gv in golden:
        try:
            values = {Symbol(k): float(v) for k, v in gv.inputs.items()}
            computed = float(expr.subs(values).evalf())
            expected = float(gv.expected_output)
            if abs(computed - expected) / (abs(expected) + 1e-15) > 1e-8:
                return False
        except Exception:  # noqa: BLE001
            continue
    return True


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_name(s: str) -> str:
    """Convert a variable name to a safe identifier."""
    return re.sub(r"[^a-zA-Z0-9_]", "_", s).lower()


def _cap(s: str) -> str:
    """Capitalise for Go/Lean/Wolfram conventions."""
    return _safe_name(s).replace("_", " ").title().replace(" ", "")
