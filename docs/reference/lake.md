---
title: Lake and zan
description: Each Lake command, and the zan command to use for it.
---
With zan, every `lake` command works as before. For the commands that create a project or change its libraries, zan has its own command. For the others, keep using `lake`.

| Lake | zan |
| --- | --- |
| `lake new hello` | `zan new hello` |
| `lake new hello math` | `zan new --mathlib hello` |
| `lake init` | `zan init` |
| `lake update` | `zan update` |
| `lake update batteries` | `zan update batteries` |
| A `require` in `lakefile.toml`, then `lake update` | `zan add batteries` |
| Delete the `require`, then `lake update` | `zan remove batteries` |
| `lake exe cache get` | `zan cache get` |
| `lake build` | `lake build`, or `zan build` to stop before Lake compiles Mathlib (on Windows, it only warns) |
| `lake test` | `lake test` |
| `lake lint` | `lake lint` |
| `lake exe hello` | `lake exe hello` |
| `lake env` | `lake env` |
| `lake lean Main.lean` | `lake lean Main.lean` |
| `lake clean` | `lake clean` |
| `lake serve` | `lake serve` |
| `lake script run` | `lake script run` |
| `lake pack`, `lake unpack`, `lake upload` | The same |
| `lake translate-config` | `lake translate-config` |

These zan commands have no Lake command:

| zan | What it does |
| --- | --- |
| `zan outdated` | Show the libraries that have newer versions |
| `zan upgrade` | Move the project to the newest Mathlib and its version of Lean |
| `zan tree` | Show the libraries and the libraries they use |
| `zan why batteries` | Show why a library is in the project |
| `zan sync` | Make the project match `lake-manifest.json` |
| `zan lock --check` | Check that `lake-manifest.json` matches the lakefile |
| `zan plan` | Show what `lake build` would build |
| `zan why-rebuild Tour.Basic` | Show why Lake builds a module again |

`zan --help` also lists commands such as `zan test`. They are planned for later releases, and now stop with a message that says so.
