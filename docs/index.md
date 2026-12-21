---
title: Introduction
nav: Introduction
description: What zan is, what works on the main branch today, and where to start.
---
zan is a toolchain manager and package manager for Lean 4. It is written in Rust. It replaces elan, and later it will replace the command line of Lake. zan works with the files that a Lean project has today: `lean-toolchain`, `lakefile.lean` or `lakefile.toml`, and `lake-manifest.json`. You do not change your project to use it.

> [!IMPORTANT]
> zan is in early development. The features on these pages are on the main branch, and you must build zan from source to get them. The latest release, v0.0.2, does not have them. Each page tells you if its content is available on main or planned.

## What works today

A build of the main branch can do these things:

- Install, list and remove Lean toolchains. See [Install and switch toolchains](/docs/guides/toolchains).
- Select the toolchain for a directory with the same rules as elan. See [Toolchain resolution](/docs/concepts/toolchain-resolution).
- Write `lean-toolchain` for a project and set a default toolchain. See [Pin a toolchain](/docs/guides/pin-a-toolchain).
- Run `lean`, `lake`, `leanc` and `leanchecker` from the correct toolchain through small links to the `zan` binary. See [How the proxies work](/docs/guides/proxies).
- Answer `lake env` and `lake setup-file` from a record when nothing changed. In a small project, `lake env` went from 217 ms to 11 ms. See [Fast lake env and lake setup-file](/docs/guides/fast-lake-env).
- Use the toolchains that elan installed, without a copy, and answer the `elan` commands that the VS Code extension runs. See [Use zan next to elan](/docs/guides/elan).
- Download the build outputs of dependencies from a Lake cache service with `zan cache get --lake`. See [zan cache get](/docs/guides/cache-get).

## What comes next

The 0.1 release adds `zan cache get` for Mathlib, commands to see and free disk space, `zan new`, `zan doctor`, `zan self update` and installers. The guides for these features are in the sidebar and are marked "planned". The [roadmap](/roadmap) has the full plan.

## Where to start

1. [Install zan from source](/docs/installation).
2. Follow [First steps](/docs/first-steps) to install a toolchain and build a project.
3. If you have a Lake project, read [Use zan with an existing Lake project](/docs/guides/existing-project).

## Get help

If something does not work, [open an issue](https://github.com/tamnd/zan/issues). Each zan error has a code, for example `Z0501`. The [error codes](/docs/errors/) page lists them all.
