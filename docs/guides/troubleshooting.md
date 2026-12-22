---
title: Fix a problem
description: Let zan check your setup, and find answers to common problems.
---
Start here:

```sh
zan doctor
```

It checks your setup and prints one line for each check. When something is wrong, the line below it starts with `fix:` and tells you what to do.

## `lean` or `lake` is not found

Your terminal doesn't know where zan is. Open a new terminal first. If that doesn't help, check the `PATH` step on the [install page](/docs/installation).

## The wrong version of Lean runs

```sh
zan toolchain show
```

This tells you which version is in use and which file decided it. If zan is right but `lean --version` says something else, another program provides `lean`. See [Which one runs?](/docs/guides/elan#which-one-runs)

## Lake builds all of Mathlib

Stop it with Ctrl+C and run `lake exe cache get`. See [Use Mathlib](/docs/guides/mathlib#if-lake-starts-to-build-mathlib).

## `unknown module prefix 'Mathlib'`

The project doesn't have Mathlib yet, or you are in the wrong folder. Go to the folder with `lean-toolchain` and run `lake update`. If `lakefile.toml` doesn't mention Mathlib, [start a project that does](/docs/guides/mathlib).

## A download fails

Run the command again. If it still fails, check that zan can reach each server that it downloads from:

```sh
zan doctor --network
```

You get one line for each server, for example `releases.lean-lang.org answers (toolchains, 120 ms)`. A server that doesn't answer gets an error code that you can look up.

If you are behind a company proxy with its own certificate, tell zan where the certificate file is:

```sh
export ZAN_CA_BUNDLE=/path/to/certificate.pem
```

## `Library not loaded: @rpath/libLake_shared.dylib` on macOS

With zan 0.0.4 and older, `lake` sometimes stops with this message after zan installs a version of Lean. [Update zan](/docs/guides/update-and-uninstall#update), then run the command again. The first time you run `lake` or `lean` with zan 0.0.5 or later, it also repairs a version of Lean that an older zan installed.

If you can't update yet, run the command again. The next run usually works.

## The disk is full

See [Free disk space](/docs/guides/disk-space).

## An error has a code

Errors from zan have a code such as `Z0501`. Ask zan about it, or look it up in the [list of codes](/docs/errors/):

```sh
zan help Z0501
```

## Ask for help

Run `zan doctor --report`. It prints a summary of your setup without your name, your folders or any passwords. Paste it into a [new issue](https://github.com/tamnd/zan/issues) and describe what happened.

For questions about Lean itself, the [Lean Zulip chat](https://leanprover.zulipchat.com) is friendly to beginners.
