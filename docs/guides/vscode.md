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

The extension uses the `lean` and `lake` commands from zan. There are no settings to change.

## Open the project folder

Always open the folder that contains `lean-toolchain`, not a single file or a folder above it. Otherwise the extension can't tell which version of Lean to use, and imports fail.

## If the extension can't find Lean

Close all VS Code windows and start it from a terminal with `code .` again. VS Code only sees changes to your terminal setup after a restart.

To see what the extension found, press Ctrl+Shift+P (Cmd+Shift+P on a Mac) and run **Lean 4: Troubleshooting: Show Setup Information**.

## If the first file is slow

A file that imports Mathlib needs the finished build. Run `lake exe cache get` in the project, then use **Lean 4: Server: Restart File**.
