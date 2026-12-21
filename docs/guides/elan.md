---
title: Use zan next to elan
nav: Use zan next to elan
description: zan reads the toolchains, overrides and default of elan. The commands of zan never write to ~/.elan. An optional elan link answers the elan commands that editors and scripts run.
status: available
---
You can keep elan installed. zan reads the data of elan, and the commands of zan never change it. Only the [elan link](#the-elan-proxy) writes one file of elan, and only for `elan default` and `elan override`. If you remove the zan links from `PATH`, elan works as it did before.

## What zan reads from elan

zan looks for elan in `ELAN_HOME`, or in `~/.elan` if `ELAN_HOME` is not set. It reads three things:

- Toolchains. zan uses a toolchain that elan installed and does not download it again. This includes a local build that you linked with `elan toolchain link`.
- Overrides. An override from `elan override set` applies, after a zan override for the same directory.
- The default. The default toolchain of elan applies if zan has no default.

`zan toolchain list` marks the toolchains of elan with `(elan)`:

```console
$ zan toolchain list
  leanprover/lean4:v4.37.1    3.2 GiB
  leanprover/lean4:v4.36.0             (elan)
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

A linked toolchain is a symbolic link in `~/.elan/toolchains`. zan uses the name of the link as the name of the toolchain, as elan does. If you link a build as `mybuild`, then `mybuild` in `lean-toolchain` or in `zan toolchain pin` selects it. In this example, the link points to a toolchain of zan. A link to your own build of Lean works the same way:

```console
$ ln -s ~/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1 ~/.elan/toolchains/mybuild
$ zan toolchain list
  mybuild                              (elan)
  leanprover/lean4:v4.37.1    3.2 GiB
Available: stable v4.37.1 · beta v4.38.0-rc2 · nightly nightly-2026-12-20
```

zan does not remove a toolchain of elan. `zan toolchain uninstall` tells you the elan command instead. The full order of the rules is in [Toolchain resolution](/docs/concepts/toolchain-resolution).

## PATH order

elan puts `~/.elan/bin` on `PATH`. Your zan links must come first, or your shell runs the elan proxies. Check it:

```console
$ command -v lean
/home/ada/.local/bin/lean
```

## The elan proxy

The VS Code extension for Lean runs `elan` itself. It reads the state of the toolchains with `elan dump-state`, and it finds old toolchains with `elan toolchain gc --json`. Scripts and people also run `elan show` or `elan default`. zan can answer these commands. Make a link named `elan` in the same directory as the other links:

```console
$ cd ~/.local/bin
$ ln -sf zan elan
$ elan --version
elan 4.5.0 (zan 0.0.2)
```

The link is optional. When it is on `PATH` before `~/.elan/bin`, the `elan` command runs zan and not elan. To use the real elan again, remove the link.

The proxy runs these commands:

```console
$ elan --help
zan's elan proxy

zan runs a small set of elan commands, with the output of elan 4.5.0.

Usage: elan <COMMAND>

Commands:
  show                     Write the installed and the active toolchains
  default <TOOLCHAIN>      Set the default toolchain in elan's settings
  toolchain list           Write the installed toolchains
  toolchain gc --json      Write the used and unused toolchains as JSON
  override list            Write the directory overrides of elan
  override set <TOOLCHAIN> Set the override for the current directory
  override unset           Remove the override for the current directory
  dump-state [--no-net]    Write the state of the toolchains as JSON
  which <COMMAND>          Write the path of a program in the active toolchain

Options:
  -h, --help       Write this help
  -V, --version    Write the version of elan that zan copies

Run `zan --help` for the commands of zan.
```

Each command writes the same text as elan 4.5.0. The lists have the toolchains of zan and the toolchains of elan together. If both have the same release, the list shows the copy of zan. zan resolves a channel such as `stable` from the catalogue in its binary, or from the newest release that is installed. It does not use the network.

### elan show and elan toolchain list

```console
$ elan toolchain list
leanprover/lean4:v4.37.1
mybuild
$ elan show
installed toolchains
--------------------

leanprover/lean4:v4.37.1 (resolved from default 'leanprover/lean4:stable')
mybuild (linked to local path /home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1)

active toolchain
----------------

leanprover/lean4:v4.37.1 (resolved from default 'leanprover/lean4:stable')
Lean (version 4.37.1, x86_64-unknown-linux-gnu, commit 6be762c4573d467cf3159beda61a8e74cc269a36, Release)
```

With one toolchain, `elan show` writes only the active part, as elan does.

### elan default and elan override

These commands write `settings.toml` in the home of elan, in the format of elan 4.5.0. Nothing else in zan writes a file of elan. If the file is not there, zan makes it.

```console
$ elan default stable
info: default toolchain set to 'stable'
warning: the default toolchain of zan, `leanprover/lean4:stable`, comes first. Run `zan toolchain default none` to use the default of elan
$ cat ~/.elan/settings.toml
default_toolchain = "stable"
telemetry = false
version = "12"

[overrides]
```

The warning tells you that the new default has no effect yet. zan uses its own default first. Without a zan default, the elan default applies:

```console
$ zan toolchain default none
Removed the default toolchain of zan
$ elan default v4.37.1
info: default toolchain set to 'v4.37.1'
$ zan toolchain show
leanprover/lean4:v4.37.1 (installed)
  the default toolchain of elan in /home/ada/.elan/settings.toml
```

`elan override set` sets the toolchain for the current directory and the directories below it:

```console
$ cd ~/hello
$ elan override set mybuild
info: override toolchain for '/home/ada/hello' set to 'mybuild'
$ elan override list
/home/ada/hello                         	mybuild
$ zan toolchain show
mybuild (installed by elan)
  set by elan's override on /home/ada/hello
$ elan override unset
info: override toolchain for '/home/ada/hello' removed
$ elan override list
no overrides
```

`elan override unset` also takes `--path <DIR>`, and `--nonexistent` to remove the overrides of directories that are gone. If zan has its own override for the directory, `elan override set` warns you, because the zan override comes first. `zan toolchain pin --override --unset` removes the zan override.

As in elan, `elan default` and `elan override set` check the name but do not install the toolchain. The first `lean` or `lake` command installs it. `elan override set` stores the full name of a release, and a channel such as `stable` becomes the release that it resolves to. `elan override set v4.37.1` stores `leanprover/lean4:v4.37.1`. `elan default` stores the name as you typed it.

zan differs from elan in two places:

- elan stores a relative path such as `stage1` as `./stage1`, and cannot read that value back. zan stores the absolute path.
- elan installs a missing toolchain when you run `elan show`. zan does not. It writes `(toolchain will be installed on first use)` under the name.

### elan dump-state

The JSON has the same fields and order as the output of elan 4.5.0. In a project with `lean-toolchain`:

```console
$ elan dump-state
{
  "elan_version": {
    "current": "4.5.0",
    "newest": {
      "Ok": "4.5.0"
    }
  },
  "toolchains": {
    "installed": [
      {
        "resolved_name": "leanprover/lean4:v4.36.0",
        "path": "/home/ada/.elan/toolchains/leanprover--lean4---v4.36.0"
      },
      {
        "resolved_name": "leanprover/lean4:v4.37.1",
        "path": "/home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1"
      }
    ],
    "default": {
      "unresolved": {
        "Remote": {
          "origin": "leanprover/lean4",
          "release": "stable",
          "from_channel": "stable"
        }
      },
      "resolved": {
        "live": {
          "Ok": "leanprover/lean4:v4.37.1"
        },
        "cached": "leanprover/lean4:v4.37.1"
      }
    },
    "active_override": {
      "unresolved": {
        "Remote": {
          "origin": "leanprover/lean4",
          "release": "v4.37.1",
          "from_channel": null
        }
      },
      "reason": {
        "ToolchainFile": "/home/ada/hello/lean-toolchain"
      }
    },
    "resolved_active": {
      "live": {
        "Ok": "leanprover/lean4:v4.37.1"
      },
      "cached": "leanprover/lean4:v4.37.1"
    }
  }
}
```

### elan toolchain gc --json

This command shows which toolchains are in use and which are not:

```console
$ elan toolchain gc --json
{
  "unused_toolchains": [
    "leanprover/lean4:v4.36.0"
  ],
  "used_toolchains": [
    {
      "user": "default toolchain",
      "toolchain": "leanprover/lean4:v4.37.1"
    }
  ]
}
```

A toolchain is in use if one of these names it: a project in the `known-projects` list of elan, the default of zan or elan, `ZAN_TOOLCHAIN`, `ELAN_TOOLCHAIN`, or an override of zan or elan. elan adds a project to `known-projects` when it runs in that project. zan does not write that file, so a project that only zan has seen does not count.

The proxy does not delete toolchains. `elan toolchain gc` without `--json`, or with `--delete`, stops with exit code 1:

```console
$ elan toolchain gc --delete
error: zan's elan proxy does not run `elan toolchain gc`
hint: run `elan toolchain gc --json` to see the unused toolchains, then `zan toolchain uninstall <toolchain>`
```

### elan which

`elan which` gives the same path as `zan toolchain which`:

```console
$ elan which lake
/home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/bin/lake
```

### Other elan commands

The proxy does not run the other elan commands. It stops with exit code 1 and names the zan command to use:

```console
$ elan toolchain install stable
error: zan's elan proxy does not run `elan toolchain install`
hint: run `zan toolchain install <toolchain>` instead
$ elan self update
error: zan's elan proxy does not run `elan self update`
hint: run `zan --help` for the commands of zan
```

A word that is not an elan command is a usage error, with exit code 2:

```console
$ elan foo
error: `foo` is not an elan command. Run `elan --help` for the commands
```

## Import the toolchains of elan [[planned]]

`zan toolchain import-elan` is in the command tree, but it is not available yet:

```console
$ zan toolchain import-elan
error: `zan toolchain import-elan` is not available in zan 0.0.2. See https://github.com/tamnd/zan/issues/1 for the plan
```

You do not need it to use the toolchains of elan. zan already finds them.
