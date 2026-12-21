---
title: How the proxies work
description: How the lean, lake, leanc and leanchecker links find the right toolchain and start the real program.
status: available
---
A proxy is a link to the `zan` binary with the name of a Lean program. elan works in the same way. There is one binary and no wrapper scripts.

## The name decides

zan looks at the name that started it:

| Name | What zan does |
| --- | --- |
| `zan` | Runs the zan command line |
| `lake` | Runs Lake from the active toolchain, with the extras on this page |
| `elan` | Runs the [elan proxy](/docs/guides/elan#the-elan-proxy): `show`, `default`, `override`, `toolchain list`, `dump-state`, `toolchain gc --json` and `which` |
| any other name | Runs the program with that name from the active toolchain |

So `lean`, `leanc`, `leanchecker` and `leanmake` all work, and so does any program that a later toolchain adds. You only need a link with the name.

## What a proxy does

When you run `lean Foo.lean`, the proxy does these steps:

1. It finds the active toolchain with the [resolution rules](/docs/concepts/toolchain-resolution). A `+toolchain` first argument comes first. The proxy removes it from the arguments.
2. If the toolchain is a release that is not installed, it installs it and prints a note.
3. It sets the variables below.
4. It starts `bin/lean` of the toolchain with the other arguments. On Linux and macOS it replaces itself with the program, so the exit code and signals are the ones of the program. On Windows it starts the program and waits for it. The `lake` proxy always waits for Lake, because it must see [exit code 4](/docs/reference/exit-codes#proxies).

The program gets these variables:

| Variable | Value |
| --- | --- |
| `ZAN_TOOLCHAIN`, `ELAN_TOOLCHAIN` | The full name of the toolchain, for example `leanprover/lean4:v4.37.1` |
| `LEAN_RECURSION_COUNT` | One more than before |
| `ELAN_HOME` | The elan directory, if it exists |
| `PATH` | The directory of the proxies comes first |

A program that starts `lake` or `lean` again reaches the proxy, and the proxy selects the same toolchain from `ZAN_TOOLCHAIN`. You can see the values:

```console
$ lake env printenv LAKE_CACHE_DIR ZAN_TOOLCHAIN ELAN_TOOLCHAIN LEAN_RECURSION_COUNT
/home/ada/.cache/zan/lake-v1
leanprover/lean4:v4.37.1
leanprover/lean4:v4.37.1
1
```

If the toolchain does not have the program, the proxy runs the first program with that name on `PATH`, after the proxy directory. If proxies call each other 5 times, the proxy stops with error `Z0501`. This prevents a loop.

## The lake proxy

The `lake` proxy does more than the others:

- It sets `LAKE_CACHE_DIR` to `lake-v1` in the zan cache directory, unless you set it. An empty value stays empty and turns the Lake cache off.
- It sets `ELAN` to an empty value. When Lake changes `lean-toolchain`, it then stops with exit code 4. zan installs the new toolchain and runs the same command again, one time.
- It waits for Lake and does not replace itself, so that it can restart Lake. It passes `Ctrl-C` and other signals to Lake.
- On Linux and macOS it answers `lake --version`, `lake env` and `lake setup-file` from records when it can. See [Fast lake env and lake setup-file](/docs/guides/fast-lake-env).
- On Linux and macOS it starts the language server for `lake serve` itself, with `LAKE` set to the proxy. See [Editors](/docs/guides/vscode).

## The lean --server case

When an editor starts `lean --server` through the proxy, zan sets `LAKE` to the `lake` proxy next to the `lean` proxy, unless `LAKE` is set. The language server then runs `lake setup-file` through zan. [Editors](/docs/guides/vscode) tells you when this applies.

## Make the links

[Installation](/docs/installation#make-the-proxy-links) shows the commands. Use symbolic links on Linux and macOS. On Windows, use hard links and make them again after each build.
