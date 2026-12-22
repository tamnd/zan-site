---
title: Update or remove zan
description: Get the newest zan, or remove it from your computer.
---
## Update

Run the build command from the [install page](/docs/installation) again:

```sh
cargo install --git https://github.com/tamnd/zan zan --locked --root ~/.local
```

On Windows, also add the `lean` and `lake` commands again, as on that page.

A new zan also knows the newest releases of Lean. If `zan toolchain list` doesn't show a release that came out this week, update zan.

## Remove

First remove the versions of Lean and the downloads, then zan itself:

```sh
zan cache clean
rm ~/.local/bin/{zan,lean,lake,leanc,leanchecker}
rm -rf ~/.cache/zan ~/.config/zan
```

Last, delete the `export PATH` line that you added to `~/.bashrc` or `~/.zshrc`.

Your projects stay as they are, and so does elan if you have it.
