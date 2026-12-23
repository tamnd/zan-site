---
title: Move to a newer Mathlib
description: Move a project to the newest Mathlib and the version of Lean that it needs, with one command.
---
Each version of Mathlib needs one version of Lean. To move a project to a newer Mathlib, you have to change both, get the libraries that Mathlib uses, download the new finished build and check that your proofs still work. `zan upgrade` does all of this, and puts the old files back if a step fails.

## See what would change

This project uses Mathlib v4.36.0. In the project folder, run:

```console
$ zan upgrade --dry-run
Target: mathlib v4.37.1 (toolchain leanprover/lean4:v4.37.1, from leanprover/lean4:v4.36.0)
Updated requirement mathlib: rev "v4.36.0" → "v4.37.1"
Package           Old      New      Why
mathlib           fc4f59e  58f6e1a  inputRev is now "v4.37.1"
plausible         054b228  a8bf489  follows the manifest of mathlib
LeanSearchClient  4fb58e7  bb1df0f  follows the manifest of mathlib
importGraph       8370c64  f0ec96a  follows the manifest of mathlib
proofwidgets      2f0f352  b73b242  follows the manifest of mathlib
aesop             66ff77c  ca855b2  follows the manifest of mathlib
Qq                ff055a2  18f91fd  follows the manifest of mathlib
batteries         b4b25a3  1876942  follows the manifest of mathlib
Cli               50810f7  34f029c  follows the manifest of mathlib
would write lakefile.toml
would write lake-manifest.json
would write lean-toolchain
would run `lake build` with leanprover/lean4:v4.37.1
```

The first line gives the newest Mathlib release and the version of Lean that it needs. The table lists each library that changes. Mathlib chooses the versions of the libraries that it uses, so they move with it. `--dry-run` changes nothing.

## Upgrade

```console
$ zan upgrade
Target: mathlib v4.37.1 (toolchain leanprover/lean4:v4.37.1, from leanprover/lean4:v4.36.0)
Updated requirement mathlib: rev "v4.36.0" → "v4.37.1"
Updated lake-manifest.json (9 packages changed)
Updated lean-toolchain to leanprover/lean4:v4.37.1
Checked out 9 packages in 1390ms
```

zan changes the `rev` of Mathlib in `lakefile.toml`, writes `lake-manifest.json` and `lean-toolchain`, and checks out the new libraries. Then it prints the same table as `--dry-run`, downloads the finished build of the new Mathlib and runs `lake build` with the new version of Lean. The last lines are:

```
Build completed successfully (18451 jobs).
Upgraded mathlib to v4.37.1
```

If your proofs build, zan keeps the change. Commit `lakefile.toml`, `lake-manifest.json` and `lean-toolchain` together.

If a step fails, for example because a lemma that you use got a new name, zan puts the old files and the old libraries back and stops with [Z0402](/docs/errors/Z0402). Your project is as it was before. Fix the proofs on a branch with the new Mathlib, or wait for the next release.

When the project uses the newest Mathlib already, zan says so and changes nothing:

```console
$ zan upgrade --dry-run
Target: mathlib v4.37.1
mathlib asks for v4.37.1 already, so zan changed nothing
```

## Other options

| Command | What it does |
| --- | --- |
| `zan upgrade --to v4.37.0` | Move to this version of Mathlib, not the newest |
| `zan upgrade --no-build` | Change the files and skip the build |
| `zan upgrade batteries` | Move another library to its newest version for your Lean |

With a `lakefile.lean`, zan doesn't change the file. It shows you the lines to change instead.
