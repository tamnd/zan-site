---
title: Update or remove zan
description: Get the newest zan, or remove it from your computer.
---
## Update

```sh
zan self update
```

If you installed zan with Homebrew, run `brew upgrade zan` instead. With Scoop, run `scoop update zan`. With Cargo, run `cargo install zan --locked`, then `zan self install`. With Docker, run `docker pull ghcr.io/tamnd/zan`.

If you had zan 0.0.10 or older, run `zan self install` once after the update. On a computer without elan, it makes the `elan` command that VS Code uses. See [Set up VS Code](/docs/guides/vscode).

A new zan also knows the newest releases of Lean. If `zan toolchain list` doesn't show a release that came out this week, update zan.

## Remove

This removes zan, the versions of Lean it installed, and its settings:

```sh
zan self uninstall --purge
```

Without `--purge`, the versions of Lean and the settings stay.

If you installed zan with Homebrew, Scoop or Cargo, run that command first. Then remove the program itself with `brew uninstall zan`, `scoop uninstall zan` or `cargo uninstall zan`.

Your projects stay as they are, and so does elan if you have it.
