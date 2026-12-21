---
title: First steps
description: Install a toolchain, set it as the default, make a project and build it.
status: available
---
This page takes you from a new zan install to a built Lean project. You need zan and the proxy links from [Installation](/docs/installation). The examples ran on Linux with zan from the main branch. The home directory in the output is `/home/ada`.

## See the releases

`zan toolchain list` shows the installed toolchains and the newest releases:

```console
$ zan toolchain list
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

No toolchain is installed yet, so the list has only the "Available" line. zan has a catalogue of all Lean releases in its binary. It does not ask a server for this list.

## Install a toolchain

```console
$ zan toolchain install stable
Downloading leanprover/lean4:v4.37.1 (630.6 MiB)
Installed leanprover/lean4:v4.37.1 in 41.4s (3.2 GiB; 170.6 KiB shared)
```

`stable` is a channel. zan installs the newest stable release that it knows, here v4.37.1. zan checks the SHA-256 of the archive while it downloads, so a changed archive cannot get in. "Shared" is the size of the files that were already in the store. The first toolchain shares almost nothing.

## Set a default toolchain

The default toolchain applies when no project file names a toolchain:

```console
$ zan toolchain default stable
The default toolchain is stable (v4.37.1)
```

Ask zan which toolchain is active, and why:

```console
$ zan toolchain show
leanprover/lean4:v4.37.1 (installed)
  from channel stable
  the default toolchain in /home/ada/.config/zan/zan.toml
```

## Run Lean

The `lean` link runs Lean from the active toolchain:

```console
$ lean --version
Lean (version 4.37.1, x86_64-unknown-linux-gnu, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)
$ zan toolchain which lean
/home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/bin/lean
```

## Make and build a project

`zan new` is [planned](/docs/guides/new-project). Until it is available, use `lake new` through the `lake` link:

```console
$ lake new hello
$ cd hello
$ cat lean-toolchain
leanprover/lean4:v4.37.1
```

Lake wrote the toolchain of the default into `lean-toolchain`. In the project, that file decides the toolchain:

```console
$ zan toolchain show
leanprover/lean4:v4.37.1 (installed)
  from /home/ada/hello/lean-toolchain
```

Build the project. Lake does the build, as it does without zan:

```console
$ lake build
✔ [9/13] Built Main (686ms)
✔ [11/13] Built Hello.Basic:c.o (1.2s)
✔ [12/13] Built Main:c.o (125ms)
✔ [13/13] Built hello:exe (1.7s)
Build completed successfully (13 jobs).
```

The output above shows the last 5 lines.

## Next steps

- [Install and switch toolchains](/docs/guides/toolchains) shows the other names that zan accepts.
- [Pin a toolchain](/docs/guides/pin-a-toolchain) changes the toolchain of a project.
- [Fast lake env and lake setup-file](/docs/guides/fast-lake-env) tells you what the `lake` link does in addition to Lake.
