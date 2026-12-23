---
title: Choose a Lean version
description: Install, switch and remove versions of Lean.
---
Each project has a file named `lean-toolchain` with the version of Lean it uses. zan reads it, and installs that version if you don't have it. Most of the time there is nothing for you to do.

## See what you have

```console
$ zan toolchain list
  leanprover/lean4:v4.37.1    3.2 GiB
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

In a project, this shows the version in use and where the choice comes from:

```console
$ zan toolchain show
leanprover/lean4:v4.37.1 (installed)
  from /home/ada/hello/lean-toolchain
```

## Change the version of a project

```console
$ zan toolchain pin beta
Pinned beta (v4.38.0-rc2) in /home/ada/hello/lean-toolchain
```

If the project uses Mathlib, change Mathlib instead, with [`zan upgrade`](/docs/guides/upgrade). Mathlib decides which Lean it needs.

## Set a version for everything else

Outside a project, zan uses your default:

```console
$ zan toolchain default stable
The default toolchain is stable (v4.37.1)
```

## Try a version once

Put a plus sign and a version after `lean` or `lake`:

```sh
lean +beta --version
```

## Install or remove a version

```console
$ zan toolchain install stable
Downloading leanprover/lean4:v4.37.1 (630.6 MiB)
Installed leanprover/lean4:v4.37.1 in 41.4s (3.2 GiB; 170.6 KiB shared)
$ zan toolchain uninstall beta
Removed leanprover/lean4:v4.38.0-rc2
```

## Names you can use

| Name | Meaning |
| --- | --- |
| `stable` | The newest finished release. Use this if you are not sure |
| `beta` | The next release, for testing |
| `nightly` | Last night's build of Lean |
| `v4.37.1` | One exact release |
| `nightly-2026-12-20` | The build of one day |

The long form `leanprover/lean4:v4.37.1` means the same as `v4.37.1`.
