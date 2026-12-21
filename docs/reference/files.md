---
title: Files and directories
description: Where zan keeps the store, the settings and the project records, and what each file holds.
---
zan uses three places: the store, the config directory and the `.lake/zan` directory of each project. It reads the files of elan. Only the `elan` link writes one of them.

## The store

The store holds the toolchains and the data that zan downloads. zan uses the first of these that is set:

1. `--cache-dir <DIR>`
2. `ZAN_CACHE_DIR`
3. On Windows: `%LOCALAPPDATA%\zan\cache`
4. On Linux and macOS: `$XDG_CACHE_HOME/zan`, if `XDG_CACHE_HOME` is an absolute path
5. On Linux and macOS: `~/.cache/zan`

A store with one toolchain looks like this:

```console
$ ls -A ~/.cache/zan
CACHEDIR.TAG
.git
.gitignore
.lock
objects-v1
tmp
toolchains-v1
trees-v1
VERSION
```

| Entry | What it is |
| --- | --- |
| `VERSION` | The layout version of the store. It is `1` |
| `CACHEDIR.TAG` | Tells backup tools that the directory is a cache |
| `.gitignore`, `.git` | Keep Git and other tools that walk directories out of the store. `.git` is an empty file |
| `.lock` | The lock file of the store |
| `objects-v1/` | Each file once, named by its BLAKE3 hash. See [The store](/docs/concepts/store) |
| `trees-v1/` | The file list of each toolchain, as `<id>.tree` |
| `toolchains-v1/` | One directory for each installed toolchain, for example `leanprover--lean4---v4.37.1`, and a `.lock` file next to it |
| `tmp/` | Downloads and extractions in progress |
| `lake-v1/` | The Lake cache. The `lake` proxy makes Lake write it here. See [Caches and records](/docs/concepts/caches) |
| `lake-proxy-v1/` | The `lake --version` records |

`lake-v1` and `lake-proxy-v1` appear after the first `lake` command.

Each toolchain directory has a receipt file, `.zan-toolchain`, with the name and the tree of the toolchain. [The store](/docs/concepts/store) shows an example.

If a store has a higher `VERSION` than zan knows, zan stops and does not change it.

## The config directory

zan uses the first of these that is set:

1. `ZAN_CONFIG_DIR`
2. On Windows: `%APPDATA%\zan\config`
3. On Linux and macOS: `$XDG_CONFIG_HOME/zan`, if `XDG_CONFIG_HOME` is an absolute path
4. On Linux and macOS: `~/.config/zan`

It holds two files. zan makes each one when a command first writes it.

`zan.toml` holds the default toolchain. `zan toolchain default` writes it:

```toml title="~/.config/zan/zan.toml"
[toolchain]
default = "leanprover/lean4:stable"
```

`overrides.toml` holds the directory overrides. `zan toolchain pin --override` writes it:

```toml title="~/.config/zan/overrides.toml"
# Toolchain overrides for directories. A key is a directory and a value is
# a toolchain. `zan toolchain pin --override` changes this file.

[overrides]
```

## In a project

| File | What it is |
| --- | --- |
| `lean-toolchain` | The toolchain of the project. zan reads it as elan does. `zan toolchain pin` writes it |
| `leanpkg.toml` | Read for the toolchain if there is no `lean-toolchain`, as elan does |
| `.lake/zan/env-v1.json` | The `lake env` and `lake serve` records |
| `.lake/zan/setup-file-v1/<hash>` | One `lake setup-file` record for each request |

The `lake` proxy writes the files in `.lake/zan`. You can remove the directory at any time. `lake clean` removes `.lake/build` and keeps `.lake/zan`.

## Files of elan

The home of elan is `ELAN_HOME`, or `~/.elan`. The commands of zan read these files and never write them. The `elan` link writes `settings.toml` for `elan default`, `elan override set` and `elan override unset`, in the same format as elan 4.5.0. It makes the file if it is not there, and keeps the file mode. See [Use zan next to elan](/docs/guides/elan#elan-default-and-elan-override).

| File | What zan reads |
| --- | --- |
| `toolchains/` | The toolchains that elan installed, and the links from `elan toolchain link` |
| `settings.toml` | The default toolchain and the overrides of elan |
| `known-projects` | The projects that count as users in `elan toolchain gc --json` |
