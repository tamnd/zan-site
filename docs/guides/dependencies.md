---
title: Add a library
description: Add, update and remove the libraries that your project uses.
---
Your project can use Lean code that other people wrote. Lake calls such a library a package. Batteries is a common one: it has extra data structures, lemmas and tactics.

## Add a library

In the project folder, run:

```console
$ zan add batteries
Resolved batteries → leanprover-community/batteries@v4.37.0 (rev 1876942, same minor version)
note: batteries has no revision for leanprover/lean4:v4.37.1; using v4.37.0, which was made for v4.37.0
note: batteries v4.38.0-rc2 is newer but needs leanprover/lean4:v4.38.0-rc2 (you have v4.37.1)
info: proofs: no previous manifest, creating one from scratch
Added `batteries` to lakefile.toml
Updated lake-manifest.json (1 package added)
Checked out 1 package in 3620ms
```

zan picks the newest version of Batteries that works with your version of Lean. This project uses Lean v4.37.1, and Batteries has no version for it. So zan takes the one for v4.37.0, the same minor version, and says so in the first `note:` line. The second `note:` tells you that a newer Batteries exists for a newer Lean.

zan adds these lines to `lakefile.toml`:

```toml
[[require]]
name = "batteries"
scope = "leanprover-community"
rev = "v4.37.0"
```

It also writes the exact version in `lake-manifest.json` and downloads Batteries into `.lake/packages`. Put `import Batteries` at the top of a Lean file to use it, and run `lake build`.

## If no version fits your Lean

Mathlib, and the libraries that need Mathlib, must have a version for your exact version of Lean. If there is none, zan stops with [Z0404](/docs/errors/Z0404) and lists the versions that exist, each with the Lean that it needs. Move the project to one of these versions of Lean, then add the library again:

```sh
zan toolchain pin v4.37.0
zan add mathlib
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
batteries v4.37.0 (1876942), pinned by lakefile.toml:5 of proofs
  proofs (lakefile.toml:5) -> batteries "v4.37.0"
  proofs (lakefile.toml:10) -> aesop "v4.37.0" (lakefile.toml:7) -> batteries "v4.37.0"   (not used: the require of proofs wins)
```

The first line says which file chose the version: line 5 of your `lakefile.toml`. Each line below is one way from your project to Batteries. Aesop asks for Batteries too, but the `require` of your project comes first.

## Remove a library

```console
$ zan remove aesop
Removed `aesop` from lakefile.toml
Updated lake-manifest.json (1 package removed)
Checked out 1 package in 1128ms
Removed .lake/packages/aesop
```

If you changed files in `.lake/packages/aesop`, zan leaves that folder alone:

```
note: zan kept .lake/packages/aesop: it has changes that are not in a commit
note: delete it yourself when you do not need its changes
```

## See which libraries have newer versions

This project asks for Batteries v4.36.0, an older version:

```console
$ zan outdated
Package    Current             Compatible (v4.37.1)   Latest       Latest needs
batteries  v4.36.0  (b4b25a3)  v4.37.0 (for v4.37.0)  v4.38.0-rc2  leanprover/lean4:v4.38.0-rc2
```

`Current` is the version that the project uses now. `Compatible` is the newest version that works with your Lean, the one that `zan add` would pick. `Latest` is the newest version of all, and the last column gives the Lean that it needs. `none` means that no version fits, and `?` means that zan could not reach the server of the library. `zan outdated` asks the server of each library for its versions. It changes nothing.

Without the internet, run `zan outdated --offline`. zan then uses the versions that it saw the last time it asked, and says how old that list is. A `?` marks what it doesn't know, and a warning ([Z0101](/docs/errors/Z0101)) names those libraries.

## Update the libraries

To move Batteries to v4.37.0, change its line in `lakefile.toml` to `rev = "v4.37.0"`, then run:

```console
$ zan update
Package    Old      New      Why
batteries  b4b25a3  1876942  inputRev is now "v4.37.0"
wrote lake-manifest.json
```

`zan update` does what `lake update` does. It moves each library to the newest commit that `lakefile.toml` allows, and writes `lake-manifest.json`. The table shows each library that changed, with its old and new commit and the reason. Add `--dry-run` to see the table and change nothing.

When there is nothing to change, zan says so:

```console
$ zan update
Already up to date (1 package checked in 6155ms)
```

To update one library, give its name, for example `zan update batteries`. A name that the project doesn't use is an error:

```console
$ zan update foo
error[Z0303]: `foo` is not a dependency of this project
hint: Run `zan tree` to see the dependencies
```

`zan update --lake-compat` gives the same result, with the messages of `lake update` and no table. `lake update` also works as before.

Commit `lakefile.toml` and `lake-manifest.json` together. Your colleagues then run `zan sync` to get the same versions. See [Sync a project](/docs/guides/sync).

## A library that another library chooses

Here the project asks only for Aesop, and Aesop chooses the version of Batteries. Updating Batteries alone then changes nothing, and zan tells you why:

```console
$ zan update batteries
warning[Z0408]: batteries is pinned by aesop, not by your lakefile; updating it alone has no effect
  the manifest of aesop pins batteries at 1876942 (inputRev "v4.37.0")
hint: To override the pin, make it a direct dependency: `zan update batteries --promote`
Already up to date (2 packages checked in 1821ms)
```

To choose the version of Batteries yourself, add `--promote`:

```console
$ zan update batteries --promote
Added `batteries` to lakefile.toml
Updated lake-manifest.json (no package changed)
Checked out 2 packages in 181ms
```

zan adds a `require` for Batteries to `lakefile.toml`, at the version that Aesop asked for. From now on your lakefile decides, and you can change its `rev`.

## Projects with `lakefile.lean`

zan doesn't change a `lakefile.lean`. It shows you the line to add instead:

```console
$ zan add batteries
Resolved batteries → leanprover-community/batteries@v4.37.0 (rev 1876942, same minor version)
note: batteries has no revision for leanprover/lean4:v4.37.1; using v4.37.0, which was made for v4.37.0
note: batteries v4.38.0-rc2 is newer but needs leanprover/lean4:v4.38.0-rc2 (you have v4.37.1)
error[Z0302]: zan does not edit lakefile.lean. Add this to it:
  require "leanprover-community" / "batteries" @ git "v4.37.0"
hint: Then run `lake update batteries`
```

`zan remove` works the same way: it tells you the line to delete. `zan tree` and `zan why` work with both kinds of lakefile.
