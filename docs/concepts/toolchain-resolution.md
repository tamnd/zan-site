---
title: Toolchain resolution
description: The order of the rules that select the active toolchain, and how zan toolchain show explains the choice.
status: available
---
Each zan command and each proxy selects one toolchain before it does anything. zan uses the order of elan 4.5.0. When you change from elan to zan, the same toolchain stays active in each directory.

## The order

zan checks these rules in order and stops at the first match:

1. A `+toolchain` argument, or the `--toolchain` option.
2. The `ZAN_TOOLCHAIN` variable, then `ELAN_TOOLCHAIN`.
3. A walk from the current directory up to the root. In each directory, zan checks:
   1. an override of zan, from `zan toolchain pin --override`
   2. an override of elan, from `elan override set`
   3. a `lean-toolchain` file
   4. a `leanpkg.toml` file with a `package.lean_version` key
   5. if the directory is inside a toolchain directory
4. The default of zan, from `zan toolchain default`, then the default of elan.

If no rule matches, zan stops with error `Z0310`.

A deeper directory wins over a higher one. If your project has `lean-toolchain` and your home directory has an override, the project file wins inside the project.

## See the choice

`zan toolchain show` prints the toolchain and the rule that selected it. With `-v`, it prints each check. In a directory with no project, the default wins:

```console
$ cd /tmp/work
$ zan toolchain show -v
leanprover/lean4:v4.37.1 (installed, 3.2 GiB)
  from channel stable
  the default toolchain in /home/ada/.config/zan/zan.toml
  +toolchain argument  not given
  ZAN_TOOLCHAIN        unset
  ELAN_TOOLCHAIN       unset
  /tmp/work            override: none · lean-toolchain: none · leanpkg.toml: none
  /tmp                 override: none · lean-toolchain: none · leanpkg.toml: none
  /                    override: none · lean-toolchain: none · leanpkg.toml: none
  default              leanprover/lean4:stable  ← chosen
```

In a project, the walk stops at `lean-toolchain`, and zan does not look at the default:

```console
$ cd ~/hello
$ zan toolchain show -v
leanprover/lean4:v4.37.1 (installed, 3.2 GiB)
  from /home/ada/hello/lean-toolchain
  +toolchain argument  not given
  ZAN_TOOLCHAIN        unset
  ELAN_TOOLCHAIN       unset
  /home/ada/hello      override: none · lean-toolchain: "leanprover/lean4:v4.37.1"  ← chosen
  default              leanprover/lean4:stable (not consulted)
```

With `--json`, it writes one event:

```console
$ zan toolchain show --json
{"zan":1,"type":"toolchain.active","t":0,"name":"leanprover/lean4:v4.37.1","channel":"stable","reason":{"kind":"default","path":null},"installed":true,"path":"/home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1","source":"zan","index_age_seconds":null}
```

The `reason.kind` field is one of `argument`, `environment`, `override`, `toolchain-file`, `leanpkg-file`, `in-toolchain-dir` or `default`.

## Channels and releases

A channel name such as `stable` resolves to a release when zan selects it. zan uses the catalogue in its binary, so the result does not depend on the network. A newer zan can know a newer release.

A name that is a link in `~/.elan/toolchains` is the linked toolchain, as in elan. `elan toolchain link` makes such links. If `mybuild` is a link there, the names `mybuild` and `leanprover/lean4:mybuild` both select it, and not a release named `mybuild`.

`zan toolchain pin` writes the release, not the channel, unless you give `--channel`. `zan toolchain default` keeps the channel. So the default follows new releases, and a project stays on its release.

## Where zan keeps overrides and the default

| Data | zan | elan |
| --- | --- | --- |
| Default | `zan.toml` in the config directory | `default_toolchain` in `~/.elan/settings.toml` |
| Overrides | `overrides.toml` in the config directory | `overrides` in `~/.elan/settings.toml` |

The commands of zan read the files of elan and never write them. Only the [elan link](/docs/guides/elan#elan-default-and-elan-override) writes `settings.toml`, for `elan default` and `elan override`. The config directory is `~/.config/zan` by default. See [Files and directories](/docs/reference/files).
