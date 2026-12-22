---
title: Install zan
description: Install zan on Linux, macOS or Windows.
---
zan is young, and there is no ready-made download of the version in this guide yet. For now you build it yourself. That takes three commands and about 6 minutes.

You need [Rust](https://rustup.rs) 1.98 or newer and about 5 GB of free disk space for zan and one version of Lean.

## Linux and macOS

Build zan:

```sh
cargo install --git https://github.com/tamnd/zan zan --locked --root ~/.local
```

Add the `lean` and `lake` commands. They are links to zan:

```sh
cd ~/.local/bin
for tool in lean lake leanc leanchecker; do ln -sf zan "$tool"; done
```

Then add this line to the end of `~/.bashrc`, or `~/.zshrc` on a Mac, so that your terminal can find them:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

## Windows

In PowerShell, build zan and add the commands:

```ps1
cargo install --git https://github.com/tamnd/zan zan --locked --root "$HOME\.local"
cd "$HOME\.local\bin"
foreach ($tool in "lean", "lake", "leanc", "leanchecker") {
  New-Item -ItemType HardLink -Path "$tool.exe" -Target zan.exe -Force
}
```

Then add `%USERPROFILE%\.local\bin` to your `Path`. Search for "environment variables" in the Start menu to find the setting.

## Check that it works

Open a new terminal and run:

```console
$ zan --version
zan 0.0.2
$ zan toolchain list
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

The second command shows the versions of Lean that zan can install. You don't have to install one now. zan does it when you need it.

If something looks different, see [Fix a problem](/docs/guides/troubleshooting).

Next, [make your first project](/docs/first-steps).
