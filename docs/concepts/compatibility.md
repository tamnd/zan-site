---
title: Compatibility with elan and Lake
nav: Compatibility
description: What zan does the same as elan and Lake, and where it differs.
status: available
---
zan is a replacement for elan, and it works with Lake. This page lists what is the same and what is different on the main branch today.

## elan

| Feature | zan |
| --- | --- |
| Toolchain names (`stable`, `v4.37.1`, `leanprover/lean4:v4.37.1`, nightlies) | The same |
| Resolution order | The same as elan 4.5.0 |
| `lean-toolchain` and `leanpkg.toml` | Read the same way |
| `ELAN_TOOLCHAIN` | Read. zan also reads `ZAN_TOOLCHAIN` first |
| `+toolchain` first argument | The same |
| Variables for the program (`ELAN_TOOLCHAIN`, `ELAN_HOME`, `LEAN_RECURSION_COUNT`) | The same |
| Override notices and `ELAN_NO_OVERRIDE_NOTICE` | The same text, with the zan command to remove the override |
| Toolchains, overrides and default of elan | Read. The commands of zan never write them |
| Linked toolchains (`elan toolchain link`) | Read. The name of the link selects it, as in elan |
| `elan show`, `elan toolchain list`, `elan dump-state`, `elan toolchain gc --json`, `elan which` | The same output as elan 4.5.0, through the [elan proxy](/docs/guides/elan#the-elan-proxy) |
| `elan default`, `elan override set`, `unset` and `list` | Through the elan proxy. `default` and `override` write `settings.toml` of elan, as elan does |
| `elan toolchain gc` without `--json`, or with `--delete` | Not in the proxy. Use `zan toolchain uninstall` |
| Other `elan` commands (`toolchain install`, `self update`, ...) | Not in the proxy. An error names the zan command |
| `elan self update` | Not yet. `zan self update` is [planned for v0.1](/docs/guides/update-and-uninstall) |

### Differences

- zan installs a release only if the catalogue in its binary has the SHA-256 of the archive. So zan does not install releases before v4.20.0, and it needs an update to know releases that came out after its build. elan asks GitHub.
- zan keeps toolchain files in a [store](/docs/concepts/store) with hard links. Two toolchains share the files that are the same.
- The `lake` proxy moves the Lake cache to the store and can answer `lake env` and `lake setup-file` from records.
- `zan toolchain pin` writes `lean-toolchain`. elan has no command for that.

## Lake

zan does not change Lake, and it starts the Lake of your toolchain for builds. Lake reads and writes the same files as without zan. These things are different when Lake runs through the zan proxy:

| What | With the zan proxy |
| --- | --- |
| `LAKE_CACHE_DIR` | `lake-v1` in the store, unless you set it |
| `ELAN` | Empty, so that zan restarts Lake after a toolchain change |
| `lake --version`, `lake env`, `lake setup-file` | Can come from a record of an earlier answer of Lake |
| `lake serve` | On Linux and macOS, zan starts `lean --server` with the variables of Lake and `LAKE` set to the proxy. Lake runs to make the record, and in the [cases on the Editors page](/docs/guides/vscode#when-zan-runs-the-real-lake-serve) |
| `.lake/zan/` | A new directory with the records |

zan records only answers with exit code 0. A `lake env` record holds the variables that Lake set. For `lake env <program>`, zan sets the same variables and starts the program itself, so the program runs one time, as with Lake. For `PATH` and the other search paths, zan puts the directories that Lake adds before the current value.

## Platforms

| Platform | Status |
| --- | --- |
| Linux x86_64 and aarch64, macOS arm64 | Tier 1 for 0.1 |
| macOS x86_64, Windows x86_64 | Tier 2 for 0.1. Windows becomes tier 1 in 0.3 |

On Windows, the proxies start the program and wait for it, and the `lake` proxy has no records.
