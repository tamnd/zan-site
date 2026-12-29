---
title: Commands
description: The zan commands on one page.
---
Add `--help` to any command to see all its options. zan also lists commands that are planned for later releases. Those stop with a message that says so.

## Projects

| Command | What it does |
| --- | --- |
| `zan new <name>` | Create a project in a new folder |
| `zan new --mathlib <name>` | Create a project with Mathlib |
| `zan init` | Make the current folder a project |
| `zan build` | Check that Lake won't compile Mathlib, then run `lake build` if there is something to build. See [Use Mathlib](/docs/guides/mathlib#build-with-zan-build) |
| `zan build --allow-build=<name>` | The same, but let Lake compile this library |
| `zan build -j <n>` | Run about this many Lean processes at the same time |
| `zan build --fail-fast` | Stop at the first module that fails |
| `zan build --timings` | Also write a report of the times. See [See where the time goes](/docs/guides/build-and-test#see-where-the-time-goes) |
| `zan build --engine auto` | Preview: build without Lake when zan can do it. See [The build engine](/docs/guides/build-engine) |
| `zan run [name] [arguments]` | Build a program of the project and run it. See [Run a program](/docs/guides/build-and-test#run-a-program) |
| `zan test` | Check the build of the test driver, then run `lake test`, and then the drivers in `zan.toml`. See [Build, run and test](/docs/guides/build-and-test#test) |
| `zan test <driver>` | Run only this test driver |
| `zan lint` | Check the build of the lint driver, then run `lake lint` |
| `zan check` | Check the build, then run `lake check`, which checks the proofs in a sandbox |
| `zan watch` | Preview: build again each time you save a file. See [Build, run and test](/docs/guides/build-and-test#build-each-time-you-save) |
| `zan cache get` | Download the finished build of Mathlib |
| `zan cache get --needed` | Download only the part of Mathlib that the project imports, for CI |
| `zan cache stage <mappings> <folder>` | Copy the build files that a mappings file of `lake build -o` names from Lake's cache to a folder, as `lake cache stage` does |
| `zan cache unstage <folder>` | Copy them from the folder back into Lake's cache, as `lake cache unstage` does. zan checks each file and stops at a damaged one |
| `zan cache put <mappings>` | Upload build files to an S3 cache service, as `lake cache put` does |
| `zan cache put-staged <folder>` | The same, from a folder that `zan cache stage` made |

`zan new` makes a library and a program. Choose something else with `--template`: `lib` for a library only, `exe` for a program only.

## Libraries

| Command | What it does |
| --- | --- |
| `zan add <name>` | Add a library to `lakefile.toml` and download it |
| `zan add <name> --rev <version>` | Add this version of a library |
| `zan remove <name>` | Remove a library |
| `zan outdated` | Show the libraries that have newer versions |
| `zan update` | Update the libraries, as `lake update` does |
| `zan update <name>` | Update one library |
| `zan update --dry-run` | Show what `zan update` would change |
| `zan update <name> --promote` | Add a `require` for a library that another library chooses |
| `zan update --resolver pubgrub` | Preview: choose the versions in another way, which also looks at what each library needs |
| `zan upgrade` | Move the project to the newest Mathlib and its version of Lean |
| `zan tree` | Show the libraries and the libraries they use |
| `zan tree --toolchains` | Also show the Lean version that each one asks for |
| `zan why <name>` | Show why a library is in the project |

To give your own library a new version:

| Command | What it does |
| --- | --- |
| `zan publish` | Check, build and test the library, then push the tag of its version. See [Publish a library](/docs/guides/publish) |
| `zan publish --dry-run` | Do all the checks and push nothing |

With a `lakefile.lean`, `zan add` and `zan remove` show the line to change and change nothing. See [Add a library](/docs/guides/dependencies).

## Sync

| Command | What it does |
| --- | --- |
| `zan sync` | Make the project match `lake-manifest.json` |
| `zan sync --locked` | The same, but stop if the manifest doesn't match the lakefile |
| `zan sync --check` | Check that this computer has all that the project needs, without the network |
| `zan sync --check --hashes` | The same, and check that no file of the libraries or of the Mathlib build has changed |
| `zan lock` | Write `lake-manifest.json` again after you edit the lakefile |
| `zan lock --check` | Check that `lake-manifest.json` matches the lakefile |

See [Sync a project](/docs/guides/sync).

## No network

| Command | What it does |
| --- | --- |
| `zan pack <file>` | Write one file with all that a computer with no network needs to open the project. See [A computer with no network](/docs/guides/offline) |
| `zan pack <file> --platform <list>` | The same, for other systems, such as `linux-x86_64,windows-x86_64` |
| `zan pack import <file>` | Load such a file on the computer with no network |
| `zan sync --offline` | Then make the project match `lake-manifest.json`, without the network |
| `zan vendor [folder]` | Copy the source of the libraries into the project and build from there. See [Keep the libraries in your repository](/docs/guides/vendor) |
| `zan vendor --check` | Check that the copies match `lake-manifest.json` and that nobody edited them |
| `zan export nix` | Write a Nix file that builds the project with no network. See [Build with Nix](/docs/guides/nix) |
| `zan export nix --check` | Check that the Nix file still matches the project |

## Tools

| Command | What it does |
| --- | --- |
| `zan tool run repl` | Run the [REPL](https://github.com/leanprover-community/repl) of leanprover-community for the version of Lean of the project. The first run builds it, which needs the network and can take some minutes |
| `zan tool run repl@<version>` | Run another version of it, such as `repl@v4.37.0` |
| `zan pool` | Answer Lean commands from a program, with several copies of Lean that have their imports loaded. See [Check many proofs](/docs/guides/pool) |
| `zanx <owner>/<repo>` | Build a Lean tool from GitHub and run it. `zanx` is short for `zan tool run` |
| `zanx <owner>/<repo>@<version>` | The same, for a tag or a commit |
| `zanx --exe <name> <owner>/<repo>` | Choose the program, if the repository has more than one |

To build a tool, Lake runs code from its repository on your computer. So zan first shows you the repository and the exact commit, and asks. It asks once for each commit. In a script, `--yes` answers the question.

## Lean versions

| Command | What it does |
| --- | --- |
| `zan toolchain list` | Show the versions you have and the newest ones |
| `zan toolchain show` | Show the version in use here, and why |
| `zan toolchain install <version>` | Install a version |
| `zan toolchain uninstall <version>` | Remove a version |
| `zan toolchain default <version>` | Set the version to use outside projects |
| `zan toolchain pin <version>` | Set the version of this project |
| `zan toolchain which <program>` | Show where a program is, such as `lean` |

## Disk space

| Command | What it does |
| --- | --- |
| `zan cache size` | Show how much space zan uses |
| `zan gc --dry-run` | Show what `zan gc` would remove |
| `zan gc` | Remove the versions of Lean and the downloads that no project uses |
| `zan gc --keep-days <days>` | Keep what was used in the last days, not the last 30 |
| `zan cache dir` | Show where zan keeps its files |
| `zan cache clean` | Remove everything zan downloaded |

## zan itself

| Command | What it does |
| --- | --- |
| `zan self update` | Update zan. See [Update or remove zan](/docs/guides/update-and-uninstall) |
| `zan self install` | Make the `lean` and `lake` commands next to zan, and `elan` if elan isn't installed |
| `zan self install --as-elan` | Also take the place of elan, so that VS Code uses zan. See [Set up VS Code](/docs/guides/vscode#if-you-also-have-elan) |
| `zan elan restore` | Give the names that `--as-elan` took back to elan |
| `zan self uninstall` | Remove zan |

## Help

| Command | What it does |
| --- | --- |
| `zan doctor` | Check your setup and suggest fixes, such as a changed file of Lean |
| `zan doctor --network` | Also check that zan can reach each server it downloads from |
| `zan doctor --deep` | Also check the files in the store for damage |
| `zan plan [target]` | Show what `lake build` would build, without running it. See [Why did Lean rebuild that?](/docs/guides/rebuilds#see-what-lake-build-would-do) |
| `zan why-rebuild <module>` | Show why `lake build` builds a module again. See [Why did Lean rebuild that?](/docs/guides/rebuilds#ask-why-one-file-builds) |
| `zan help <command>` | Explain a command |
| `zan help <code>` | Explain an error code |
| `zan --version` | Show the version of zan |

## Options for every command

| Option | What it does |
| --- | --- |
| `-q` | Print less |
| `-v` | Print more |
| `-C <folder>` | Run in another folder |
| `--offline` | Don't use the internet |
| `--locked` | Stop if the command would change `lake-manifest.json` or `lean-toolchain` |
| `--frozen` | Use `lake-manifest.json` as it is, without checking it against the lakefile, and never write it |
| `--mirror NAME=URL` | Download from a mirror. See [Use a mirror](/docs/guides/mirror) |
| `--json` | Print output for scripts |

## Tab completion

zan can complete its commands when you press Tab. For Bash:

```sh
mkdir -p ~/.local/share/bash-completion/completions
zan generate-shell-completion bash > ~/.local/share/bash-completion/completions/zan
```

It also supports `zsh`, `fish`, `powershell`, `nushell` and `elvish`.
