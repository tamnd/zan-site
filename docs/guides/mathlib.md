---
title: Use Mathlib
description: Start a project with Mathlib, or download Mathlib for a project you have.
---
Mathlib has thousands of files, and building them takes hours. You don't have to. The community publishes a finished build, and zan downloads it for you.

Keep about 7 GB of disk space free for each project that uses Mathlib.

## Start a new project

```sh
zan new --mathlib my-project
```

zan creates the project, fetches Mathlib and downloads the finished build. This can take several minutes, so it's a good time for a coffee.

Put this in `MyProject/Basic.lean`:

```lean
import Mathlib

example : Nat.Prime 37 := by norm_num
```

Then check it:

```sh
cd my-project
lake build
```

## Open a project you have

In a project that already uses Mathlib, such as one you cloned from GitHub, run this before the first build:

```console
$ zan cache get
Got the Mathlib cache for 9,235 modules in 8m 53s: downloaded 9,235 files (464.1 MiB), unpacked 9,235 files
$ lake build
```

`lake exe cache get`, which you will see in other guides, works too.

## Update Mathlib

In the project folder:

```sh
lake update
zan cache get
```

`lake update` moves the project to the newest Mathlib that its `lakefile.toml` allows. It may also change the version of Lean, because each Mathlib needs a particular one. zan installs that version by itself.

## If Lake starts to build Mathlib

You will see lines like `Building Mathlib.Algebra...` with a counter in the thousands. Press Ctrl+C, run `zan cache get`, and build again.

If that doesn't help, the version of Lean and the version of Mathlib may not match. Run `lake update` and then `zan cache get`.
