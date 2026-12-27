---
title: Coming from elan and Lake
description: Move from elan and Lake to zan. Your projects need no change.
---
elan installs Lean, and Lake builds projects and gets their libraries. zan replaces elan, and adds commands for the libraries next to Lake. `lean`, `lake` and your projects work as before, and you can keep elan installed.

## Move to zan

1. [Install zan](/docs/installation), and open a new terminal.
2. Check that the terminal runs the `lean` of zan:

   ```console
   $ command -v lean
   /home/ada/.local/bin/lean
   ```

   If you see `.elan` in the path, see [Which one runs?](#which-one-runs)
3. In each project, run `lake build` as before. If the project uses Mathlib, run `zan cache get` first.

That's all. There is nothing to convert. zan finds the versions of Lean that elan installed, and doesn't download them again. Your elan default and overrides still count. zan never deletes anything that belongs to elan.

## What stays the same

- `lean`, `lake` and the `lean-toolchain` file.
- `lakefile.toml`, `lakefile.lean` and `lake-manifest.json`. zan writes them in the format of Lake.
- VS Code and the Lean extension. With elan installed, VS Code keeps using elan until you run `zan self install --as-elan`. See [Set up VS Code](/docs/guides/vscode#if-you-also-have-elan).
- Your colleagues and your CI. They don't need zan, because the project files are the same with zan, elan and Lake.

## elan commands

| With elan | With zan |
| --- | --- |
| `elan toolchain install stable` | `zan toolchain install stable` |
| `elan toolchain list` | `zan toolchain list` |
| `elan default stable` | `zan toolchain default stable` |
| `elan show` | `zan toolchain show` |
| `elan which lean` | `zan toolchain which lean` |
| `elan override set v4.37.1` | `zan toolchain pin --override v4.37.1` |
| `elan toolchain uninstall v4.36.0` | `zan toolchain uninstall v4.36.0` |
| `elan toolchain gc` | `zan gc` |
| `elan self update` | `zan self update` |

## Lake commands

Keep using `lake exe` and the other commands that run code. `lake build` and `lake test` work too. On Linux and macOS, `lake build` run through zan first checks that Lake won't compile Mathlib, and `zan build` and `zan test` do this everywhere. For the libraries of a project, zan has its own commands:

| With Lake | With zan |
| --- | --- |
| Add a `require` to `lakefile.toml`, then `lake update` | `zan add batteries` |
| Delete the `require`, then `lake update` | `zan remove batteries` |
| `lake update` | `zan update` |
| `lake update batteries` | `zan update batteries` |
| `lake exe cache get` | `zan cache get` |

[Lake and zan](/docs/reference/lake) lists each Lake command.

## Which one runs?

Both programs provide `lean` and `lake`. Your terminal runs the one it finds first. If `command -v lean` shows `.elan` in the path, elan comes first. Move the `export PATH` line of zan to the end of your `~/.bashrc` or `~/.zshrc`, and open a new terminal.

## Go back

[Remove zan](/docs/guides/update-and-uninstall#remove). elan takes over again, and your projects need no change. If you ran `zan self install --as-elan`, `zan self uninstall` gives each file back to elan. To keep zan and give the names back, run `zan elan restore`.

## Good to know

zan installs Lean 4.20 and newer. For an older version, install it with elan, and zan will use it.

`lean` and `lake` work with all of these versions. zan's own commands, such as `zan add`, `zan sync` and `zan plan`, need a project with Lean 4.30 or newer. In an older project, `zan build`, `zan test`, `zan update` and `zan cache get` run Lake for you, and the others stop and tell you why.

The first time, zan downloads Mathlib again, even if you have it from elan. zan keeps its own copy.
