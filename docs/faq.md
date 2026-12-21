---
title: FAQ
description: Short answers to common questions about zan.
---
## Is zan an official Lean project?

No. zan is an independent project. It is not made by the Lean FRO. Please report problems with zan to the [zan issue tracker](https://github.com/tamnd/zan/issues), not to Lean or Lake.

## Do I have to change my project?

No. zan reads `lean-toolchain`, `lakefile.lean` or `lakefile.toml`, and `lake-manifest.json` as they are. You can use zan and elan on the same project. See [Use zan with an existing Lake project](/docs/guides/existing-project).

## Can I keep elan?

Yes. The commands of zan never write to `~/.elan`. It uses the toolchains that elan installed. If you remove the zan links from `PATH`, elan works as before. See [Use zan next to elan](/docs/guides/elan).

## Why does the release on GitHub not do what the docs say?

The docs describe the main branch. The v0.0.2 release came before the toolchain commands and the proxies. [Build zan from source](/docs/installation) to use them.

## Why can zan not install Lean 4.19 or older?

zan installs a release only if it knows the SHA-256 of the archive. GitHub publishes the SHA-256 only for releases from v4.20.0. For older releases, zan stops with [Z0503](/docs/errors/Z0503). elan can still install them, and zan uses a toolchain that elan installed.

## A new Lean release is out. Why does zan not know it?

zan has a list of releases, with the SHA-256 of each archive, inside its binary. A CI job updates the list in the zan repository. Build zan again from main to get the new list. `zan toolchain list` shows the releases that your build knows:

```console
$ zan toolchain list
  leanprover/lean4:v4.37.1    3.2 GiB
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

## How do I get the Mathlib cache?

Run `lake exe cache get` as before. It goes through the `lake` proxy and works the same as with elan. A faster `zan cache get` for Mathlib is [planned for v0.1](/docs/guides/cache-get#the-mathlib-cache). `zan cache get --lake`, for packages that publish to a Lake cache service, works today.

## Which systems does zan support?

The plan for v0.1 has two tiers. Tier 1 is Linux on x86_64 and aarch64, and macOS on arm64. Tier 2 is macOS on x86_64 and Windows on x86_64. The examples in these docs come from Linux on x86_64.

## Where does zan connect to?

zan downloads toolchains from `releases.lean-lang.org`, and nightly toolchains from GitHub. It does not send usage data. With `--offline` or `ZAN_OFFLINE=true`, it does not connect at all.

## How do I remove zan?

Remove the binary, the links and the store. The steps are in [Installation](/docs/installation#remove-zan).
