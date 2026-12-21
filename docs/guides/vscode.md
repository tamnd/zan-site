---
title: Editors
nav: Editors (VS Code)
description: Use zan with VS Code and the Lean 4 extension. What works today, and the limits.
status: available
---
The Lean 4 extension for VS Code starts Lean through the `lean` and `lake` programs that it finds on `PATH`. If the zan links come first on `PATH`, the extension uses zan.

## Set up VS Code

1. Do the steps in [Installation](/docs/installation), and make sure that `command -v lake` prints the zan link.
2. Start VS Code from a terminal with that `PATH`, for example with `code .` in the project. On macOS, VS Code started from the Dock may read `PATH` from your login shell. Put the `export` line in the file that your login shell reads.
3. Open the project folder. Run the command **Lean 4: Troubleshooting: Show Setup Information** and check the paths of `lake` and `lean`.

The extension puts `~/.elan/bin` at the start of `PATH` if that directory is not on `PATH` already. So if elan is installed, keep `~/.elan/bin` on your `PATH`, after the zan directory. The extension then does not change the order.

## What happens when you open a file

In a Lake project, the extension runs `lake serve`. That command goes to the zan `lake` proxy, which selects the toolchain and starts Lake. From there, Lake starts the language server and the workers.

The proxy also sets `LAKE_CACHE_DIR`, so Lake uses the zan cache in the editor too.

## The setup-file record in the editor

Each time the server opens a file, a worker runs `lake setup-file`. zan can [answer this call from a record](/docs/guides/fast-lake-env#lake-setup-file), but only if the call reaches the zan proxy.

> [!WARNING]
> With `lake serve`, the call does not reach zan today. Lake gives the server the path of the toolchain's own `lake` in the `LAKE` variable, so the workers run Lake directly. In a Lake project, the editor does not get the faster `setup-file` yet.

We checked this with a scripted editor session in the `hello` project. Through `lake serve`, zan wrote no setup-file record. Through `lean --server` started by the `lean` proxy, zan wrote one record. A fix so that the workers under `lake serve` reach zan is in progress.

Outside a Lake project, for a single `.lean` file, the extension starts `lean --server`. The `lean` proxy then sets `LAKE` to the zan `lake` proxy, and the record works.

## Commands that call elan

The extension also runs `elan` directly. It reads the installed toolchains with `elan dump-state` and finds unused toolchains with `elan toolchain gc --json`. If you make the [elan link](/docs/guides/elan#the-elan-proxy), zan answers these calls with the toolchains of zan and elan. Without the link, the calls go to the real elan if it is installed.

The proxy does not run the other elan commands, such as `elan toolchain install` or `elan self update`. If the extension runs one of them, it gets an error.

## Other editors

Emacs and Neovim modes for Lean also start `lake serve` or `lean --server` from `PATH`. The same rules apply. We have not tested them yet.
