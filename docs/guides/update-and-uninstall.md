---
title: Update or remove zan
description: Get the newest zan, or remove it from your computer.
---
## Update

```sh
zan self update
```

If you installed zan with Homebrew, run `brew upgrade zan` instead. With Scoop, run `scoop update zan`. With Cargo, run `cargo install zan --locked`, then `zan self install`. With Docker, run `docker pull ghcr.io/tamnd/zan`.

A new zan also knows the newest releases of Lean. If `zan toolchain list` doesn't show a release that came out this week, update zan.

## Remove

This removes zan, the versions of Lean it installed, and its settings:

```sh
zan self uninstall --purge
```

Without `--purge`, the versions of Lean and the settings stay.

If you used Homebrew or Scoop, run `zan cache clean` first, then `brew uninstall zan` or `scoop uninstall zan`.

If you used Cargo, run `zan cache clean`, then `zan self uninstall`, which removes `lean` and `lake`. Finish with `cargo uninstall zan`.

Your projects stay as they are, and so does elan if you have it.
