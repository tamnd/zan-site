---
title: Add a library
description: Add, update and remove the libraries that your project uses.
---
Your project can use Lean code that other people wrote. Lake calls such a library a package. Batteries is a common one: it has extra data structures, lemmas and tactics.

## Add a library

In the project folder, run:

```console
$ zan add batteries
Resolved batteries → leanprover-community/batteries@v4.37.0 (rev 1876942, toolchain matches)
note: batteries v4.38.0-rc2 is newer but needs leanprover/lean4:v4.38.0-rc2 (you have v4.37.0)
info: proofs: no previous manifest, creating one from scratch
info: toolchain not updated; already up-to-date
Added `batteries` to lakefile.toml
Updated lake-manifest.json (1 package added)
Checked out 1 package in 175ms
```

zan picks the newest version of Batteries that works with your version of Lean. It adds these lines to `lakefile.toml`:

```toml
[[require]]
name = "batteries"
scope = "leanprover-community"
rev = "v4.37.0"
```

It also writes the exact version in `lake-manifest.json` and downloads Batteries into `.lake/packages`. Put `import Batteries` at the top of a Lean file to use it, and run `lake build`.

The `note:` line tells you that a newer Batteries exists for a newer Lean.

## If no version fits your Lean

A library makes a version for each release of Lean, and sometimes it has none for yours yet:

```console
$ zan add batteries
error[Z0404]: batteries has no revision for leanprover/lean4:v4.37.1
  v4.37.0-rc1 needs leanprover/lean4:v4.37.0-rc1
  v4.37.0-rc2 needs leanprover/lean4:v4.37.0-rc2
  v4.37.0 needs leanprover/lean4:v4.37.0
  v4.38.0-rc1 needs leanprover/lean4:v4.38.0-rc1
  v4.38.0-rc2 needs leanprover/lean4:v4.38.0-rc2
```

Move the project to a version of Lean from the list, then add the library again:

```sh
zan toolchain pin v4.37.0
zan add batteries
```

You can also ask for one version with `--rev`, for example `zan add batteries --rev v4.37.0`. zan then doesn't check that it fits your Lean.

## See what your project uses

Here the project also uses Aesop, a library that uses Batteries itself:

```console
$ zan add aesop
$ zan tree
proofs
  batteries v4.37.0 (1876942)
  aesop v4.37.0 (ca855b2)
    batteries v4.37.0 (1876942)
```

Each line is a library, its version and the start of its commit. A library that is indented one step more is one that the library above it uses. Add `--toolchains` to see the version of Lean that each one asks for.

## Find out why a library is there

```console
$ zan why batteries
batteries v4.37.0 (1876942), pinned by proofs's lakefile.toml:5
  proofs (lakefile.toml:5) -> batteries "v4.37.0"
  proofs (lakefile.toml:10) -> aesop "v4.37.0" (lakefile.toml:7) -> batteries "v4.37.0"   (not used: proofs's require wins)
```

The first line says which file chose the version: line 5 of your `lakefile.toml`. Each line below is one way from your project to Batteries. Aesop asks for Batteries too, but the `require` of your project comes first.

## Remove a library

```console
$ zan remove aesop
Removed `aesop` from lakefile.toml
Updated lake-manifest.json (1 package removed)
Checked out 1 package in 21ms
Removed .lake/packages/aesop
```

If you changed files in `.lake/packages/aesop`, zan leaves that folder alone:

```
note: zan kept .lake/packages/aesop: it has changes that are not in a commit
note: delete it yourself when you do not need its changes
```

## Update the libraries

```console
$ zan update --lake-compat
info: toolchain not updated; already up-to-date
the manifest is up to date
```

This does what `lake update` does. It moves each library to the newest version that `lakefile.toml` allows, and writes `lake-manifest.json` and `lean-toolchain`. Here nothing changed, because `rev = "v4.37.0"` asks for that one version. Change the line to get another one.

If you changed files in a library, zan moves its folder to `.lake/zan/kept` and warns with [Z0311](/docs/errors/Z0311).

In zan 0.0.8, `zan update` works only with `--lake-compat`:

```console
$ zan update
error[Z0309]: this version of `zan update` needs `--lake-compat`: zan has no resolver of its own yet
hint: Run `zan update --lake-compat`, which chooses as `lake update` does
```

`lake update` also works as before.

## Projects with `lakefile.lean`

zan doesn't change a `lakefile.lean`. It shows you the line to add instead:

```console
$ zan add batteries
Resolved batteries → leanprover-community/batteries@v4.37.0 (rev 1876942, toolchain matches)
note: batteries v4.38.0-rc2 is newer but needs leanprover/lean4:v4.38.0-rc2 (you have v4.37.0)
error[Z0302]: zan does not edit lakefile.lean. Add this to it:
  require "leanprover-community" / "batteries" @ git "v4.37.0"
hint: Then run `lake update batteries`
```

`zan remove` works the same way: it tells you the line to delete. `zan tree` and `zan why` work with both kinds of lakefile.
