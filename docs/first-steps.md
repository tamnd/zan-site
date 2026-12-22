---
title: Your first project
description: Create a Lean project, run it, and write a first proof.
---
This page takes you from an empty folder to a running Lean program and a small proof. You need [zan](/docs/installation) and [Git](https://git-scm.com).

## Create it

```console
$ zan new hello
Downloading leanprover/lean4:v4.37.1 (630.6 MiB)
Installed leanprover/lean4:v4.37.1 in 1m 43s (3.2 GiB; 170.6 KiB shared)
Created project `hello` at ./hello
Toolchain leanprover/lean4:v4.37.1 (installed)
Ready: cd ./hello && lake build
```

The download happens only the first time. Lean takes about 3.5 GB on disk, and later projects use the same copy.

## Run it

```console
$ cd hello
$ lake build
Build completed successfully (13 jobs).
$ lake exe hello
Hello, world!
```

`lake build` checks and compiles the project. It prints a line for each file, and the last line tells you that all went well. `lake exe hello` runs the program.

## Look around

These are the files you will use:

| File | What it is for |
| --- | --- |
| `Main.lean` | The program. It starts here |
| `Hello/Basic.lean` | Your own code and proofs |
| `lakefile.toml` | The name of the project and the libraries it uses |
| `lean-toolchain` | The version of Lean for this project |

## Write a proof

Open `Hello/Basic.lean` and add this at the end:

```lean
theorem add_swap (a b : Nat) : a + b = b + a := by
  omega
```

It says that $a + b = b + a$ for all natural numbers. `omega` is a tactic, a small helper that finds this kind of proof for you.

Run `lake build` again. If there is no error, Lean has accepted the proof. Now change `b + a` to `b + b` and build once more. Lean refuses, because the statement is no longer true.

## Next

- [Set up VS Code](/docs/guides/vscode), so you see errors while you type.
- [Use Mathlib](/docs/guides/mathlib) for real mathematics.
- Learn the language with [Theorem Proving in Lean](https://lean-lang.org/theorem_proving_in_lean4/) or [Mathematics in Lean](https://leanprover-community.github.io/mathematics_in_lean/).
