---
title: Keep the libraries in your repository
description: Copy the source of your libraries into the project, so that a build never needs their repositories.
---
A project normally has only the addresses of its libraries, and Lean downloads them. That fails when a repository moves, disappears or can't be reached. `zan vendor` copies the source of each library into the folder `vendor` of your project, and builds from there.

## Copy the libraries

Run this in the project, and commit the folder:

```console
$ zan vendor
The build uses 9 packages in vendor: copied 9
note: Git ignores `.lake`, so run `zan vendor` once in each new clone of the project
$ git add vendor
$ git commit -m "Copy the libraries into vendor"
```

`zan vendor libs` uses the folder `libs` instead. zan remembers it.

Your lakefile and `lake-manifest.json` stay the same. `zan build`, `lake build` and VS Code all build from the copies now, and `zan cache get` still gets the finished build of Mathlib.

## In a new clone

The switch to the copies is a file in `.lake`, and Git usually ignores that folder. So after a `git clone`, run this once. It uses no network:

```sh
zan vendor --offline
```

If you forget it, the build uses the repositories as before, and `zan sync` reminds you.

## Update a library

Update it as usual, then copy the new version:

```sh
zan update mathlib
zan vendor
```

zan replaces only the copies whose version changed. Until you run `zan vendor`, the build uses the old copy and zan warns you.

## Change a library

You can edit a copy, and the next build uses your change. `zan vendor` never overwrites it: if an update would replace a copy that you edited, zan stops and tells you.

To find such edits, for example in CI, run:

```sh
zan vendor --check
```

It fails if a copy is missing, is another version than in `lake-manifest.json`, or has an edit.

## Go back

Remove the folder and the file that turns it on:

```sh
rm -r vendor .lake/package-overrides.json
```

The next build downloads the libraries again.

## Good to know

- `vendor` has no version of Lean and no finished builds. To take a whole project to [a computer with no network](/docs/guides/offline), use `zan pack`.
- A library can have a `.gitignore` that hides some of its own files. If `zan vendor --check` fails in a new clone, go back to the project where you ran `zan vendor` and add them there with `git add -f`.
- zan can't copy a library that keeps files in Git LFS.
