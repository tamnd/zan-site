---
title: Install zan
description: Install zan on Linux, macOS or Windows.
---
You need [Git](https://git-scm.com) and about 5 GB of free disk space for zan and one version of Lean.

## Linux and macOS

```sh
curl -LsSf https://zan.tamnd.com/install.sh | sh
```

The installer puts `zan`, `lean` and `lake` in `~/.local/bin`. On a computer without elan, it also adds `elan`, which VS Code uses. If you have elan, see [Coming from elan and Lake](/docs/guides/elan).

## Windows

In PowerShell:

```ps1
powershell -ExecutionPolicy ByPass -c "irm https://zan.tamnd.com/install.ps1 | iex"
```

Keep your projects in a folder with a short path. Lean and Lake fail on paths over 260 characters, and the Windows setting `LongPathsEnabled` doesn't change that. `zan doctor` warns you when a project's path is too long.

To install one version of zan, put the version in the link, for example `https://zan.tamnd.com/{{version}}/install.sh` or `https://zan.tamnd.com/{{version}}/install.ps1`.

## Check that it works

Open a new terminal and run:

```console
$ zan --version
zan {{version}}
```

If something looks different, see [Fix a problem](/docs/guides/troubleshooting).

You don't have to install Lean yourself. zan downloads the right version when a project needs it. Next, [make your first project](/docs/first-steps).

## Other ways to install

**Homebrew**, on macOS and Linux:

```sh
brew install tamnd/tap/zan
```

**Scoop**, on Windows:

```ps1
scoop bucket add tamnd https://github.com/tamnd/scoop-bucket
scoop install tamnd/zan
```

**Cargo**, if you have Rust 1.98 or newer. This builds zan on your computer, which takes a few minutes. The second command adds `lean` and `lake`:

```sh
cargo install zan --locked
zan self install
```

**Docker**. This opens a terminal in the current folder, with zan ready. The `zan` volume keeps Lean for the next time:

```sh
docker run --rm -it -v "$PWD:/work" -v zan:/zan ghcr.io/tamnd/zan
```

You can also download zan from the [releases page](https://github.com/tamnd/zan/releases).
