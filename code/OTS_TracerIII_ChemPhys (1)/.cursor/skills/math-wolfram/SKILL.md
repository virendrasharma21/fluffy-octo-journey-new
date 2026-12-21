---
name: math-wolfram
description: Wolfram Language / Mathematica for symbolic solve (Solve, DSolve, Reduce), integrals/sums/series, simplification with assumptions, special functions (MathematicalFunctionData), graphs (Graph, GraphData), Entity KB, RSolve, asymptotics, Compile/FunctionCompile. Use as primary for closed forms, identities, knowledge lookup, and independent verification of numeric pipelines.
---

# Wolfram math stack (Archimedes lane 2)

## Route here when

- Closed-form or symbolic manipulation is the deliverable.
- Verifying identities: `Simplify` / `FullSimplify` with `Assuming`.
- Curated math objects: `GraphData`, `FiniteGroupData`, `KnotData`, `PolyhedronData`.
- Knowledge-backed queries: `Entity` (functions, finance, geography, …).
- Recurrences: `FindSequenceFunction`, `RSolve`.
- Asymptotics: `AsymptoticSolve`, `AsymptoticIntegrate`.
- Fast interactive parameter exploration: `Manipulate`.
- Turning symbolic work into fast code: `Compile` / `FunctionCompile`.

## Core areas → WL builtins

| Area | Typical entry points |
|------|----------------------|
| Equations | `Solve`, `DSolve`, `Reduce` |
| Calculus | `Integrate`, `Sum`, `Series` |
| Simplify | `Simplify`, `FullSimplify`, `FunctionExpand` |
| Graphs | `Graph`, `GraphData`, graph predicates / metrics |
| Knowledge | `Entity`, `MathematicalFunctionData` |
| Group theory | `GroupTheory` |
| Exploration | `WolframAlpha`, `Manipulate`, `ResourceFunction` |

## Heuristic shortcuts

- "Closed form for …" → WL first.
- "Is this identity true?" → simplify under stated assumptions; state domain restrictions.
- Cross-check Julia/Python numeric output → re-derive or `N[…]` with controlled precision.

## Verification

- SymPy cross-check for algebra when WL unavailable.
- Numeric independent replicate in Julia or Python for definite integrals / IVPs when both symbolic and numeric paths exist.

## Multi-language

- **Symbolic oracle → HPC numerics:** export formula or codegen; evaluate in Julia.
- **Sequences:** WL finds generating function; implement recurrence in Rust/Go only after symbolically stable form is known.
