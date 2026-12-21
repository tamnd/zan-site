---
title: Use zan next to elan
nav: Use zan next to elan
description: zan reads the toolchains, overrides and default of elan and never writes to ~/.elan. It can also answer the elan commands that editors run.
status: available
---
You can keep elan installed. zan reads the data of elan and never changes it. If you remove the zan links from `PATH`, elan works as it did before.

## What zan reads from elan

zan looks for elan in `ELAN_HOME`, or in `~/.elan` if `ELAN_HOME` is not set. It reads three things:

- Toolchains. zan uses a toolchain that elan installed and does not download it again.
- Overrides. An override from `elan override set` applies, after a zan override for the same directory.
- The default. The default toolchain of elan applies if zan has no default.

`zan toolchain list` marks the toolchains of elan with `(elan)`:

```console
$ zan toolchain list
  leanprover/lean4:v4.37.1    3.2 GiB
  leanprover/lean4:v4.36.0             (elan)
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

The VS Code extension for Lean runs `elan` itself. It reads the state of the toolchains with `elan dump-state`, and it finds old toolchains with `elan toolchain gc --json`. zan can answer these commands. Make a link named `elan` in the same directory as the other links:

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
  dump-state [--no-net]    Write the state of the toolchains as JSON
  toolchain gc --json      Write the used and unused toolchains as JSON
  which <COMMAND>          Write the path of a program in the active toolchain

Options:
  -h, --help       Write this help
  -V, --version    Write the version of elan that zan copies

Run `zan --help` for the commands of zan.
```

The JSON has the same fields and order as the output of elan 4.5.0. It lists the toolchains of zan and the toolchains of elan together. If both have the same release, the list shows the copy of zan. In a project with `lean-toolchain`:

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

zan resolves a channel such as `stable` from the catalogue in its binary. It does not use the network for `dump-state`.

`elan toolchain gc --json` shows which toolchains are in use and which are not:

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

`elan which` gives the same path as `zan toolchain which`:

```console
$ elan which lake
/home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/bin/lake
```

### Other elan commands

The proxy does not run other elan commands. It stops with exit code 1 and names the zan command to use:

```console
$ elan show
error: zan's elan proxy does not run `elan show`
hint: run `zan toolchain show` instead
$ elan override set stable
error: zan's elan proxy does not run `elan override set`
hint: run `zan toolchain pin --override <toolchain>` instead
$ elan toolchain gc
error: zan's elan proxy does not run `elan toolchain gc`
hint: run `elan toolchain gc --json` to see the unused toolchains, then `zan toolchain uninstall <toolchain>`
```

A word that is not an elan command is a usage error, with exit code 2:

```console
$ elan foo
error: `foo` is not an elan command. Run `elan --help` for the commands
```

`elan show`, `elan default` and `elan override` in the proxy are planned for v0.1.

## Import the toolchains of elan [[planned]]

`zan toolchain import-elan` is in the command tree, but it is not available yet:

```console
$ zan toolchain import-elan
error: `zan toolchain import-elan` is not available in zan 0.0.2. See https://github.com/tamnd/zan/issues/1 for the plan
```

You do not need it to use the toolchains of elan. zan already finds them.
