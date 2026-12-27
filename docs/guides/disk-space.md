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

## Remove what no project uses

`zan gc` removes the versions of Lean and the Mathlib downloads that none of your projects use. First run it with `--dry-run`, which only shows what it would remove:

```console
$ zan gc --dry-run
No toolchain to remove.
Keeping:
  leanprover/lean4:v4.37.1  unused for 0 days (< 30)
  leanprover/lean4:v4.37.0  used by hello, leanfile, proofs
No other store data to remove.
```

No project uses v4.37.1 here, but zan keeps a version of Lean for 30 days after its last use. To remove it now, give `--keep-days 0`:

```console
$ zan gc --keep-days 0
Removed leanprover/lean4:v4.37.1
Removed 1 toolchain, 13,286 objects, 1 tree and 1 temporary entry, freed 2.9 GiB in 21.6s
```

`--keep-days 0` frees the most space. Give a number of days to keep more, for example `zan gc --keep-days 7`.

zan knows a project after you make it with `zan new`, or run `lake`, `lean`, `zan add` or `zan cache get` in it. `zan gc` never removes:

- the version of Lean of the project you are in
- the version of Lean in the `lean-toolchain` file of a project that zan knows
- your default version, your overrides and the version in `ZAN_TOOLCHAIN`
- the versions of Lean that elan installed
- files that zan downloaded in the last hour, and it tells you when to run `zan gc` again
- your projects and their `.lake` folders

If the folder of a project is gone, for example because it is on a disk that is not connected, zan keeps its version of Lean for `--keep-days` days. `zan gc -v` names these projects.

zan also keeps a copy of the build results of your projects, which Lake calls its cache. `zan gc` shows its size, but doesn't remove it, because zan cannot tell which project uses it.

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

## Share Mathlib between projects

Two projects with the same Mathlib can share its build files on the disk. Each project after the first then takes much less than 7 GB.

### Linux with XFS or btrfs

There is nothing to set up. When zan's files and your project are on the same XFS or btrfs disk, `zan cache get` lets the projects share the files. It is faster too: from the third project on, the files are there in a few seconds.

The projects stay independent. If something changes a file in one project, the others keep theirs.

To see which file system you have, run `df -T ~` and look at the `Type` column. Fedora uses btrfs by default. Ubuntu uses ext4.

If you want a full copy in each project, use `zan cache get --link-mode copy`, or set `ZAN_LINK_MODE=copy`.

`zan cache size` can't see what is shared, so it counts these files in full.

### Linux with ext4

Here zan can link the files into each project. This is off by default, because linked files are not independent: if a program changes one, it changes in every project. Lake doesn't do that. To turn it on, run:

```sh
export ZAN_LINK_MODE=hardlink
zan cache get
```

Put the `export` line in your shell profile so that `lake exe cache get`, `zan sync` and `zan new --mathlib` do the same. The files of zan and the project must be on the same disk.

To give a project its own copies again, run this in the project. It works offline:

```sh
zan cache get --link-mode copy
```

### macOS

Set `ZAN_LINK_MODE=clone`. The projects then share the files and stay independent, as with btrfs. It is off by default because it takes longer the second time that you use the same Mathlib. From the third project on, it is faster.

On Windows, each project has its own copy.

`zan gc` removes the shared files when no project has used them for a while.
