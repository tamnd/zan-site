---
title: Coming from elan
description: What stays the same and what changes when you use zan instead of elan.
---
elan is the usual installer for Lean. zan does the same job, so most of what you know still works. You can keep elan installed and use both.

## What stays the same

- `lean`, `lake` and the `lean-toolchain` file work as before.
- zan finds the versions of Lean that elan installed, and doesn't download them again.
- Your elan default and overrides still count.

zan never deletes anything that belongs to elan.

## The commands

| With elan | With zan |
| --- | --- |
| `elan toolchain install stable` | `zan toolchain install stable` |
| `elan toolchain list` | `zan toolchain list` |
| `elan default stable` | `zan toolchain default stable` |
| `elan show` | `zan toolchain show` |
| `elan which lean` | `zan toolchain which lean` |
| `elan override set v4.37.1` | `zan toolchain pin --override v4.37.1` |
| `elan toolchain uninstall v4.36.0` | `zan toolchain uninstall v4.36.0` |
| `lake new hello` | `zan new hello`, or as before |
| `lake exe cache get` | The same |
| Add a `require` to `lakefile.toml`, then `lake update` | `zan add batteries` |
| Delete the `require`, then `lake update` | `zan remove batteries` |
| `lake update` | `zan update --lake-compat`, or as before |
| `elan toolchain gc` | `zan gc` |

zan also has `zan tree` and `zan why`, which show the libraries of a project and why each one is there. See [Add a library](/docs/guides/dependencies).

## Which one runs?

Both programs provide `lean` and `lake`. Your terminal runs the one it finds first:

```console
$ command -v lean
/home/ada/.local/bin/lean
```

If you see `.elan` in the path, elan comes first. Move the `export PATH` line of zan to the end of your `~/.bashrc` or `~/.zshrc`, and open a new terminal.

## Go back

[Remove zan](/docs/guides/update-and-uninstall#remove). elan takes over again, and your projects need no change.

## Good to know

zan installs Lean 4.20 and newer. For an older version, install it with elan, and zan will use it.

The first time, zan downloads Mathlib again, even if you have it from elan. zan keeps its own copy.
