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

The last line should be `Build completed successfully`. You may see some warnings about copyright and file headers above it. They are style rules for Mathlib's own files, and you can ignore them.

## Open a project you have

In a project that already uses Mathlib, such as one you cloned from GitHub, run this before the first build:

```sh
lake exe cache get
lake build
```

The first command fetches Mathlib and the finished build. The download is about 460 MB.

## Update Mathlib

In the project folder:

```sh
lake update
lake exe cache get
```

`lake update` moves the project to the newest Mathlib that its `lakefile.toml` allows. It may also change the version of Lean, because each Mathlib needs a particular one. zan installs that version by itself.

## If Lake starts to build Mathlib

You will see many lines like `✔ [512/18451] Built Mathlib.Algebra.Group.Defs (3.1s)`. Press Ctrl+C, run `lake exe cache get`, and build again.

If that doesn't help, the version of Lean and the version of Mathlib may not match. Run `lake update` and then `lake exe cache get`.
