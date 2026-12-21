---
title: Use zan with an existing Lake project
nav: Use zan with a Lake project
description: What changes when you run an existing Lake project, such as a Mathlib project, through zan.
status: available
---
You do not change your project to use zan. zan reads `lean-toolchain`, the lakefile and `lake-manifest.json`. It runs the Lake of your toolchain for all real work. This page tells you what is different.

## Check the toolchain

Go to the project and ask zan which toolchain it selects:

```console
$ cd hello
$ zan toolchain show
leanprover/lean4:v4.37.1 (installed)
  from /home/ada/hello/lean-toolchain
```

If the toolchain is not installed, the first `lean` or `lake` command installs it. If elan installed it, zan uses the copy of elan and does not download it again.

## Build as usual

Run `lake build`, `lake exe cache get`, `lake update` and the other Lake commands as before. The `lake` link starts the Lake of the active toolchain with the same arguments. Lake writes the same files in `.lake` as without zan.

For a Mathlib project, `lake exe cache get` works as before. It is a program in the Mathlib package, and it keeps its files in `~/.cache/mathlib`. A faster `zan cache get` for Mathlib is [planned for v0.1](/docs/guides/cache-get#the-mathlib-cache).

## What zan adds

### The Lake cache moves

zan sets `LAKE_CACHE_DIR` to `lake-v1` in its cache directory, unless you set the variable. With elan, Lake keeps this cache inside the toolchain directory. See [Caches](/docs/concepts/caches).

### lake env and lake setup-file can skip Lake

zan records their answers in `.lake/zan` and gives the recorded answer while the inputs stay the same. See [Fast lake env and lake setup-file](/docs/guides/fast-lake-env).

### A toolchain change restarts Lake once

When `lake update` changes `lean-toolchain`, Lake stops with exit code 4. zan installs the new toolchain, prints a note and runs the same Lake command again with the new toolchain. With elan, Lake restarts itself through elan, so the result is the same.

## Files that zan writes in a project

zan writes one directory in a project, `.lake/zan`:

```console
$ ls .lake/zan
env-v1.json
setup-file-v1
```

The `.gitignore` of a Lake project already ignores `.lake`. You can remove `.lake/zan` at any time. zan then runs Lake again and makes new records.

`zan toolchain pin` writes `lean-toolchain`. No other zan command changes a project file in this version.

## Go back to elan

Remove `~/.local/bin` from the start of `PATH`, or remove the links. The project needs no change. With elan, Lake keeps its cache in the toolchain directory again.
