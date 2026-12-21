"""Structured inventory of the TRACER pure-math stack across multiple languages and MathML."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Layer(str, Enum):
    JULIA = "julia"
    WOLFRAM = "wolfram"
    R = "r"
    MATLAB = "matlab"
    PYTHON = "python"
    RUST = "rust"
    GO = "go"
    LEAN = "lean"
    MATHML = "mathml"
    STATA = "stata"
    SAGEMATH = "sagemath"
    CPP = "cpp"


@dataclass(frozen=True, slots=True)
class ToolEntry:
    """One tool, library, toolbox, or markup capability in the stack."""

    layer: Layer
    subsystem: str
    name: str
    description: str
    notes: str | None = None


PURE_MATH_SYNTHESIS = (
    "Use Julia for fast algorithm exploration and prototyping (convex programs, spectral PDEs, "
    "Oscar/Catlab-style formal structures). Use Wolfram Language/Mathematica for symbolic "
    "verification, special-function identities, and Entity/knowledge-base queries. Use R for "
    "statistically defensible evaluation analysis (tests, GLMs, uncertainty). Use MATLAB when "
    "control/signal/tensor toolboxes or disciplined optimization tied to MuPAD is the right fit. "
    "Use Python as TRACER's native host for arrays and SciPy/SymPy stacks, convex and discrete "
    "optimization (CVXPy, OR-Tools), statistics (statsmodels, scikit-learn), graphs (NetworkX), "
    "automatic differentiation (JAX, PyTorch), and SMT fragments (Z3). Use Rust for "
    "performance-critical numerics (nalgebra, faer, ndarray), sparse/MPFR-style arithmetic (rug), "
    "and optimization/graphs (argmin, petgraph). Use Go (gonum) for service-bound mat/stat/opt "
    "and math/big exact rationals. Use Lean 4 + Mathlib for machine-checked proofs and libraries. "
    "Use Content MathML + MathJax/KaTeX (and LaTeXML/OpenMath when needed) for semantic, "
    "web-ready mathematical documentation of TRACER-KB."
)

TOOLS: tuple[ToolEntry, ...] = (
    # --- Julia: OSCAR / algebra ---
    ToolEntry(
        Layer.JULIA,
        "oscar_stack",
        "AbstractAlgebra.jl",
        "Polynomial rings, generic abstract algebra; foundation for research-grade algebra.",
        "OSCAR project stack; pairs with Nemo/Hecke.",
    ),
    ToolEntry(
        Layer.JULIA,
        "oscar_stack",
        "Nemo.jl",
        "Fast basic algebra (rings, fields, matrices) underpinning Hecke/Oscar.",
        None,
    ),
    ToolEntry(
        Layer.JULIA,
        "oscar_stack",
        "Hecke.jl",
        "Number fields, algebraic number theory.",
        "Formalizing structures (e.g. logic-as-algebra) lives here.",
    ),
    ToolEntry(
        Layer.JULIA,
        "oscar_stack",
        "Oscar.jl",
        "Unifies algebra, geometry, number theory, combinatorics; Julia analogue to SageMath.",
        None,
    ),
    # --- Julia: categories & geometry ---
    ToolEntry(
        Layer.JULIA,
        "category_theory",
        "Catlab.jl",
        "Applied category theory: categories, functors, natural transformations as Julia types.",
        "Multi-agent formations as objects/morphisms; composition-of-systems thinking.",
    ),
    # --- Julia: optimization & analysis ---
    ToolEntry(
        Layer.JULIA,
        "convex_optimization",
        "Convex.jl",
        "Disciplined convex programming; pairs with SCS, ECOS.",
        "Prefer over JuMP for pure convex problems.",
    ),
    ToolEntry(
        Layer.JULIA,
        "spectral_methods",
        "ApproxFun.jl",
        "Functions as Chebyshev/Fourier data; spectral ODE/PDE; arithmetic on functions.",
        None,
    ),
    ToolEntry(
        Layer.JULIA,
        "combinatorics",
        "Combinatorics.jl",
        "Permutations, partitions, Young tableaux, Catalan numbers, etc.",
        None,
    ),
    ToolEntry(
        Layer.JULIA,
        "number_theory_light",
        "Primes.jl",
        "Prime sieves, factorization, primality testing.",
        None,
    ),
    ToolEntry(
        Layer.JULIA,
        "quasi_monte_carlo",
        "LatticeRules.jl + QuasiMonteCarlo.jl",
        "Quasi-random sampling for numerical integration; better MC convergence properties.",
        None,
    ),
    ToolEntry(
        Layer.JULIA,
        "series",
        "TaylorSeries.jl",
        "Taylor expansions to arbitrary order; sensitivity via coefficients.",
        None,
    ),
    ToolEntry(
        Layer.JULIA,
        "rigorous_numerics",
        "IntervalArithmetic.jl",
        "Interval bounds on every operation; certified numerics.",
        None,
    ),
    # --- Wolfram ---
    ToolEntry(
        Layer.WOLFRAM,
        "symbolic_core",
        "Solve / DSolve / Reduce",
        "Symbolic equation and differential-equation solving on hard cases.",
        "Core strength of the ecosystem.",
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "graphs",
        "Graph + GraphData",
        "Graph theory with large curated named-graph database; shortest paths, isomorphism, "
        "community visualization.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "knowledge",
        "Entity",
        "Computable knowledge base (countries, mathematical functions, curated properties).",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "exploration",
        "WolframAlpha integration",
        "Natural-language math queries before formalization.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "interaction",
        "Manipulate",
        "Instant interactive parameter exploration with sliders and plots.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "ecosystem",
        "ResourceFunction",
        "Community functions from the Wolfram Function Repository.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "special_functions",
        "MathematicalFunctionData",
        "Identities and representations database for special functions.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "compilation",
        "Compile / FunctionCompile",
        "WL to LLVM; bridge symbolic work to fast execution.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "rewriting",
        "WolframModel / Hypergraph",
        "Hypergraph rewriting; formal grammars / GENESIS-style expansion analogues.",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "algebra",
        "GroupTheory",
        "Permutation groups, Lie algebras, representation theory, character tables (built-in).",
        None,
    ),
    ToolEntry(
        Layer.WOLFRAM,
        "curated_data",
        "KnotData / PolyhedronData / GraphData / FiniteGroupData",
        "Named mathematical objects with computable properties.",
        None,
    ),
    # --- R ---
    ToolEntry(
        Layer.R,
        "base_stats",
        "stats",
        "Base package: GLMs, tests, time series, density estimation; conservative defaults.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "linear_algebra",
        "Matrix",
        "Sparse/dense matrices with S4 dispatch preserving structure (symmetric, triangular, …).",
        None,
    ),
    ToolEntry(
        Layer.R,
        "graphs",
        "igraph",
        "Fast graph algorithms; Louvain, Leiden, label propagation.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "arbitrary_precision_float",
        "Rmpfr",
        "MPFR-backed arbitrary precision with controlled significance.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "arbitrary_precision_int",
        "gmp",
        "Big integers and rationals; exact binomials via chooseZ.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "number_theory",
        "numbers",
        "Modular arithmetic, primitive roots, Legendre/Jacobi, continued fractions.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "combinatorics",
        "combinat",
        "Partitions, permutations, Stirling/Bell/Fibonacci-style sequences.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "numerical_practical",
        "pracma",
        "Roots, quadrature, interpolation, special functions (NumPy/scipy analogue, focused).",
        None,
    ),
    ToolEntry(
        Layer.R,
        "symbolic",
        "Ryacas",
        "R interface to Yacas CAS; symbolic steps inside R pipelines.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "spatial_stats",
        "spatstat",
        "Spatial statistics and point processes.",
        None,
    ),
    ToolEntry(
        Layer.R,
        "classical_stats",
        "MASS",
        "Robust statistics, distributions, multivariate analysis (textbook implementations).",
        None,
    ),
    ToolEntry(
        Layer.R,
        "optimization",
        "nloptr",
        "Nonlinear optimization via NLopt (COBYLA, BOBYQA, Nelder–Mead, …).",
        None,
    ),
    ToolEntry(
        Layer.R,
        "special_functions",
        "rmutil",
        "Bessel, beta, gamma, incomplete gamma, Pochhammer.",
        None,
    ),
    # --- MATLAB ---
    ToolEntry(
        Layer.MATLAB,
        "symbolic",
        "Symbolic Math Toolbox",
        "MuPAD-backed syms, solve, simplify, int, diff; symbolic-numeric in one runtime.",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "optimization",
        "Optimization Toolbox",
        "fmincon, linprog, intlinprog, quadprog; mature constraint handling.",
        "TRACER-style constrained optimization.",
    ),
    ToolEntry(
        Layer.MATLAB,
        "global_optimization",
        "Global Optimization Toolbox",
        "GA, particle swarm, simulated annealing, multistart for nonconvex objectives.",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "graphs",
        "graph / digraph",
        "Native since R2015b: shortestpath, conncomp, centrality, isdag.",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "tensors",
        "Tensor Toolbox (Sandia)",
        "CP/Tucker, sparse tensors; higher-order interaction structure.",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "parallel",
        "Parallel Computing Toolbox",
        "parfor, spmd, GPU arrays.",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "notebooks",
        "Live Scripts (.mlx)",
        "LaTeX math with code and plots for documented derivations.",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "spectral",
        "Chebfun",
        "Chebyshev representation; calculus on functions at near machine precision.",
        "MATLAB counterpart to ApproxFun.",
    ),
    ToolEntry(
        Layer.MATLAB,
        "convex_modeling",
        "CVX",
        "Original disciplined convex modeling (inspiration for Convex.jl / CVXPY).",
        None,
    ),
    ToolEntry(
        Layer.MATLAB,
        "optimization_extended",
        "YALMIP",
        "Beyond convex: robust optimization, SOS, BMIs.",
        None,
    ),
    # --- Python: core numerics & scientific computing ---
    ToolEntry(
        Layer.PYTHON,
        "core_numeric",
        "NumPy",
        "N-dimensional arrays, broadcasting, linear algebra (LAPACK-backed), FFT, polynomials.",
        "Foundation for most Python numerics.",
    ),
    ToolEntry(
        Layer.PYTHON,
        "core_numeric",
        "SciPy",
        "Sparse matrices, integration, ODEs, optimization, interpolation, special functions, "
        "sparse LA, graph routines (sparse.csgraph), stats (scipy.stats).",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "symbolic",
        "SymPy",
        "Computer algebra: simplify, solve, matrices, limits, series, symbolic integrals.",
        "Pairs with mpmath for arbitrary-precision specials.",
    ),
    ToolEntry(
        Layer.PYTHON,
        "symbolic",
        "mpmath",
        "Arbitrary-precision floats/complexes, special functions, hypergeometrics.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "stats",
        "pandas",
        "Tabular data, time series alignment, group-by; prerequisite for stats pipelines.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "stats",
        "statsmodels",
        "GLMs, ARIMA, hypothesis tests, formula interface (similar spirit to R's stats).",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "stats",
        "scikit-learn",
        "Regression, cross-validation, metrics; complements statsmodels for predictive ML stats.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "stats",
        "pingouin",
        "Readable statistical tests and effect sizes in a pandas-friendly API.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "graphs",
        "NetworkX",
        "Graph algorithms, generators, attributes, import/export; Python standard for graph theory.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "optimization",
        "CVXPY",
        "Disciplined convex programming; connects to OSQP, SCS, ECOS, commercial solvers.",
        "MATLAB CVX / Julia Convex conceptual cousin.",
    ),
    ToolEntry(
        Layer.PYTHON,
        "optimization",
        "PuLP",
        "Linear and mixed-integer linear programming modeling.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "optimization",
        "OR-Tools (ortools)",
        "Routing, scheduling, CP-SAT, MIP, linear solver wrappers from Google.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "autodiff",
        "JAX",
        "Composable autodiff, JIT, pmap; ideal for differentiable pipelines and research code.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "autodiff",
        "PyTorch",
        "Dynamic autodiff, neural and general tensor computations; training-time numerics.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "acceleration",
        "Numba",
        "LLVM JIT for NumPy-oriented Python functions and parallel loops.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "bayesian",
        "PyMC + ArviZ",
        "Probabilistic programming and Bayesian inference diagnostics; ArviZ for visualization.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "formal_smt",
        "z3-solver",
        "SMT solving, tactic-style scripts; finite-domain and theory reasoning alongside proofs.",
        "Complements Lean; does not replace interactive theorem proving.",
    ),
    ToolEntry(
        Layer.PYTHON,
        "uncertainty",
        "uncertainties",
        "Error propagation via automatic differentiation of scalar formulas.",
        None,
    ),
    ToolEntry(
        Layer.PYTHON,
        "quasi_monte_carlo",
        "SciPy.stats.qmc",
        "Sobol, Halton, Latin hypercube, other quasi-random sequences for integration and sampling.",
        "Julia QuasiMonteCarlo analogue.",
    ),
    # --- Rust ---
    ToolEntry(
        Layer.RUST,
        "linalg",
        "ndarray",
        "N-dimensional arrays; ecosystem hub for numeric Rust.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "linalg",
        "nalgebra",
        "Matrices, vectors, points, transforms, decompositions; simulation-friendly LA.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "linalg",
        "faer",
        "Dense linear algebra focused on performance and modern decomposition APIs.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "sparse",
        "sprs",
        "Sparse matrices (CSR/CSC); sparse LA orchestration.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "numbers",
        "num / num-bigint / num-rational / num-complex",
        "Checked and wrapping integers, big integers, rationals, complex types.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "numbers",
        "rug",
        "Arbitrary-precision integers, rationals, floats via GMP/MPFR/MPC.",
        "Closest Rust common choice to Rmpfr-style workflows.",
    ),
    ToolEntry(
        Layer.RUST,
        "numbers",
        "malachite",
        "Big integers/rationals with strong performance and algorithms library.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "optimization",
        "argmin",
        "Numerical optimization framework (quasi-Newton, LM, and many algorithms).",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "optimization",
        "good_lp",
        "Linear programming across multiple solvers (coin-or, HiGHS, etc.).",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "graphs",
        "petgraph",
        "Graph data structures, traversal, CSR graphs; Go/NetX-level flexibility in Rust.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "stats",
        "statrs",
        "Distributions, statistical helpers in Rust.",
        None,
    ),
    ToolEntry(
        Layer.RUST,
        "approx",
        "approx",
        "Approximate floating-point comparison traits used across the ecosystem.",
        None,
    ),
    # --- Go (gonum) ---
    ToolEntry(
        Layer.GO,
        "gonum_core",
        "gonum.org/v1/gonum/mat",
        "Dense matrices and vectors, Cholesky, eigen decomposition, solves.",
        None,
    ),
    ToolEntry(
        Layer.GO,
        "gonum_stats",
        "gonum.org/v1/gonum/stat",
        "Distributions, hypothesis tests, descriptive statistics.",
        None,
    ),
    ToolEntry(
        Layer.GO,
        "gonum_opt",
        "gonum.org/v1/gonum/optimize",
        "Local unconstrained minimization and gradient-based methods.",
        None,
    ),
    ToolEntry(
        Layer.GO,
        "gonum_graph",
        "gonum.org/v1/gonum/graph",
        "Graph interfaces, shortest paths, topology helpers.",
        None,
    ),
    ToolEntry(
        Layer.GO,
        "gonum_floats",
        "gonum.org/v1/gonum/floats",
        "Slice-level numeric utilities (sums, norms, distances).",
        None,
    ),
    ToolEntry(
        Layer.GO,
        "gonum_integrate",
        "gonum.org/v1/gonum/integrate",
        "Numerical quadrature helpers.",
        None,
    ),
    ToolEntry(
        Layer.GO,
        "stdlib_big",
        "math/big",
        "Arbitrary-precision integers (Int), rationals (Rat), and floats (Float).",
        "Core exact arithmetic for servers without external CAS.",
    ),
    # --- Lean 4 ---
    ToolEntry(
        Layer.LEAN,
        "platform",
        "Lean 4",
        "Theorem prover / functional language; kernel proof objects; metaprogramming (Elab).",
        None,
    ),
    ToolEntry(
        Layer.LEAN,
        "platform",
        "Lake + elan",
        "Build and toolchain management for Lean projects (dependencies, Mathlib pins).",
        None,
    ),
    ToolEntry(
        Layer.LEAN,
        "mathlib",
        "Mathlib4",
        "Community math library: analysis, algebra, topology, probability, combinatorics, …",
        "Default substrate for serious formalization.",
    ),
    ToolEntry(
        Layer.LEAN,
        "automation",
        "Aesop",
        "Automation for proof search; common in Mathlib-centric projects.",
        None,
    ),
    ToolEntry(
        Layer.LEAN,
        "stdlib_lean",
        "Std4 / batteries",
        "Extended standard library modules adjacent to core Lean.",
        "Naming shifts with Lean releases; verify current Std/Batteries split in docs.",
    ),
    ToolEntry(
        Layer.LEAN,
        "docs",
        "doc-gen4",
        "Reference documentation generation for Lean libraries.",
        None,
    ),
    # --- MathML & web semantics ---
    ToolEntry(
        Layer.MATHML,
        "markup_semantics",
        "Content vs Presentation MathML",
        "Content: semantic structure; Presentation: layout. Prefer content for interchange.",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "platform",
        "Browser MathML",
        "Native MathML in major browsers (incl. Chrome ~2023).",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "rendering",
        "MathJax",
        "LaTeX / AsciiMath / MathML in web docs; high-quality rendering.",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "rendering_fast",
        "KaTeX",
        "Faster, narrower than MathJax; good for many small formulas.",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "conversion",
        "LaTeXML",
        "LaTeX → XML/MathML for web-native foundations documents.",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "conversion",
        "mathml-to-latex / latex-to-mathml",
        "Bidirectional LaTeX ⟷ MathML for authoring vs web.",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "formal_semantics",
        "OpenMath",
        "Content dictionaries; richer semantics than Content MathML when needed.",
        None,
    ),
    ToolEntry(
        Layer.MATHML,
        "office",
        "OMML + latex2omml",
        "Office math markup for .docx reports.",
        None,
    ),
)


def tools_for_layer(layer: Layer) -> list[ToolEntry]:
    return [t for t in TOOLS if t.layer is layer]


def tools_for_subsystem(subsystem: str) -> list[ToolEntry]:
    return [t for t in TOOLS if t.subsystem == subsystem]


def all_subsystems() -> list[str]:
    seen: list[str] = []
    for t in TOOLS:
        if t.subsystem not in seen:
            seen.append(t.subsystem)
    return seen
