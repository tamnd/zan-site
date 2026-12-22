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

This alone frees little space, because zan keeps a copy of the build results to make the next build fast. To get the space back, run `zan cache clean` as well. It also removes the versions of Lean, and zan downloads them again when you need them.

When you come back to the project, run `lake exe cache get` if it uses Mathlib, and then `lake build`.
