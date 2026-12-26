---
title: Work on an existing project
description: Clone a Lean project and build it with zan.
---
zan works with any Lean project as it is. There is nothing to convert. If the project uses a Lean version older than 4.30, use `lake` as before: [most of zan's own commands need 4.30 or newer](/docs/guides/elan#good-to-know).

```sh
git clone https://github.com/someone/project
cd project
lake build
```

`lake` finds the right version of Lean and installs it if it's missing.

If the project uses Mathlib, run `zan sync` first. It gets the libraries at the versions in `lake-manifest.json` and downloads the finished build of Mathlib:

```sh
zan sync
lake build
```

To find out, look for the word `mathlib` in `lakefile.toml` or `lakefile.lean`.

## Working with others

Your colleagues don't need zan. The project files are the same with zan, elan and Lake, so everyone can use what they like. The same goes for CI: your present workflow keeps working.

## Turn a folder into a project

If you have a folder with some Lean files, make it a project with:

```sh
cd notes
zan init
```

zan adds the missing files and leaves yours alone.

`lake build` checks `Main.lean` and the files it imports. To have your other files checked too, move them into the new `Notes` folder, add a line such as `import Notes.Algebra` to `Notes.lean` for each one, and run `lake build Notes`.
