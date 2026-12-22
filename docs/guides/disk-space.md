---
title: Free disk space
description: See how much space Lean uses, and free it.
---
Lean is large. One version takes about 3.5 GB, and each project with Mathlib takes about 7 GB more.

## See what zan uses

```console
$ zan cache size
Store ~/.cache/zan        6.5 GiB on disk
  toolchains (2)            6.5 GiB
```

The list has a few more lines for smaller things.

## Remove a version of Lean

```console
$ zan toolchain list
$ zan toolchain uninstall v4.36.0
```

If a project needs that version later, zan installs it again.

## Remove everything zan downloaded

```sh
zan cache clean
```

This removes all versions of Lean that zan installed and all its downloads. Your projects are safe. zan downloads what it needs the next time you use it.

## Clean up a project

Each project keeps its libraries and build results in a folder named `.lake`. For a project you don't work on now, you can delete that folder:

```sh
rm -rf .lake
```

When you come back to the project, run `zan cache get` if it uses Mathlib, and then `lake build`.
