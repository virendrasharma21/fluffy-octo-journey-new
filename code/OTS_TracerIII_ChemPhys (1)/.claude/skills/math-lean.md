# Lean 4 math stack (Archimedes lane 4)

## Route here when

- The success criterion is a **proof**, not a floating-point answer.
- Universal statements (forall n ...) that testing cannot cover.
- Building a consistent library of definitions and theorems.
- Logical / type-theoretic structure dominates (induction, subsingleton reasoning, dependent types).

## Core elements

| Element | Role |
|---------|------|
| Mathlib | Unified formal math library |
| Lean core | DTT, inductive types, propositions-as-types |
| Tactics | `simp`, `ring`, `linarith`, `omega`, `norm_num`, `decide`, `aesop` |
| Lake | Builds and dependency pinning |
| `#eval` / `#reduce` | Compute inside Lean for sanity checks |
| `Conv`, `calc` | Targeted rewrites, readable equational proofs |
| `deriving` | Boilerplate for decidable equality, order, hashing |

## Operating principle

Lean **certifies** claims discovered elsewhere. Typical pipeline:

1. Find candidate (Julia / Python / Wolfram).
2. State the precise proposition in Lean.
3. Discharge with tactics + Mathlib lemmas.

## Heuristic shortcuts

- Induction on N or recursive data -> Lean-first proof sketch.
- Boolean / finite exhaustion -> `decide` / `Fintype` patterns when applicable.
- Heavy automation for "obvious" combinatorial steps -> `aesop` (with Mathlib).

## Verification

- Proof objects are self-verifying at check time; cite **which axioms** Mathlib adds (`import` discipline).

## Multi-language

- **Category theory:** Julia Catlab for exploration vs Mathlib.CategoryTheory for formal statements.
- **Numeric witness:** use external CAS for intuition; **never** confuse numeric evidence with proof unless formalized.