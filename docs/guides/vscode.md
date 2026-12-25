---
title: Set up VS Code
description: Use zan with VS Code and the Lean 4 extension.
---
VS Code with the Lean 4 extension is the usual way to write Lean. It shows errors as you type, and what is left to prove at each step.

1. Install [VS Code](https://code.visualstudio.com).
2. Install the [Lean 4 extension](https://marketplace.visualstudio.com/items?itemName=leanprover.lean4).
3. Open a terminal in your project and start VS Code from there:

```sh
cd hello
code .
```

4. Open a `.lean` file. Click at the end of a line in a proof, and the panel on the right shows the current goal.

The extension runs the `lean`, `lake` and `elan` commands. zan answers all three, so there are no settings to change. On a computer without elan, the installer of zan also makes the `elan` command:

```console
$ elan --version
elan 4.5.0 (zan {{version}})
```

## If you also have elan

When elan is installed, zan doesn't change it, and VS Code keeps using elan. To let VS Code use zan instead, run:

```sh
zan self install --as-elan
```

zan puts itself at the names in `~/.elan/bin` and keeps the files of elan. `zan elan restore` gives them back. On Linux and macOS, the installer can do the same when you install zan:

```sh
curl -LsSf https://zan.tamnd.com/install.sh | sh -s -- --as-elan
```

If you installed zan 0.0.10 or older, run `zan self install` once after the update, so that zan makes `elan` too.

## Open the project folder

Always open the folder that contains `lean-toolchain`, not a single file or a folder above it. Otherwise the extension can't tell which version of Lean to use, and imports fail.

## If the extension can't find Lean

Close all VS Code windows and start it from a terminal with `code .` again. VS Code only sees changes to your terminal setup after a restart.

To see what the extension found, press Ctrl+Shift+P (Cmd+Shift+P on a Mac) and run **Lean 4: Troubleshooting: Show Setup Information**.

## If the first file is slow

A file that imports Mathlib needs the finished build. Run `lake exe cache get` in the project, then use **Lean 4: Server: Restart File**.

## Lean's own files are read-only

Go to Definition can open a file of Lean itself, such as `Init/Data/Nat/Basic.lean`. zan keeps these files read-only, because all your projects share them. If you type in such a file and save, VS Code says:

```
Failed to save 'Basic.lean': File is read-only. Select 'Overwrite' to attempt to make it writeable.
```

Don't select **Overwrite**. It changes the file in zan's store, and every version of Lean that has the same file gets the change. To stop VS Code from taking any typing in these files, add this to your VS Code settings:

```json
"files.readonlyFromPermissions": true
```

If you already selected **Overwrite**, run `zan doctor`. It finds the changed file and tells you how to put it back:

```
  ! toolchains: leanprover/lean4:v4.37.1: a source file of Lean changed: ~/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/src/lean/Init/Data/Nat/Basic.lean
      fix: `zan toolchain install leanprover/lean4:v4.37.1` puts the right content back
```

When more versions of Lean have the file, the `fix:` line names all of them. Run that command:

```console
$ zan toolchain install leanprover/lean4:v4.37.1
Downloading leanprover/lean4:v4.37.1 (630.6 MiB)
Put back 1 changed source file of leanprover/lean4:v4.37.1
```
