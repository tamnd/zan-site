---
title: Install and switch toolchains
nav: Install and switch toolchains
description: Toolchain names, zan toolchain install, list and uninstall, and how to use a different toolchain for one command or one shell.
status: available
---
## Toolchain names

zan accepts the same toolchain names as elan. These names all work with `zan toolchain install`:

| Name | Meaning |
| --- | --- |
| `stable` | The newest stable release in the catalogue |
| `beta` | The newest release candidate |
| `nightly` | The newest nightly build |
| `v4.37.1` or `4.37.1` | A release of `leanprover/lean4` |
| `leanprover/lean4:v4.37.1` | The full name. `lean-toolchain` files use this form |
| `nightly-2026-12-20` | A nightly build of `leanprover/lean4-nightly` |

zan shows the full name in its output, for example `leanprover/lean4:v4.37.1`.

## Install

```console
$ zan toolchain install stable
Downloading leanprover/lean4:v4.37.1 (630.6 MiB)
Installed leanprover/lean4:v4.37.1 in 41.4s (3.2 GiB; 170.6 KiB shared)
$ zan toolchain install stable
leanprover/lean4:v4.37.1 is already installed
```

You can give more than one name. If two processes install the same toolchain at the same time, the second one waits for the first.

zan knows the releases that are in its catalogue. The catalogue is part of the binary, and it lists every `lean4` release and the nightly builds of the last 120 days. A name that is not in the catalogue gives an error:

```console
$ zan toolchain install foo
error[Z0501]: `leanprover/lean4:foo` is not a known release
  cause: this zan knows the releases of `leanprover/lean4` and the nightly builds of the last 120 days
hint: Run `zan toolchain list` to see the newest releases. A newer zan knows newer releases
```

zan installs only archives whose SHA-256 is in the catalogue. GitHub publishes no SHA-256 for releases before v4.20.0, so zan does not install those releases. If elan installed one of them, zan can still use it.

## List

```console
$ zan toolchain list
  leanprover/lean4:v4.38.0-rc2    3.4 GiB
  leanprover/lean4:v4.37.1        3.2 GiB
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

The list shows the newest toolchain first. If elan installed toolchains, zan shows them too, with `(elan)`:

```console
$ zan toolchain list
  leanprover/lean4:v4.37.1    3.2 GiB
  leanprover/lean4:v4.36.0             (elan)
  leanprover/lean4:v4.35.0             (elan)
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

The sizes are the unpacked sizes. Two toolchains share the files that are the same, so they use less disk together than the sum. See [The store](/docs/concepts/store).

## Uninstall

```console
$ zan toolchain uninstall beta
Removed leanprover/lean4:v4.38.0-rc2
```

zan does not remove a toolchain that elan installed. It tells you the elan command:

```console
$ zan toolchain uninstall leanprover/lean4:v4.36.0
error[Z0501]: zan did not install `leanprover/lean4:v4.36.0`
  cause: elan installed this toolchain, and zan does not remove the toolchains of elan
hint: Run `elan toolchain uninstall leanprover/lean4:v4.36.0`
```

> [!NOTE]
> `uninstall` removes the toolchain directory, but the files stay in the store. In a test, the store was 9.7 GB after we removed two of three toolchains. `zan gc` will remove the files that no toolchain uses. It is [planned for v0.1](/docs/guides/disk-space).

## Use another toolchain for one command

Put `+` and a toolchain name first. This works with `zan` and with each proxy:

```console
$ zan +beta toolchain show
leanprover/lean4:v4.38.0-rc2 (installed)
  from channel beta
  set by the +toolchain argument
$ lean +beta --version
Lean (version 4.38.0-rc2, x86_64-unknown-linux-gnu, commit f0762daa887268d43a6198ba4c4eed7f8e3ad59b, Release)
```

`zan --toolchain beta` does the same as `zan +beta`. A proxy installs a release that is not installed yet, and prints a note when it does.

## Use another toolchain in a shell

Set `ZAN_TOOLCHAIN`. zan also reads `ELAN_TOOLCHAIN`, so scripts written for elan keep working:

```console
$ ZAN_TOOLCHAIN=beta zan toolchain show
leanprover/lean4:v4.38.0-rc2 (installed)
  from channel beta
  set by ZAN_TOOLCHAIN in the environment
```

The variable comes before the project files. [Toolchain resolution](/docs/concepts/toolchain-resolution) gives the full order.

## Find a program

`zan toolchain which` prints the path of a program in the active toolchain. It installs the toolchain first if it is not installed:

```console
$ zan toolchain which lean
/home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/bin/lean
```
