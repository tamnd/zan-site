---
title: Make a new project
nav: zan new and zan init
description: zan new and zan init will make a Lean project from a template, with Mathlib if you ask for it.
status: planned v0.1
---
`zan new` will make a new Lean project, and `zan init` will make a project in an existing directory. Neither is available yet. Use `lake new` through the `lake` proxy, as shown in [First steps](/docs/first-steps#make-and-build-a-project).

## The planned commands

```console
$ zan new -h
Create a new project

Usage: zan new [OPTIONS] <PATH>

Arguments:
  <PATH>  The directory of the new project

Options:
      --template <TEMPLATE>  The project template [possible values: std, lib, exe, math, math-lax]
      --mathlib[=<REV>]      Add Mathlib as a dependency, at this revision if one is given
      --lean                 Write `lakefile.lean` and not `lakefile.toml`
  -h, --help                 Print help (see more with '--help')
```

After these lines, the help lists the global options.

The templates are the templates of `lake new`. The plan for a new Mathlib project: when the Mathlib files are already in the store, the project must be ready in less than 1 second and use less than 50 MB of new disk. That goal is for v0.2.

The options can change before the release. This page will show real output when the commands are on the main branch.
