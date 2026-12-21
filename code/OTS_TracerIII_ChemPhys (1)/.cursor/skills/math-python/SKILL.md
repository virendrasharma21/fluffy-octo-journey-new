---
name: math-python
description: Python as math glue—numpy/scipy/scipy.linalg, SymPy, mpmath, jax, networkx, cvxpy, SageMath, pydantic/polars/orjson for typed data and fast IO. Use for ML/autodiff, embedding in Python systems, quick symbolic checks, convex modeling in Python, graphs prototyping, arbitrary precision (mpmath), and bridging to Tracer-style stacks.
---

# Python math stack (Archimedes lane 3)

## Route here when

- Output must plug into Python services, ML training, or Tracer III–style boundaries (pydantic, orjson).
- JAX autodiff/JIT/GPU for differentiable programs.
- Rapid graph prototyping: NetworkX before Rust/Julia hardening.
- Convex optimization in Python: CVXPy.
- Arbitrary-precision numerics: mpmath.
- Heavyweight open CAS: SageMath (GAP/Singular/PARI/Maxima bridges).
- Quick symbolic pass without Mathematica: SymPy.

## Core packages

| Area | Packages |
|------|----------|
| Arrays / base LA | `numpy` |
| Sci computing | `scipy`, `scipy.linalg` |
| Symbolic | `sympy` |
| AD / accelerate | `jax` (also consider PyTorch if training-centric) |
| Precision | `mpmath` |
| Graphs | `networkx` |
| Convex | `cvxpy` |
| Open CAS umbrella | `sage` / SageMath |
| Typed models | `pydantic` |
| Columnar math data | `polars` |
| Fast JSON | `orjson` |

## Heuristic shortcuts

- GPU-bound arbitrary Python AD → JAX.
- 100+ digit floats / specials → mpmath.
- "Stay in repo stack" → align with `tracer_iii` deps where relevant (pydantic, orjson).

## Verification

- WL for hard symbolic integrals or `FullSimplify`-class checks.
- Independent numeric: SciPy vs Julia DiffEq for IVPs when both available.

## Multi-language

- **Prototype → production:** Python then Rust (`math-rust`) via PyO3.
- **Compute → prove:** numeric/symbolic candidate in Python; formalize in Lean (`math-lean`).
