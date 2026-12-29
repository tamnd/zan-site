---
title: What zan checks
description: What zan checks in the files it downloads, what it can't check, and how to be sure of a proof.
---
A Lean project uses files from many places: Lean itself, the libraries and the finished build of Mathlib. This page says how zan checks each of them, and what is left for you to decide.

## Lean

Each zan knows the releases of Lean that existed when it was made, with the SHA-256 checksum of each download. It installs a download only if the checksum is the same. A changed file is never installed, whether it comes from GitHub, a mirror or a USB stick.

## Libraries

`lake-manifest.json` names one Git commit for each library. zan gets exactly that commit, and Git computes the name of a commit from its content. So once the manifest is in your repository, everyone gets the same code.

When you add or update a library, zan asks its server for the newest commit, and it can't know whether that commit is good. Look at the change in `lake-manifest.json` before you commit it.

## The finished build of Mathlib

zan gets the same files from the same server as `lake exe cache get`, over an encrypted connection. After it unpacks them, it compares each one with the hash that comes with it, and downloads damaged files again.

That finds damage. It doesn't find a wrong file that someone made on purpose, because the hash comes from the same place as the file. So you trust the Mathlib server, as you do without zan. The same goes for the finished builds of other libraries.

## Projects contain programs

A `lakefile.lean` is a Lean program, and Lean files can run code while Lean checks them. zan runs the `lakefile.lean` of a project and of its libraries to read their settings, as Lake does. Opening the project in VS Code runs its code too.

Treat a Lean project from a stranger like any other program from a stranger. A container or a virtual machine is a good place for it.

## Be sure of a proof

`zan check` builds the project in a sandbox and sends the result through the kernel of Lean, the part that checks proofs. It stops at axioms that aren't standard ones. This is Lake's own check, `lake check`, and zan adds nothing to it. [Build, run and test](/docs/guides/build-and-test) shows how to use it.

A normal build, with zan or with Lake, doesn't check the proofs of Mathlib again.

## zan itself

The installer has the checksum of the download in it. `zan self update` also checks the signature of the release. [SECURITY.md](https://github.com/tamnd/zan/blob/main/SECURITY.md) shows how to check a download yourself.

Nobody outside the project has reviewed the security of zan yet. We want that done before 1.0.

## Report a problem

If you find a security problem, please don't open a public issue. Use the [private form on GitHub](https://github.com/tamnd/zan/security/advisories/new).
