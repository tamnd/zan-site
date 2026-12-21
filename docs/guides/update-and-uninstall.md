---
title: Update and remove zan
nav: Update and remove zan
description: Installers, zan self update and zan self uninstall.
status: planned v0.1
---
The 0.1 release will come with installers and with commands that update and remove zan. None of them is available yet.

## Today

You build zan from source. [Installation](/docs/installation) shows how to [update](/docs/installation#update-zan) and how to [remove](/docs/installation#remove-zan) a source build.

## The plan for v0.1

- An install script for Linux and macOS, and one for Windows. They will download a release archive and check its SHA-256.
- `zan self update` will replace the binary with a new release. `--version` will select a release, and `--dry-run` will show what it would do.
- `zan self uninstall` will remove zan and its proxy links. `--purge` will also remove the store. The goal is that no file stays behind.
- `zan self install` will make the proxy links. `--as-elan` will take over the `elan` name, after zan moves the state of elan.

The options come from the command line of zan today, and they can change before the release. This page will show the real commands when they are on the main branch.
