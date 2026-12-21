---
title: Use zan in CI
nav: CI
description: Build zan in a CI job, cache it, and let it install the toolchain of the project.
status: available
---
There is no `setup-zan` action yet. It is planned for v0.2. Until then, build zan with cargo in the job and cache the result.

> [!NOTE]
> We have not run the workflow below in a public CI yet. Each step uses only commands from these docs. If a step fails for you, please [open an issue](https://github.com/tamnd/zan/issues).

## GitHub Actions

This workflow builds zan once and keeps it in the Actions cache. It also keeps the zan store, so the toolchain is downloaded only when `lean-toolchain` changes.

```yaml title=".github/workflows/build.yml"
name: Build

on: [push, pull_request]

env:
  # A commit of zan. Change it to update zan.
  ZAN_REV: 8a9892a

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Cache zan
        id: zan
        uses: actions/cache@v4
        with:
          path: ~/.local/bin
          key: zan-${{ runner.os }}-${{ env.ZAN_REV }}

      - name: Build zan
        if: steps.zan.outputs.cache-hit != 'true'
        run: |
          cargo install --git https://github.com/tamnd/zan --rev "$ZAN_REV" zan --locked --root ~/.local
          cd ~/.local/bin
          for tool in lean lake leanc leanchecker; do ln -sf zan "$tool"; done

      - name: Cache the toolchain
        uses: actions/cache@v4
        with:
          path: ~/.cache/zan
          key: zan-store-${{ runner.os }}-${{ hashFiles('lean-toolchain') }}

      - run: echo "$HOME/.local/bin" >> "$GITHUB_PATH"
      - run: zan toolchain show
      - run: lake build
```

The first `lake build` installs the toolchain from `lean-toolchain`. The `zan toolchain show` step prints the toolchain and the reason in the log.

## Tips

- Pin zan to a commit with `--rev`. Then a change on the main branch of zan does not change your CI.
- The build of zan took between 5 and 7 minutes on a 4-core machine. The cache makes the later runs skip it.
- A toolchain is about 3.5 GB (3.2 GiB) unpacked. The toolchain cache step saves the download, but it does not make the cache smaller.
- Set `ZAN_NO_PROGRESS=true` if you do not want progress lines. Use `true`, not `1`: zan commands accept only `true` or `false` in this variable. zan does not show progress bars when the output is not a terminal.
