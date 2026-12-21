---
title: Find problems with zan doctor
nav: zan doctor
description: zan doctor will check PATH, the proxies, the store and the network, and tell you how to fix each problem.
status: planned v0.1
---
`zan doctor` will look for problems in your setup and tell you how to fix them. It is not available yet.

## Checks you can do today

These commands find the most common problems by hand:

```console
$ command -v lean
/home/ada/.local/bin/lean
$ zan toolchain show
leanprover/lean4:v4.37.1 (installed)
  from /home/ada/hello/lean-toolchain
```

- If `command -v lean` shows `~/.elan/bin/lean`, the elan directory comes before zan on `PATH`. See [Installation](/docs/installation#put-the-directory-on-path).
- `zan toolchain show -v` shows each rule that zan checked to select the toolchain. See [Toolchain resolution](/docs/concepts/toolchain-resolution).

## The planned command

```console
$ zan doctor -h
Find problems in the environment and show how to fix them

Usage: zan doctor [OPTIONS]

Options:
      --deep     Do the slow checks too
      --network  Check that the network hosts are reachable
      --report   Write a block with no private data for a bug report
  -h, --help     Print help (see more with '--help')
```

After these lines, the help lists the global options.

The warning `Z0511` already exists for one of the checks: "Another toolchain manager comes before zan on PATH".

The options can change before the release. This page will show real output when the command is on the main branch.
