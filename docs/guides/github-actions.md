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

The `setup-zan` step installs zan and the version of Lean that your project asks for. If the project uses Mathlib, it downloads the finished build of the Mathlib modules that your project imports. It also keeps the build of your own files, so the next run only builds what changed.

## How long a run takes

We built a small Mathlib project 5 times for each kind of run on `ubuntu-latest`, with setup-zan v1.3.2 and zan 0.0.13, and with lean-action v1.8.0. The table gives the median time of the whole job:

| Run | setup-zan | setup-zan, `mathlib-cache: all` | lean-action v1.8.0 |
|---|---|---|---|
| Cold: no cache | 31 s | 45 s | 125 s |
| Warm: the same commit again | 32 s | 74 s | 76 s |
| A new commit | 33 s | 68 s | 111 s |

By default setup-zan gets only the Mathlib modules that the project imports, here 2,131 of 9,211. lean-action gets all of them, and so does setup-zan with `mathlib-cache: all`. With the default, lean-action took 4 times as long on a cold run, 2.3 times on a warm run and 3.3 times on a new commit. With `all`, a warm run takes about as long as with lean-action, because most of the time goes into unpacking Mathlib on the disk of the runner. The setup-zan cache holds about 0.2 MiB, the build of the project. The lean-action cache holds all of `.lake`, about 2.1 GiB. [The method and every run](https://github.com/tamnd/setup-zan/blob/main/docs/speed.md).

If a later step imports a Mathlib module that no file of your project imports, Lake builds that module from source. Then set `mathlib-cache: all`:

```yaml
      - uses: tamnd/setup-zan@v1
        with:
          mathlib-cache: all
```

## Run tests

If your project has tests, add a line for them after the build:

```yaml
      - run: lake build
      - run: lake test
```

If you list more test drivers in `zan.toml`, run `zan test` in place of `lake test`. See [Build, test and watch](/docs/guides/build-and-test#more-than-one-test-driver).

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
