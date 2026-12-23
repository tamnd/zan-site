---
title: Sync a project
description: Get the exact libraries that a project names, and check them in CI.
---
`lakefile.toml` says which libraries your project asks for. `lake-manifest.json` records the exact commit of each one. Commit both files, so that everyone who clones the project gets the same code.

## After a clone or a pull

```console
$ zan sync
Synced 1 package with lake-manifest.json: checked out 1 package
```

`zan sync` makes the project match `lake-manifest.json`. It installs the version of Lean of the project, puts each library in `.lake/packages` at its commit, and downloads the finished build of Mathlib if the project uses it. When all of this is in place already, it says `it was in place already`.

If you changed files in a library in `.lake/packages`, zan leaves that library where it is and warns with [Z0311](/docs/errors/Z0311).

## After you edit `lakefile.toml`

Here someone changed the version of Batteries in `lakefile.toml` from v4.37.0 to v4.36.0. `zan lock --check` finds that the manifest no longer matches:

```console
$ zan lock --check
error[Z0308]: lake-manifest.json pins batteries at 1876942 from v4.37.0, but lakefile.toml asks for v4.36.0
hint: Run `zan lock` to move batteries to v4.36.0
hint: Run `zan update batteries --dry-run` to see each pin that changes
lake-manifest.json does not match lakefile.toml: 1 difference
```

It uses no network and changes nothing. `zan lock` writes the new commit into the manifest:

```console
$ zan lock
Package    Old      New      Why
batteries  1876942  b4b25a3  inputRev is now "v4.36.0"
wrote lake-manifest.json. zan checked out nothing: Lake checks out the new pins at the next `lake build`
```

`zan lock` changes only what the lakefile now asks for, and keeps every other commit. That is the difference from [`zan update`](/docs/guides/dependencies#update-the-libraries), which moves each library to its newest commit. If the new commits need another version of Lean, `zan lock` stops and tells you which `zan update` command to run.

You can also skip `zan lock` and run `zan sync`. It writes the manifest in the same way, then checks out the libraries:

```console
$ zan sync
Package    Old      New      Why
batteries  1876942  b4b25a3  inputRev is now "v4.36.0"
Synced 1 package with lake-manifest.json: wrote lake-manifest.json, checked out 1 package
```

A `require` that you add by hand works the same way. zan reports it as `lake-manifest.json has no entry for aesop, which lakefile.toml requires`, and `zan lock` adds it.

## In CI

With `--locked`, `zan sync` doesn't write the manifest. It stops with exit code 1 when the manifest doesn't match the lakefile:

```console
$ zan sync --locked
error[Z0308]: lake-manifest.json pins batteries at 1876942 from v4.37.0, but lakefile.toml asks for v4.36.0
hint: Run `zan lock` to move batteries to v4.36.0
hint: Run `zan update batteries --dry-run` to see each pin that changes
error[Z0308]: lake-manifest.json does not match lakefile.toml, and --locked does not allow zan sync to change it
hint: Run `zan sync` without --locked to write the new pins and check them out
```

A pull request that changes `lakefile.toml` and forgets `lake-manifest.json` fails the check. Add it before the build:

```yaml
      - uses: tamnd/setup-zan@v1
      - run: zan sync --locked
      - run: lake build
```

A library in `.lake/packages` that is at another commit goes back to the commit of the manifest. If it has changes or commits of yours, zan leaves it alone and stops with the same error.

`--locked` works with every zan command, and `ZAN_LOCKED=1` does the same. Set it once for the whole job, and no zan command in it can change `lake-manifest.json` or `lean-toolchain`:

```yaml
    env:
      ZAN_LOCKED: 1
```

`zan add`, `remove`, `update`, `upgrade` and `lock` then stop before they use the network:

```console
$ zan add batteries
error[Z0308]: `zan add` changes the lakefile and the manifest, and `--locked` does not allow a change
hint: Run `zan add` without `--locked` and `ZAN_LOCKED`
```

`zan toolchain pin`, `zan new` and `zan init` stop only if they would change one of the two files. `lake` doesn't read `ZAN_LOCKED`, so a `lake update` that you run still writes the manifest.

`--frozen` and `ZAN_FROZEN=1` hold the same two files. With them, `zan sync` doesn't compare the manifest with the lakefile at all. It checks out the commits that the manifest names, as they are.

## Work without the internet

`zan sync --check` tells you if this computer has all that the project needs. It uses no network and changes nothing:

```console
$ zan sync --check
note: zan did not check the build of algebra and batteries: `lake build` can need the network for a cloud release of one of them
This machine has what zan sync --offline needs: the toolchain and 1 pinned commit
```

Add `--hashes` to also check that no file of the libraries in `.lake/packages`, and no file of the finished build of Mathlib, has changed. A changed file is error [Z0319](/docs/errors/Z0319):

```console
$ zan sync --check --hashes
note: zan did not check the build of algebra and batteries: `lake build` can need the network for a cloud release of one of them
zan hashed the files of 1 clone and the build files of 0 modules
This machine has what zan sync --offline needs: the toolchain and 1 pinned commit
```

When something is missing, it says what, with exit code 1:

```console
$ zan sync --check
error[Z0101]: the toolchain leanprover/lean4:v4.37.1 is not installed
hint: Run `zan toolchain install leanprover/lean4:v4.37.1`
note: zan did not check the build of algebra and batteries: `lake build` can need the network for a cloud release of one of them
zan sync --offline cannot finish: 1 part is missing on this machine
```

In a fresh clone of a project that uses Mathlib, the libraries are not in `.lake/packages` yet, so zan can't check the finished build of Mathlib:

```console
$ zan sync --check
error[Z0101]: zan cannot check the Mathlib archives, because mathlib, plausible, LeanSearchClient, importGraph, proofwidgets, aesop, Qq, batteries and Cli are not at their pin
hint: Run `zan sync --offline --no-artifacts`, then check again
note: zan did not check the build of mathdemo, mathlib, plausible, LeanSearchClient, importGraph, proofwidgets, aesop, Qq, batteries and Cli: `lake build` can need the network for a cloud release of one of them
zan sync --offline cannot finish: 1 part is missing on this machine
```

If this computer has their commits, `zan sync --offline --no-artifacts` puts the libraries in place without the network. Then `zan sync --check` can check the rest.

Run `zan sync` once while you are online. After that, `zan sync --offline` works without the network.
