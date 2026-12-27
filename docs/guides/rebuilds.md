---
title: Why did Lean rebuild that?
description: What makes Lake build a file again, and how zan tells you the reason.
---
`lake build` doesn't check every file of your project again. It builds a file only when something that the file depends on has changed. Sometimes that is more files than you expect. This page says what counts as a change, and how to find the reason with zan.

## What makes Lake build a file again

Lake builds a file again when one of these has changed since the last build:

- The text of the file. Any change counts, even a comment or a blank line.
- A file that it imports. When an import is built again and comes out different, every file that imports it is built again too.
- The options in the lakefile, such as `maxRecDepth` under `[leanOptions]`. They apply to every file of your package, so all of them build again.
- The version of Lean in `lean-toolchain`. A new version builds the whole project and its libraries again.
- A library that the project uses, when `lake update` or `zan update` moves it to another commit. Its files change, and so do the files of yours that import them.

## An example

Here is a small library with four files. `Tour.Lemmas` imports `Tour.Basic`, and `Tour` imports both `Tour.Lemmas` and `Tour.Extra`:

```lean
-- Tour/Basic.lean
def double (n : Nat) : Nat := 2 * n

-- Tour/Lemmas.lean
import Tour.Basic

theorem double_add (a b : Nat) : double (a + b) = double a + double b := by
  unfold double; omega

-- Tour/Extra.lean
def greeting : String := "hello"

-- Tour.lean
import Tour.Lemmas
import Tour.Extra
```

After a first `lake build`, add a definition to `Tour/Basic.lean`:

```lean
def double (n : Nat) : Nat := 2 * n
def triple (n : Nat) : Nat := 3 * n
```

Lake builds the file that changed, then the two files that depend on it. `Tour.Extra` doesn't import `Tour.Basic`, so Lake leaves it alone:

```console
$ lake build
✔ [5/11] Built Tour.Basic (2.5s)
✔ [7/11] Built Tour.Lemmas (4.3s)
✔ [9/11] Built Tour (2.3s)
Build completed successfully (11 jobs).
```

Now add only a comment at the end of `Tour/Basic.lean`. The text changed, so Lake builds `Tour.Basic` again. But the result is the same as before, so the files that import it stay as they are:

```console
$ lake build
✔ [5/11] Built Tour.Basic (865ms)
Build completed successfully (11 jobs).
```

This is why one edit can build many files, or just one. A file deep in the imports, which many files depend on, can build a large part of the project again.

## See what `lake build` would do

`zan plan` shows what `lake build` would build, without running it. It builds nothing and uses no network. After the edit that added `triple`:

```console
$ zan plan
toolchain v4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), 4 modules
       1  build
       0  restore
       2  may build
       0  mismatch
       0  unknown
       1  up to date
The plan is exact.
build: Tour.Basic: its trace differs: ~/tour/Tour/Basic.lean: zan 6e4abaa3a67d920c, disk ab61d919f5ec3719
may build: Tour: if an import gets other artifacts: Tour.Lemmas
may build: Tour.Lemmas: if an import gets other artifacts: Tour.Basic
```

"build" means that Lake will build the file. "may build" means that Lake builds it only if an import comes out different, as with the comment above. "restore" means that Lake takes the built file from a download or from its cache. "up to date" means that Lake uses the file it has. When zan can decide for every file, it says `The plan is exact.` `zan plan` takes the same targets as `lake build`.

In a project with a program, such as the one that `zan new demo` makes, the plan also counts the compiled files of the program and the step that links them:

```console
$ zan plan
toolchain v4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), 3 modules
       0  build
       0  restore
       0  may build
       0  mismatch
       0  unknown
       3  up to date
objects: 3 (3 up to date)
links: 1 (1 up to date)
The plan is exact.
```

## Ask why one file builds

`zan why-rebuild` names the reason for one file. Give the name of the module, as you write it after `import`:

```console
$ zan why-rebuild Tour.Basic
Tour.Basic rebuilds because its source file changed (Tour/Basic.lean, modified 0 seconds ago)
  recorded: ab61d919f5ec3719
  current: 6e4abaa3a67d920c
```

When the reason is in an import, it follows the imports down to the file that changed:

```console
$ zan why-rebuild Tour
Tour may rebuild because an import may change:
  Tour.Lemmas may rebuild because an import may change:
    Tour.Basic rebuilds because its source file changed (Tour/Basic.lean, modified 0 seconds ago)
      recorded: ab61d919f5ec3719
      current: 6e4abaa3a67d920c
```

For a file that nothing changed, it says `Tour.Extra is up to date.` An option in the lakefile shows up like this, after someone added `maxRecDepth = 1000` under `[leanOptions]`:

```console
$ zan why-rebuild Tour.Extra
Tour.Extra rebuilds because the option maxRecDepth is new
  recorded: (not set)
  current: 1000
```

The option counts for every file, so `zan plan` then lists all four under "build". After a change of `lean-toolchain`, zan names the two versions of Lean:

