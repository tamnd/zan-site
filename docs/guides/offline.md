---
title: A computer with no network
description: Move a project with Mathlib to a computer that can't reach the internet.
---
Some computers can't download anything, for example in an exam room or behind a strict firewall. `zan pack` writes one file, a bundle, with all that such a computer needs to open a project: the versions of Lean, zan itself, the libraries of the project and the finished build of Mathlib. Carry the file over, for example on a USB stick, and load it there with `zan pack import`.

## Make the bundle

On a computer with network, go to the project and make sure that it has all its files:

```sh
zan sync
```

Then write the bundle. Name the systems of the other computers with `--platform`. Without it, the bundle is for a computer like this one:

```console
$ zan pack course.zanpack --platform linux-x86_64,windows-x86_64
Checking 9 Git packages
Checking 9,211 build files of Mathlib
Downloading zan {{version}} for linux-x86_64
Downloading zan {{version}} for windows-x86_64
Downloading leanprover/lean4:v4.37.1 for linux-x86_64 (630.6 MiB)
Downloading leanprover/lean4:v4.37.1 for windows-x86_64 (656.3 MiB)
Packed leanprover/lean4:v4.37.1 for linux-x86_64 and windows-x86_64 into /home/ada/course/course.zanpack (1.8 GiB)
Bundle id: ecd06610f3e8cf504411fd540619e3c41d75d3462e1064f30600a977e941c7ba
A computer with no zan can take it out of the file: `tar -xf course.zanpack zan/linux-x86_64/zan`
note: the build files in the bundle are only as trustworthy as this computer and you. Give the bundle id to the other person in another way than the bundle
note: the bundle has no build files of course, so Lake builds it from source
```

The names are `linux-x86_64`, `linux-aarch64`, `macos-x86_64`, `macos-aarch64` and `windows-x86_64`. Put commas between them.

At the end, `zan pack` prints the bundle id. Send the id in another way than the bundle, for example in a message, so that the other side can check that they have the right file.

The bundle has no file of the project itself. Copy the project in the usual way, for example with `git clone` or a zip file.

`zan pack` stops when:

- The project doesn't match its lakefile or `lake-manifest.json`. Run `zan sync` and try again.
- Mathlib needs a version of Lean before v4.30.0.
- A library keeps files in Git LFS.

The bundle shows the address of each library. If one comes from a private server, the other side can see its name.

## Get zan out of the bundle

If the other computer has no zan yet, take it out of the bundle first. The bundle is a tar file, and Linux, macOS and Windows all have `tar`:

```sh
tar -xf course.zanpack zan/linux-x86_64/zan
```

On a Mac with Apple silicon, the name is `zan/macos-aarch64/zan`. On Windows, it is `zan/windows-x86_64/zan.exe`.

Put it in a folder on your `PATH` and let it make the commands `lean` and `lake` next to it. On Linux and macOS, `~/.local/bin` is the usual folder:

```console
$ mkdir -p ~/.local/bin
$ mv zan/linux-x86_64/zan ~/.local/bin/
$ ~/.local/bin/zan self install
Made 9 proxies in ~/.local/bin: zanx, lean, lake, leanc, leanmake, leanchecker, lean-beam, lean-beam-mcp, elan
~/.local/bin is not on PATH. To add it, add this line to ~/.bashrc and open a new shell: `export PATH="/home/ada/.local/bin:$PATH"`
```

`zan self install` uses no network. If the folder is not on your `PATH` yet, it prints the line to add to your shell profile. On Windows, it prints a PowerShell command that does the same.

## Load the bundle

On the computer with no network, run:

```console
$ zan pack import course.zanpack
Reading /home/ada/course.zanpack: leanprover/lean4:v4.37.1 for linux-x86_64 and windows-x86_64, made by zan {{version}}
Bundle id: ecd06610f3e8cf504411fd540619e3c41d75d3462e1064f30600a977e941c7ba
note: the build files in a bundle are only as trustworthy as the person who made it. Ask that person for the bundle id, in another way than you got the bundle, and stop if it is not the same
Installed leanprover/lean4:v4.37.1 in 22.9s (3.2 GiB; 170.6 KiB shared)
Checking the build files of Mathlib
Added 9 Git packages and 9,211 Mathlib build files to the store
Run `zan sync --offline` in the project to use it
```

Compare the bundle id that it prints with the one that you got from the person who made the bundle. If they differ, the file isn't the one that was sent, so don't build with it.

zan checks the versions of Lean against its own list, and the code of each library against its commit. It can't check that the build of Mathlib comes from the code of Mathlib, so the build is only as trustworthy as the person who made the bundle. zan never runs a program from the bundle.

If the import stops halfway, run it again. It goes on from where it stopped.

The build of Mathlib goes into the store of zan. Every one of your projects with the same version of Mathlib uses it, not only the project that you copied.

Then go to the project and build it:

```console
$ zan sync --offline
Got the Mathlib cache for 9,211 modules in 25.6s: unpacked 9,211 files
Building the probe of zan for v4.37.1, once for this toolchain, so that the editor gets the answer of zan
Built the probe in 2.1s
Synced 9 packages with lake-manifest.json: checked out 9 packages
$ zan build
✔ [3/7] Built Course.Basic (126ms)
✔ [5/7] Built Course (119ms)
Build completed successfully (7 jobs).
```
