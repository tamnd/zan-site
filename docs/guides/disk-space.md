---
title: See and free disk space
nav: See and free disk space
description: zan cache dir, size, clean and prune, and zan gc, which remove toolchains and store data that no project uses.
status: planned v0.1
---
A Lean toolchain is about 3.5 GB (3.2 GiB) unpacked, and a Mathlib project adds several more gigabytes. These commands will show where the space goes and free it. None of them is available yet.

## What you can do today

The store is in `~/.cache/zan`, or in `ZAN_CACHE_DIR` if you set it. You can measure it with `du`:

```console
$ du -sh ~/.cache/zan
6.5G	/home/ada/.cache/zan
```

That store had two toolchains of 3.2 GiB and 3.4 GiB. `zan toolchain uninstall` removes a toolchain from the list, but its files stay in the store until `zan gc` exists. To free all the space now, remove the store. zan downloads the toolchains again when a project needs them:

```sh
rm -rf ~/.cache/zan
```

## The planned commands

| Command | What it will do |
| --- | --- |
| `zan cache dir` | Write the path of the store |
| `zan cache size` | Show the disk use of the store and of each project |
| `zan cache clean [PACKAGES]` | Remove cached artifacts, of some packages only if you name them |
| `zan cache prune [--ci]` | Remove data that no project uses. `--ci` keeps only what a CI cache needs |
| `zan gc [--dry-run] [--keep-days N]` | Remove toolchains and store objects that no project uses |

`zan gc` will not remove a toolchain that you mark with `zan toolchain keep`. It will never remove a toolchain of elan.

The options come from the command line of zan today, and they can change before the release. This page will show real output when the commands are on the main branch.
