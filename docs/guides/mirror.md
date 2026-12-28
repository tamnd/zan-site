---
title: Use a mirror
description: Download Lean and libraries from a mirror on the network of your company or university.
---
Some companies and universities keep a copy of the Lean downloads on their own server, a mirror. Tell zan its address, and zan downloads from the mirror in place of the server on the internet. To set one up yourself, see [Run a mirror](/docs/guides/run-a-mirror).

## Set the mirror

Ask the people who run the mirror for its addresses. Each address stands in for one server. In this example one mirror has the versions of Lean, and another has a copy of GitHub, where most Lean libraries live:

```sh
export ZAN_MIRROR="toolchains=https://lean.mirror.example.edu;https://github.com=https://git.mirror.example.edu/github"
```

Put `;` between two mirrors. To keep the setting, add the line to `~/.bashrc` or `~/.zshrc`. For a single command, give `--mirror` instead:

```sh
zan --mirror toolchains=https://lean.mirror.example.edu toolchain install stable
```

The name before the `=` says what the mirror replaces:

| Name | What zan gets from the mirror |
| --- | --- |
| `toolchains` | The versions of Lean |
| `reservoir` | The answers of Reservoir, where `zan add` looks up a library |
| `mathlib-cache` | The finished build of Mathlib that `zan cache get` downloads |
| The start of an address, such as `https://github.com` | Everything whose address starts with it, such as the code of libraries |

The address of the mirror must start with `https://`. `http://` works only for a server on the same computer.

A mirror for `https://github.com` doesn't cover libraries that a lakefile names with an ssh address such as `git@github.com:owner/name`. For those, add a mirror for `ssh://github.com` too.

## Check that it works

```sh
zan doctor --network
```

Among its lines are these:

```console
  ✓ network: no proxy variables, https://releases.lean-lang.org/lean4 from the mirror https://lean.mirror.example.edu/leanprover/lean4, https://github.com/leanprover/lean4/releases/download from the mirror https://lean.mirror.example.edu/leanprover/lean4, https://github.com/leanprover/lean4-nightly/releases/download from the mirror https://lean.mirror.example.edu/leanprover/lean4-nightly, https://github.com from the mirror https://git.mirror.example.edu/github, the CA roots in zan
  ✓ network: lean.mirror.example.edu answers (mirror of releases.lean-lang.org/lean4 for toolchains; mirror of github.com/leanprover/lean4-nightly/releases/download for nightlies, 299 ms)
  ✓ network: git.mirror.example.edu answers (mirror of github.com, 140 ms)
```

The first line lists each server that has a mirror. zan checks the mirror in place of that server. Servers without a mirror, here Reservoir and the Mathlib cache, get their own line and are asked on the internet.

From now on, use zan as before. `zan new hello` downloads Lean from the mirror, and `zan add` and `zan sync` get the code of libraries on GitHub from the copy.

## When the mirror lacks a file

zan never goes around the mirror. If the mirror doesn't have a file, the command stops, and the error names the mirror and the server that it stands in for:

```console
$ zan toolchain install v4.36.0
Downloading leanprover/lean4:v4.36.0 (579.5 MiB)
error[Z0102]: https://lean.mirror.example.edu/leanprover/lean4/v4.36.0/lean-4.36.0-linux.tar.zst does not exist (HTTP 404); zan uses a mirror of https://releases.lean-lang.org/lean4
hint: Add the file to the mirror, or remove the mirror from --mirror and ZAN_MIRROR
```

Ask the people who run the mirror to add the file.

`releases.lean-lang.org` sends zan on to GitHub for the versions of Lean. zan doesn't follow it there when GitHub has a mirror, so with only a mirror for `https://github.com`, `zan toolchain install` stops. Add a `toolchains=` mirror, as the hint of the error says.

## What doesn't use the mirror

Lake doesn't know the mirror. When `lake` downloads something itself, for example in `lake update`, it asks the servers on the internet. The zan commands use the mirror, so run `zan update` in place of `lake update`, and `zan cache get` to download Mathlib.

`zan self update` stops with [Z0309](/docs/errors/Z0309) when there is a mirror for `https://github.com`. zan would get the checksum of the new zan from the same mirror, so it could not check the download:

```console
$ zan self update
error[Z0309]: `zan self update` cannot use the mirror of https://github.com
  cause: the SHA-256 of a release would also come from the mirror, so zan cannot check the release
hint: Set `ZAN_INSTALLER_DOWNLOAD_URL` to the URL of the releases on a server that you trust
```

`zan doctor` gives a warning for the same reason. Run the update once without the mirror:

```sh
env -u ZAN_MIRROR zan self update
```

## What zan checks

zan checks each download that has a known SHA-256, such as a version of Lean, as it does without a mirror. Some data has none: the branches and tags of libraries, the answers of Reservoir and the files of the Mathlib cache. For these, zan trusts the mirror, so use a mirror that you trust. zan sends the mirror no password of the server that it stands in for.
