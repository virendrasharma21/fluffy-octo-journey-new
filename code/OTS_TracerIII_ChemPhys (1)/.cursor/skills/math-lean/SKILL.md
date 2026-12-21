---
name: math-lean
description: Lean 4 + Mathlib for machine-checked proofs, structures, and tactics (simp, ring, linarith, omega, aesop). Use when the task is prove/verify/formalize, not merely compute. Default workflow—compute in Julia/Python/Wolfram, then prove in Lean. Pair with math-julia for Catlab vs Mathlib category theory.
---

# Lean 4 math stack (Archimedes lane 4)

## Route here when

- The success criterion is a **proof**, not a floating-point answer.
- Universal statements ( ∀ n … ) that testing cannot cover.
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

- Induction on ℕ or recursive data → Lean-first proof sketch.
- Boolean / finite exhaustion → `decide` / `Fintype` patterns when applicable.
- Heavy automation for “obvious” combinatorial steps → `aesop` (with Mathlib).

## Verification

- Proof objects are self-verifying at check time; cite **which axioms** Mathlib adds (`import` discipline).

## Multi-language

- **Category theory:** `math-julia` (Catlab for exploration) vs Mathlib.CategoryTheory for formal statements—keep formal statements Lean-native.
- **Numeric witness:** use external CAS for intuition; **never** confuse numeric evidence with proof unless formalized.
