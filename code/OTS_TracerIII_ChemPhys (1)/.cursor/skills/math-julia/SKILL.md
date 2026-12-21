---
name: math-julia
description: Julia numerics and algebra for ODEs/PDEs (DifferentialEquations.jl), optimization (JuMP, Convex), distributions (Turing, Distributions), graphs (Graphs), OSCAR/Catlab, spectral methods (ApproxFun), intervals. Use when problems are numerical dynamical systems, constrained optimization, research algebra, or Julia-native unicode math. Compose with math-wolfram for verification and math-lean for formal proofs.
---

# Julia math stack (Archimedes lane 1)

## Route here when

- Differential equations (ODE/SDE/DDE/DAE), stiff systems, or large-scale simulation.
- Constrained optimization: LP/MIP/conic/nonlinear modeling.
- Disciplined convex programs (prefer Convex.jl over JuMP when purely convex).
- Probabilistic models (Turing.jl + Distributions.jl).
- Fast typed graphs (Graphs.jl) or research algebra (Oscar, AbstractAlgebra, Nemo, Hecke).
- Category-theoretic composition (Catlab.jl).
- Guaranteed bounds (IntervalArithmetic.jl), spectral PDE/ODE (ApproxFun.jl), sensitivity (TaylorSeries.jl), QMC (QuasiMonteCarlo.jl).

## Core packages (execute with real imports / environments)

| Area | Packages |
|------|----------|
| LA | `LinearAlgebra` stdlib |
| DiffEq | `DifferentialEquations.jl` |
| Opt | `JuMP.jl`, `Convex.jl` |
| Symbolic→num | `Symbolics.jl`, `ModelingToolkit.jl` |
| AD | `Zygote.jl`, `Flux.jl` |
| Stats/Bayes | `Distributions.jl`, `Turing.jl` |
| Graphs | `Graphs.jl` |
| Algebra / NT | `Oscar.jl`, `AbstractAlgebra.jl`, `Nemo.jl`, `Hecke.jl` |
| CT | `Catlab.jl` |
| Combinatorics / primes | `Combinatorics.jl`, `Primes.jl` |
| Rigorous / series / spectral / QMC | `IntervalArithmetic.jl`, `TaylorSeries.jl`, `ApproxFun.jl`, `QuasiMonteCarlo.jl` |
| Exploration | `Pluto.jl` |

## Heuristic shortcuts

- `dy/dt = …` → `DifferentialEquations.jl` first.
- "minimize subject to" → `JuMP.jl`; if convex-only → `Convex.jl`.
- Custom numeric towers / multiple dispatch → Julia default.
- Derive equations symbolically then simulate → `Symbolics` + `ModelingToolkit`.

## Verification

- Closed-form or special-function check → Wolfram or SymPy (see `math-wolfram`, `math-python`).
- Machine-checked statement → `math-lean` after you have a candidate.

## Multi-language

- **Symbolic → numerical:** Wolfram derives; Julia integrates at scale.
- **Compute → prove:** Julia finds candidate; Lean proves (see `math-lean`).
