---
title: Build with Nix
description: Write a Nix file that builds your Lean project with the same Lean and the same libraries.
---
If you use [Nix](https://nixos.org), zan can write the file for you. It pins Lean, zan, each library and the finished build of Mathlib, so Nix builds your project in its sandbox with no network.

## Write the file

Run this in the project:

```sh
zan export nix
```

zan writes `zan.nix`. Commit it, and build the project:

```sh
nix-build zan.nix
```

The result has the executables of the project in `bin` and the compiled Lean files in `lib/lean`.

In a flake, use the file as a package:

```nix
packages.x86_64-linux.default = import ./zan.nix { pkgs = nixpkgs.legacyPackages.x86_64-linux; };
```

## After an update

When you change the version of Lean or a library, write the file again:

```sh
zan update mathlib
zan export nix
```

To see in CI that nobody forgot it:

```sh
zan export nix --check
```