```console
$ zan why-rebuild Tour.Basic
Tour.Basic rebuilds because the Lean version changed from 4.37.1 to 4.37.0
  recorded: Lean 4.37.1, commit 6be762c4573d467cf3159beda61a8e74cc269a36
  current: Lean 4.37.0, commit 8ace68f13a4e75a6379035dc8cb6366221ca8c1d
```

## When the Mathlib download isn't used

`zan cache get` downloads Mathlib already built, so that `lake build` doesn't build it on your machine. Each downloaded file matches one exact state of Mathlib: the text of the file, the files that it imports, and Mathlib's own `lean-toolchain` and `lake-manifest.json`. Lake builds a Mathlib file on your machine when:

- You changed a file under `.lake/packages/mathlib`. That file, and every Mathlib file that imports it, no longer matches the download.
- Your `lean-toolchain` names another version of Lean than Mathlib's. The download was built with Mathlib's version.
- Mathlib is at a commit that the server has no build for.

Here a project imports `Mathlib.Logic.Relation`, and someone added a comment to `Mathlib/Order/Defs/Prop.lean` inside `.lake/packages/mathlib`. `zan why-rebuild` follows the imports down to that file:

```console
$ zan why-rebuild Math
Math may rebuild because an import may change:
  Mathlib.Logic.Relation may rebuild because an import may change:
    Mathlib.Order.Defs.Prop rebuilds because its depHash differs, and the recorded trace has no inputs, only the depHash, so zan cannot name the input that changed
      recorded: 411e256bfe5f3286
      current: ba24d90960ab4ca8
```

The downloaded files keep only the final fingerprint, not the list of what went into it, so zan can tell that the fingerprint changed, but not which input changed it. Most of Mathlib imports this file, directly or through other files, so the download has nothing for those files either:

```console
$ zan cache get
Got the Mathlib cache for 990 of 9,211 modules in 1m 14s: 990 files up to date
warning: the cache server does not have 8,221 files. `lake build` builds these modules, or run `zan cache get` again later to try once more
```

`zan build` stops before Lake compiles the changed file, see [Build with `zan build`](/docs/guides/mathlib#build-with-zan-build). Put the file back as it was, and the next build takes the old result again instead of compiling it.

## Which versions of Lean

zan {{version}} knows how Lake decides in each release of Lean from v4.32.0 to v4.37.1, and in v4.38.0-rc2. It doesn't know the other release candidates. With another version, `zan plan` and `zan why-rebuild` tell you that they can't answer, and `lake build` works as always. Here is the same project on v4.38.0-rc1:

```console
$ zan why-rebuild Tour.Basic
zan does not know if Tour.Basic rebuilds: zan does not compute traces for Lake v4.38.0-rc1
```

## How it works

After Lake builds a file, it writes down what went into the build, in a file next to the result. For `Tour/Basic.lean` that is `.lake/build/lib/lean/Tour/Basic.trace`. It holds a fingerprint, a short number that mixes the text of the file, the version of Lean, the options, and the built results of the files that it imports. When Lake built the file on your computer, it also lists each of these inputs with its own fingerprint.

On the next `lake build`, Lake computes the fingerprint again and compares it with the one in the `.trace` file. If they are equal and the built files are there, Lake uses them. If not, it builds the file and writes a new `.trace` file. Because the fingerprint has the built results of the imports and not their text, a comment in an import builds only that import.

The Mathlib download has a `.trace` file for each built file too, but with the fingerprint only. A downloaded file fits when its fingerprint is the one that Lake computes for your copy of Mathlib. That is why `zan why-rebuild` can tell that a Mathlib file changed, but not which input changed.

zan reads the same files and computes the same fingerprints as Lake, without running Lake. Then `zan plan` compares them as Lake would, and `zan why-rebuild` compares the lists of inputs to name the first one that differs.

## Can you trust what zan says

When zan isn't sure, it says so. It puts the file under "may build" or "unknown", and says `The plan is not exact`. Lake then decides as always. `zan build` stops only for files that zan is sure Lake would compile.

We check zan against the real Lake on GitHub Actions. In [run 51340140998](https://github.com/tamnd/zan/actions/runs/51340140998), a project used Mathlib v4.37.1 from the download. For each of the 9,211 modules of Mathlib and the libraries it uses, zan computed the same fingerprint as the download. `zan plan` said that all 9,211 are up to date, and `lake build` then built none of them.

In [run 52123964006](https://github.com/tamnd/zan/actions/runs/52123964006), zan and the real `lake build` went through 12,480 scripts of random edits on Linux, macOS and Windows, with three versions of Lean. The edits were things like a new theorem, a new import, a deleted build file or a switch to another version of Lean. zan was never wrong about whether there was anything to build. In 772 scripts it said that it can't tell, often because the project was broken or a library wasn't checked out yet, and Lake decided as always. GitHub shows the run as failed, because our test reported three scripts by mistake. [Those three pass](https://github.com/tamnd/zan/actions/runs/52152745690) with the corrected test.

If you find a project where `zan plan` and `lake build` disagree, please [open an issue](https://github.com/tamnd/zan/issues) with the output of both.
