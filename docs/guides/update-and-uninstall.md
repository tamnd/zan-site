---
title: Update or remove zan
description: Get the newest zan, or remove it from your computer.
---
## Update

```sh
zan self update
```

If you installed zan another way, use that instead:

| Installed with | Update with |
|---|---|
| Homebrew | `brew upgrade zan` |
| Scoop | `scoop update zan` |
| Cargo | `cargo install zan --locked`, then `zan self install` |
| Docker | `docker pull ghcr.io/tamnd/zan` |

A new zan also knows the newest releases of Lean. If `zan toolchain list` doesn't show a release that came out this week, update zan.

## Remove

This removes zan, the versions of Lean it installed, and its settings:

```sh
zan self uninstall --purge
```

Without `--purge`, the versions of Lean and the settings stay.

If you used Homebrew, Scoop or Cargo, run `zan cache clean` first, then remove zan with the same tool.

Your projects stay as they are, and so does elan if you have it.
