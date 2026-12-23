---
title: Fix a problem
description: Let zan check your setup, and find answers to common problems.
---
Start here:

```sh
zan doctor
```

It checks your setup and prints one line for each check. When something is wrong, the line below it starts with `fix:` and tells you what to do.

## `lean` or `lake` is not found

Your terminal doesn't know where zan is. Open a new terminal first. If that doesn't help, check the `PATH` step on the [install page](/docs/installation).

## The wrong version of Lean runs

```sh
zan toolchain show
```

This tells you which version is in use and which file decided it. If zan is right but `lean --version` says something else, another program provides `lean`. See [Which one runs?](/docs/guides/elan#which-one-runs)

## Lake builds all of Mathlib

Stop it with Ctrl+C and run `lake exe cache get`. See [Use Mathlib](/docs/guides/mathlib#if-lake-starts-to-build-mathlib).

## Lake builds a module again

Ask zan why. Give the name of the module, as you write it after `import`:

```console
$ zan why-rebuild Planproj.Basic
Planproj.Basic rebuilds because the option maxRecDepth is new
  recorded: (not set)
  current: 600
```

Here someone added `maxRecDepth = 600` to the lakefile. zan names one cause: the version of Lean, the source file, or an option. When the cause is in a module that this one imports, it shows the chain:

```console
$ zan why-rebuild Planproj.A
Planproj.A may rebuild because an import may change:
  Planproj.B may rebuild because an import may change:
    Planproj.C rebuilds because its source file changed (Planproj/C.lean, modified 0 seconds ago)
      recorded: 53bd386f0d6ffcc4
      current: 5cfa38a0ae9b9fa3
```

[Why did Lean rebuild that?](/docs/guides/rebuilds) says more about what makes Lake build a file again. When nothing changed, it says `Planproj.Basic is up to date.` For a file that came from the Mathlib download, zan can say that it changed, but not which input. `zan why-rebuild` uses no network and changes nothing.

zan 0.0.10 knows how Lake works in Lean v4.32.0, v4.36.0, v4.37.0 and v4.38.0-rc2. With another version, it tells you that it can't answer:

```console
$ zan why-rebuild Planproj.Basic
zan does not know if Planproj.Basic rebuilds: zan does not compute traces for Lake v4.37.1
```

## `unknown module prefix 'Mathlib'`

The project doesn't have Mathlib yet, or you are in the wrong folder. Go to the folder with `lean-toolchain` and run `lake update`. If `lakefile.toml` doesn't mention Mathlib, [start a project that does](/docs/guides/mathlib).

## A download fails

Run the command again. If it still fails, check that zan can reach each server that it downloads from:

```sh
zan doctor --network
```

You get one line for each server, for example `releases.lean-lang.org answers (toolchains, 120 ms)`. A server that doesn't answer gets an error code that you can look up.

If you are behind a company proxy with its own certificate, tell zan where the certificate file is:

```sh
export ZAN_CA_BUNDLE=/path/to/certificate.pem
```

If your company or university has a mirror of the Lean downloads, see [Use a mirror](/docs/guides/mirror).

## `Library not loaded: @rpath/libLake_shared.dylib` on macOS

With zan 0.0.4 and older, `lake` sometimes stops with this message after zan installs a version of Lean. [Update zan](/docs/guides/update-and-uninstall#update), then run the command again. The first time you run `lake` or `lean` with zan 0.0.5 or later, it also repairs a version of Lean that an older zan installed.

If you can't update yet, run the command again. The next run usually works.

## The disk is full

See [Free disk space](/docs/guides/disk-space).

## Files in the store are damaged

A fault of the disk can change the files that zan keeps for you: the versions of Lean and the code of libraries. To check each file:

```sh
zan doctor --deep
```

This takes longer than `zan doctor`. It only reads and repairs nothing. When it finds a damaged file, the `fix:` line below says what to delete. Here the code of Batteries is damaged, and the project `hello` has the same file:

```console
$ zan doctor --deep
  ✗ store: 1 of 1 package packs have changed bytes: 18769424d1fbdc9c879be31a1c59d2f3aa5622b1; these packages have a damaged pack as a hard link: ~/hello/.lake/packages/batteries
      fix: delete ~/.cache/zan/git-v1/11ce37b35d63ade4/zan-packs/18769424d1fbdc9c879be31a1c59d2f3aa5622b1.pack with the .idx and .tags files of the same name, remove ~/hello/.lake/packages/batteries (save your own changes in each package first), then run `zan sync` in each project
```

If you changed files in the library in `.lake/packages`, copy them somewhere safe first. Then delete what the fix names, and let `zan sync` get the code again:

```console
$ cd ~/.cache/zan/git-v1/11ce37b35d63ade4/zan-packs
$ rm 18769424d1fbdc9c879be31a1c59d2f3aa5622b1.pack 18769424d1fbdc9c879be31a1c59d2f3aa5622b1.idx 18769424d1fbdc9c879be31a1c59d2f3aa5622b1.tags
$ rm -rf ~/hello/.lake/packages/batteries
$ cd ~/hello
$ zan sync
Synced 1 package with lake-manifest.json: checked out 1 package
```

Run `zan doctor --deep` again to see that the store is whole. When the fix names a folder to delete, delete it, and the next `zan sync` makes it again. For a damaged version of Lean, the fix tells you to delete the files and then run `zan toolchain uninstall` and `zan toolchain install` for that version.

## An error has a code

Errors from zan have a code such as `Z0501`. Ask zan about it, or look it up in the [list of codes](/docs/errors/):

```sh
zan help Z0501
```

## Ask for help

Run `zan doctor --report`. It prints a summary of your setup without your name, your folders or any passwords. Paste it into a [new issue](https://github.com/tamnd/zan/issues) and describe what happened.

For questions about Lean itself, the [Lean Zulip chat](https://leanprover.zulipchat.com) is friendly to beginners.
