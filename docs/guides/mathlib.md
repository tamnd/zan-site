---
title: Use Mathlib
description: Start a project with Mathlib, or download Mathlib for a project you have.
---
Mathlib has thousands of files, and building them takes hours. You don't have to. The community publishes a finished build, and zan downloads it for you.

Keep about 7 GB of disk space free for each project that uses Mathlib.

## Start a new project

```sh
zan new --mathlib mathdemo
```

zan creates the project, gets Mathlib and the libraries that it uses, and downloads the finished build, about 460 MB. This can take several minutes. The last line says what to do next:

```
Ready: cd ./mathdemo && lake build
```

Put this in `Mathdemo/Basic.lean`:

```lean
import Mathlib

example : Nat.Prime 37 := by norm_num
```

Then check it:

```sh
cd mathdemo
lake build
```

The last line should be `Build completed successfully`. You may see some warnings about copyright and file headers above it. They are style rules for Mathlib's own files, and you can ignore them.

If the download of the finished build fails, zan keeps the project and stops with an error. Run `zan cache get` in the project before `lake build`. Otherwise Lake builds all of Mathlib itself, which takes hours.

To make the project now and download the build later, add `--no-artifacts`:

```sh
zan new --mathlib --no-artifacts mathdemo
```

## Open a project you have

In a project that already uses Mathlib, such as one you cloned from GitHub, run this before the first build:

```sh
zan sync
lake build
```

`zan sync` installs the version of Lean of the project, gets Mathlib and the other libraries at the commits in `lake-manifest.json`, and downloads the finished build. `zan cache get` downloads only the build, and `lake exe cache get` works too.

## Update Mathlib

In the project folder:

```sh
zan upgrade
```

zan moves the project to the newest Mathlib and the version of Lean that it needs, downloads the finished build and runs `lake build`. If something fails, zan puts the old files back. See [Move to a newer Mathlib](/docs/guides/upgrade).

## If Lake starts to build Mathlib

You will see many lines like `✔ [512/18451] Built Mathlib.Algebra.Group.Defs (3.1s)`. Press Ctrl+C, run `zan cache get`, and build again.

If that doesn't help, the version of Lean and the version of Mathlib may not match. Run `zan update` and then `zan cache get`.
