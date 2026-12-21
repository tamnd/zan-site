---
title: Editors
nav: Editors (VS Code)
description: Use zan with VS Code and the Lean 4 extension. How lake serve and lake setup-file reach zan, and what we measured.
status: available
---
The Lean 4 extension for VS Code starts Lean through the `lean` and `lake` programs that it finds on `PATH`. If the zan links come first on `PATH`, the extension uses zan.

## Set up VS Code

1. Do the steps in [Installation](/docs/installation), and make sure that `command -v lake` prints the zan link.
2. Start VS Code from a terminal with that `PATH`, for example with `code .` in the project. On macOS, VS Code started from the Dock may read `PATH` from your login shell. Put the `export` line in the file that your login shell reads.
3. Open the project folder. Run the command **Lean 4: Troubleshooting: Show Setup Information** and check the paths of `lake` and `lean`.

The extension puts `~/.elan/bin` at the start of `PATH` if that directory is not on `PATH` already. So if elan is installed, keep `~/.elan/bin` on your `PATH`, after the zan directory. The extension then does not change the order.

## What happens when you open a file

In a Lake project, the extension runs `lake serve`. That command goes to the zan `lake` proxy. On Linux and macOS, zan starts the language server, `lean --server`, itself. It gives the server the same arguments and variables as Lake would, except one: `LAKE` is the zan `lake` proxy. The proxy also sets `LAKE_CACHE_DIR`, so Lake uses the zan cache in the editor too.

zan gets the variables from `lake env`. The first time, it runs Lake to load the workspace, and keeps the variables in `.lake/zan/env-v1.json`. The next `lake serve` does not start Lake while the inputs stay the same. The record uses the same key as [`lake env`](/docs/guides/fast-lake-env#lake-env).

Each time the server opens a file, a worker runs `lake setup-file`. Because `LAKE` is the proxy, this call reaches zan, and zan can [answer it from a record](/docs/guides/fast-lake-env#lake-setup-file).

On Windows, the proxy runs the real `lake serve`.

## What we measured

We opened files with a scripted editor session in the `hello` project from [First steps](/docs/first-steps), on a 4-core Linux server with Lean 4.37.1. The script runs `lake serve`, opens `Main.lean` and then `Hello/Basic.lean`, and waits for the diagnostics of each file. The times are from the open to the answer, in seconds. We ran the toolchain's own `lake` and the zan proxy in turn, five times each, after zan had made its records:

| Round | `Main.lean`, Lake | `Main.lean`, zan | `Hello/Basic.lean`, Lake | `Hello/Basic.lean`, zan |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.54 | 0.34 | 0.47 | 0.37 |
| 2 | 0.62 | 0.30 | 0.77 | 0.36 |
| 3 | 0.90 | 0.30 | 0.51 | 0.37 |
| 4 | 0.50 | 0.32 | 0.54 | 0.32 |
| 5 | 0.52 | 0.33 | 0.61 | 0.28 |

The first session through zan, which made the records, took 0.49 s and 0.46 s. After it, the project had the `lake serve` record and one `lake setup-file` record for each file:

```console
$ ls .lake/zan .lake/zan/setup-file-v1
.lake/zan:
env-v1.json
setup-file-v1

.lake/zan/setup-file-v1:
376d832e1f158137170a87ddd854ad779e511c9425f730a18aa5d82da4f2b44e
fda83b302808211cfb478de36d378f075ac845f8c5940a6e8b5a56041d6fd6dc
```

The `hello` project is small. In a project with a chain of 30 modules, the [zan pull request](https://github.com/tamnd/zan/pull/29) measured 0.76 to 1.21 s for each open with Lake, and 0.25 to 0.30 s with zan.

## When zan runs the real lake serve

zan runs the real `lake serve` in these cases:

- The command has options other than `lake serve` or `lake serve -- <args>`.
- The project has no `lakefile.lean` or `lakefile.toml`.
- The configuration contains the text `ServerArgs`. zan does not read `moreGlobalServerArgs`, so Lake must start the server.
- `LAKE_SANDBOX` is set.
- `lake env` fails, for example because the lakefile has an error. You then see the messages of `lake serve`, as without zan.

If Lake writes warnings while it loads the workspace, zan passes them on and does not record. Lake then runs at each start, so that you see the warnings each time.

## A single file

Outside a Lake project, for a single `.lean` file, the extension starts `lean --server`. The `lean` proxy then sets `LAKE` to the zan `lake` proxy, unless `LAKE` is set, and the `setup-file` record works there too.

## Commands that call elan

The extension also runs `elan` directly. It reads the installed toolchains with `elan dump-state` and finds unused toolchains with `elan toolchain gc --json`. If you make the [elan link](/docs/guides/elan#the-elan-proxy), zan answers these calls with the toolchains of zan and elan. Without the link, the calls go to the real elan if it is installed.

The proxy does not run the other elan commands, such as `elan toolchain install` or `elan self update`. If the extension runs one of them, it gets an error.

## Other editors

Emacs and Neovim modes for Lean also start `lake serve` or `lean --server` from `PATH`. The same rules apply. We have not tested them yet.
