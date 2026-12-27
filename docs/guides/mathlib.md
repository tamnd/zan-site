---
title: Use Mathlib
description: Start a project with Mathlib, or download Mathlib for a project you have.
---
Mathlib has thousands of files, and building them takes hours. You don't have to. The community publishes a finished build, and zan downloads it for you.

Keep about 8 GB of disk space free for each project that uses Mathlib.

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

## Build with `zan build`

`zan build` runs `lake build`, but first it checks that Lake won't compile Mathlib, or a library that Mathlib uses, when that code should come from the download:

```sh
zan build
```

On Linux and macOS, `lake build` makes the same check, so you can keep typing what you're used to.

When the download covers Mathlib, you see Lake's usual output. Here someone added a comment to `Mathlib/Order/Defs/Prop.lean` inside `.lake/packages/mathlib`. The download no longer matches that file, so Lake would compile it. zan stops before Lake starts:

```console
$ zan build
error[Z0201]: Refusing to compile 1 module of `mathlib` that should come from the cache
  Lake can also compile up to 1 more modules of `mathlib` that import them
  cause: Mathlib.Order.Defs.Prop compiles because its depHash differs, and the recorded trace has no inputs, only the depHash, so zan cannot name the input that changed
hint: Run `zan build --allow-build=mathlib` to compile them
hint: Add `allow-build = ["mathlib"]` to ~/math/zan.toml to allow this in each build, or set `ZAN_BUILD_GATE=0` to turn the build gate off
```

When the download is missing, `zan cache get` fixes this. Here the change is your own, so put the file back, or let Lake compile it this once:

```console
$ zan build --allow-build=mathlib
warning[Z0211]: Lake compiles 1 module of `mathlib` that should come from the cache, because `--allow-build` allows it
warning: mathlib: repository has local changes:
  ~/math/.lake/packages/mathlib
✔ [311/317] Built Mathlib.Order.Defs.Prop (9.7s)
```

With `lake build`, write `ZAN_ALLOW_BUILD=mathlib lake build`.

To allow it in every build, see [`allow-build`](/docs/reference/settings#allow-build). `zan build` checks only projects that use Mathlib. In other projects it just runs `lake build`.

`zan test`, `zan lint`, `zan check` and `zan watch` check the build in the same way. See [Build, test and watch](/docs/guides/build-and-test).

On Windows, zan checks Mathlib too. When it can't tell for some files of a library, it warns with `zan cannot check this build on Windows` and then runs Lake, so watch for the lines below.

## If Lake starts to build Mathlib

You will see many lines like `✔ [512/18451] Built Mathlib.Algebra.Group.Defs (3.1s)`. Press Ctrl+C, run `zan cache get`, and build again. `zan build` stops before this happens, unless it warned that it cannot check the build. On Linux and macOS, so does `lake build`.

If that doesn't help, the version of Lean and the version of Mathlib may not match. Run `zan update` and then `zan cache get`.
