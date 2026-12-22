---
title: Check your project on GitHub
description: Build a Lean project with GitHub Actions each time you push.
---
GitHub can build your project each time you push, and show a red cross when a proof breaks. The service is called GitHub Actions, and it is free for public projects.

## Set it up

In your project, make a file named `.github/workflows/ci.yml` with this content:

```yaml
name: CI
on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: tamnd/setup-zan@v1
      - run: lake build
```

Commit the file and push it. Then open the Actions tab of your project on GitHub to watch the build.

The `setup-zan` step installs zan and the version of Lean that your project asks for. If the project uses Mathlib, it downloads the finished build of Mathlib too. It also keeps the build of your own files, so the next run only builds what changed.

## Run tests

If your project has tests, add a line for them after the build:

```yaml
      - run: lake build
      - run: lake test
```

## If the project is in a subfolder

Tell both steps where it is:

```yaml
      - uses: tamnd/setup-zan@v1
        with:
          working-directory: my-project
      - run: lake build
        working-directory: my-project
```

## Try another version of Lean

This builds with the version you name, whatever the `lean-toolchain` file says:

```yaml
      - uses: tamnd/setup-zan@v1
        with:
          toolchain: leanprover/lean4:v4.37.1
```

This is for projects without Mathlib. Each version of Mathlib works with one version of Lean only.

The [setup-zan page](https://github.com/tamnd/setup-zan#inputs) lists the other options.
