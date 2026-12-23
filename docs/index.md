---
title: What is zan?
description: A short introduction to Lean, Lake, Mathlib and zan, for people who are new to all four.
---
zan installs Lean and keeps it out of your way. One command sets up a project, and zan picks the right version of Lean each time you work on it.

If you have never used Lean, this page explains the words you will meet. If you know Lean already, go straight to [Install zan](/docs/installation) or [Coming from elan and Lake](/docs/guides/elan).

## The pieces

**Lean** is a programming language in which you can also write mathematical proofs. When a proof is wrong or has a gap, Lean tells you. Take the well-known sum of the first numbers:

$$
2 \sum_{i=0}^{n} i = n(n+1)
$$

In Lean, the statement and its proof look like this:

```lean
theorem two_mul_sum (n : ℕ) : 2 * ∑ i ∈ Finset.range (n + 1), i = n * (n + 1) := by
  induction n with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, mul_add, ih]; ring
```

**A toolchain** is one version of Lean with everything it needs to run. Lean has a new release about once a month, and each project says which one it uses.

**Lake** builds Lean projects. It comes with Lean, so you never install it yourself.

**Mathlib** is a large library of mathematics written in Lean by its community. The proof above uses it. Most mathematical projects do.

## What zan does

zan is the program that brings these together:

- It downloads the version of Lean that a project asks for.
- It runs that version when you type `lean` or `lake`.
- It creates new projects, with Mathlib if you want it.
- It downloads Mathlib already built, so you don't wait hours for your computer to do it.

zan doesn't change Lean or Lake, and your project stays an ordinary Lean project. Someone without zan can open it and build it.

## Where to go next

1. [Install zan](/docs/installation)
2. [Make your first project](/docs/first-steps)
3. [Use Mathlib](/docs/guides/mathlib)
