---
title: Pin a toolchain
description: Write lean-toolchain with zan toolchain pin, set a directory override, and set the default toolchain.
status: available
---
A project names its toolchain in the file `lean-toolchain`. Lake, elan and zan all read this file. `zan toolchain pin` writes it for you.

## Pin a project

Run the command anywhere in the project:

```console
$ zan toolchain pin beta
Downloading leanprover/lean4:v4.38.0-rc2 (653.1 MiB)
Installed leanprover/lean4:v4.38.0-rc2 in 37.9s (3.4 GiB; 247.2 MiB shared)
Pinned beta (v4.38.0-rc2) in /home/ada/hello/lean-toolchain
$ cat lean-toolchain
leanprover/lean4:v4.38.0-rc2
```

zan does these steps:

1. It finds the project root. That is the first directory, from the current directory up, that has `lakefile.lean` or `lakefile.toml`.
2. It installs the toolchain if it is not installed.
3. It writes the full name into `lean-toolchain` and keeps the line ending of the old file.

zan wrote `v4.38.0-rc2` and not `beta`. Everyone who builds the project then uses the same release. If the file already names the toolchain, zan does not change it:

```console
$ zan toolchain pin stable
Pinned stable (v4.37.1) in /home/ada/hello/lean-toolchain
$ zan toolchain pin stable
/home/ada/hello/lean-toolchain names stable (v4.37.1) already
```

### Follow a channel

To write the channel name, add `--channel`. The project then uses a new release each time the channel moves:

```sh
zan toolchain pin stable --channel
```

Lean projects usually pin a release. Use `--channel` only if you want the moving target.

## Set an override for a directory

An override selects a toolchain for a directory and the directories below it. It does not change a file in the project. zan keeps overrides in `overrides.toml` in its config directory. This is the same as `elan override set`:

```console
$ zan toolchain pin --override beta
Set the override for /home/ada/hello to beta (v4.38.0-rc2)
$ zan toolchain show
leanprover/lean4:v4.38.0-rc2 (installed)
  set by the override on /home/ada/hello
```

When an override selects the toolchain, the proxies print two notes, as elan does:

```console
$ lean --version
note: using toolchain 'leanprover/lean4:v4.38.0-rc2' from override set on '/home/ada/hello'
note: to remove: zan toolchain pin --override --unset --path '/home/ada/hello' | to suppress: ELAN_NO_OVERRIDE_NOTICE=1
Lean (version 4.38.0-rc2, x86_64-unknown-linux-gnu, commit f0762daa887268d43a6198ba4c4eed7f8e3ad59b, Release)
```

`ZAN_NO_OVERRIDE_NOTICE=1` also stops the notes. To remove the override:

```console
$ zan toolchain pin --override --unset
Removed the override leanprover/lean4:v4.38.0-rc2 for /home/ada/hello
```

`--path DIR` sets or removes the override for another directory. Use it with `--override`.

## Set the default toolchain

The default applies when nothing else names a toolchain, for example outside a project:

```console
$ zan toolchain default stable
The default toolchain is stable (v4.37.1)
$ cat ~/.config/zan/zan.toml
[toolchain]
default = "leanprover/lean4:stable"
```

The default stays a channel, so it follows new stable releases. zan keeps the comments and the other keys in `zan.toml`. To remove the default, run `zan toolchain default none`.

If zan has no default, it uses the default of elan from `~/.elan/settings.toml`. When nothing names a toolchain, zan stops with an error:

```console
$ zan toolchain show
error[Z0310]: no toolchain is set for this directory
  cause: no `+toolchain` argument, `ZAN_TOOLCHAIN`, `ELAN_TOOLCHAIN`, override, `lean-toolchain` file or default names a toolchain
hint: Run `zan toolchain default stable`, or `zan new` to make a project
```
