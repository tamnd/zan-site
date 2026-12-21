---
title: Installation
description: Build zan from source with cargo, make the proxy links and put them on PATH.
status: available
---
There is no installer yet. To get the features on these pages, build zan from the main branch with cargo. The build took between 5 and 7 minutes on a 4-core machine.

> [!NOTE]
> The v0.0.2 release archives on GitHub only show help, error codes and completions. Do not use them with these docs. Installers and `zan self update` are [planned for v0.1](/docs/guides/update-and-uninstall).

## Requirements

- Rust 1.98 or newer. Get it from [rustup.rs](https://rustup.rs). Check your version with `cargo --version`.
- Linux or macOS. zan also builds on Windows, but the fast `lake env` and `lake setup-file` paths work on Linux and macOS only.
- About 3.5 GB of free disk for each Lean toolchain.

## Build and install zan

This command builds zan from the main branch and puts the binary in `~/.local/bin`:

```sh
cargo install --git https://github.com/tamnd/zan zan --locked --root ~/.local
```

The output ends with these lines:

```console
    Finished `release` profile [optimized] target(s) in 6m 22s
  Installing /home/ada/.local/bin/zan
   Installed package `zan v0.0.2 (https://github.com/tamnd/zan#8a9892a6)` (executable `zan`)
```

If you leave out `--root ~/.local`, cargo puts the binary in `~/.cargo/bin`. The rest of this page uses `~/.local/bin`. Use your directory if it is different.

Check the binary:

```console
$ ~/.local/bin/zan --version
zan 0.0.2
```

The version stays 0.0.2 until the next release.

## Make the proxy links

zan does what its file name tells it to do. When you start it as `lean`, it runs `lean` from the correct toolchain. When you start it as `lake`, it runs Lake. So you make a link with each name:

```sh
cd ~/.local/bin
for tool in lean lake leanc leanchecker; do ln -sf zan "$tool"; done
```

```console
$ ls -l ~/.local/bin
total 7180
lrwxrwxrwx 1 ada ada       3 Dec 22 00:14 lake -> zan
lrwxrwxrwx 1 ada ada       3 Dec 22 00:14 lean -> zan
lrwxrwxrwx 1 ada ada       3 Dec 22 00:14 leanc -> zan
lrwxrwxrwx 1 ada ada       3 Dec 22 00:14 leanchecker -> zan
-rwxrwxr-x 1 ada ada 7348248 Dec 22 00:13 zan
```

Use symbolic links. When you build zan again, cargo replaces the `zan` file, and symbolic links follow the new file. Hard links keep the old binary.

An `elan` link is optional. It answers the few elan commands that the VS Code extension runs. Read [Use zan next to elan](/docs/guides/elan#the-elan-proxy) before you make it.

## Put the directory on PATH

The directory with the links must come before `~/.elan/bin` on `PATH`. Add this line to `~/.bashrc`, `~/.zshrc` or the file for your shell:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Open a new terminal and make sure that the shell finds the links:

```console
$ command -v lean
/home/ada/.local/bin/lean
```

If you see `~/.elan/bin/lean`, the elan directory comes first. Move the `export` line to the end of the file.

## Windows

On Windows, cargo puts `zan.exe` in the `bin` directory of the `--root` that you give. Make a hard link for each proxy in the same directory, in PowerShell:

```ps1
foreach ($tool in "lean", "lake", "leanc", "leanchecker") {
  New-Item -ItemType HardLink -Path "$tool.exe" -Target zan.exe -Force
}
```

A hard link keeps the old binary when cargo replaces `zan.exe`. Make the links again after each build.

## Update zan

Run the same `cargo install` command again. cargo builds the newest commit of the main branch and replaces the binary. The symbolic links stay correct.

## Remove zan

Remove the binary, the links and the data of zan:

```sh
rm ~/.local/bin/{zan,lean,lake,leanc,leanchecker}
rm -rf ~/.cache/zan ~/.config/zan
```

`~/.cache/zan` holds the toolchains that zan installed. `~/.config/zan` holds the default toolchain and the overrides. If you set `ZAN_CACHE_DIR` or `ZAN_CONFIG_DIR`, remove those directories instead. Each project also has a `.lake/zan` directory with records. You can remove it or keep it.

If you made the `elan` link, remove it too with `rm ~/.local/bin/elan`. The commands of zan never write to `~/.elan`, so your elan setup stays as it was. Only `elan default` and `elan override` through the link change `~/.elan/settings.toml`, and those changes stay.

## Next step

Follow [First steps](/docs/first-steps) to install a toolchain and build a project.
