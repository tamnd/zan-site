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

## Check a download

`zan self update` checks that a new zan really comes from us before it installs it. You don't have to do anything for this.

If you download zan by hand, you can do the same check with [minisign](https://jedisct1.github.io/minisign/). Get three files from the [release page](https://github.com/tamnd/zan/releases): the archive for your computer, `sha256.sum` and `sha256.sum.minisig`. Then run:

```sh
minisign -V -P RWSOXvF4G6rVE32ZHKutsyVvm/OaZEtER5KvDF0B8MPx4ka2zRsGXgFT -m sha256.sum
sha256sum --check --ignore-missing sha256.sum
```

The first command checks the list of files and shows its version, such as `zan 0.6.0`. The second one checks your archive against that list. On macOS, use `shasum -a 256` in place of `sha256sum`.

Releases up to 0.5.0 have no signature.

## If GitHub doesn't answer

The installer and `zan self update` then get zan from our own server, `releases.zan.tamnd.com`. They do the same checks as before. The server has only the newest release.

## See what is in zan

zan contains code from other projects. Each release has a list of it, `zan.cdx.json`, with the version and the license of each part. The program has the list in it too, so a security scanner can read either one.

You can also build the Linux programs yourself and compare them with ours. They come out the same, byte for byte. [SECURITY.md](https://github.com/tamnd/zan/blob/main/SECURITY.md) has the commands.

## Remove

This removes zan, the versions of Lean it installed, and its settings:

```sh
zan self uninstall --purge
```

Without `--purge`, the versions of Lean and the settings stay.

If you installed zan with Homebrew, Scoop or Cargo, run that command first. Then remove the program itself with `brew uninstall zan`, `scoop uninstall zan` or `cargo uninstall zan`.

Your projects stay as they are, and so does elan if you have it.
