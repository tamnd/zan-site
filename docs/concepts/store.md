---
title: The store
description: How zan keeps toolchain files once, by content, and links them into place.
status: available
---
The store is the directory where zan keeps the data it downloads. It is `~/.cache/zan` by default. `ZAN_CACHE_DIR` or `--cache-dir` moves it. See [Files and directories](/docs/reference/files) for the rules on each platform.

## Objects

zan keeps each file once, under the BLAKE3 hash of its content. For a file with the bytes $c$, the name of the object is

$$
\text{id}(c) = \text{BLAKE3}(c)
$$

written as 64 hex digits. The first two digits are the directory:

```console
$ ls ~/.cache/zan/objects-v1/00 | head -3
00061e69b66b20ca3d7efcf4d2057a4e63b4573e13f9b47a33d15386aa81b1fc
000af829f4582cc9c9d6a436f3c653ff972d2ff1eb7ac37d209aea3be0506df3
000ef26496a7f09b70432adb490cdb32e34bfdf5f721322ee3b713ed4e8114b7
```

An executable file has the suffix `.x`, so that the same bytes with and without the executable bit are two objects. Objects are read-only.

## Toolchains are links

An installed toolchain is a normal directory in `toolchains-v1`. Each file in it is a hard link to an object:

```console
$ stat -c "%h %n" ~/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/bin/lean
2 /home/ada/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/bin/lean
```

The link count is 2: one name in the toolchain and one in `objects-v1`. Lean, Lake and your editor see normal files.

When two toolchains have a file with the same content, both link to the same object. Let $T_1, \dots, T_n$ be the sets of objects of the installed toolchains. The store then uses

$$
\sum_{o \,\in\, T_1 \cup \dots \cup T_n} |o| \;\le\; \sum_{i=1}^{n} \sum_{o \,\in\, T_i} |o|
$$

bytes. In a test, Lean 4.38.0-rc2 shared 247.2 MiB with 4.37.1:

```console
$ zan toolchain install beta
Downloading leanprover/lean4:v4.38.0-rc2 (653.1 MiB)
Installed leanprover/lean4:v4.38.0-rc2 in 37.9s (3.4 GiB; 247.2 MiB shared)
```

Releases that are close together share more. `zan cache get --lake` keeps the build artifacts that it downloads as objects too, and links them into the Lake cache. See [zan cache get](/docs/guides/cache-get).

## How an install stays safe

1. zan takes a lock for the toolchain. A second process that installs the same toolchain waits.
2. It downloads the archive and checks the size and the SHA-256 from the catalogue while it reads.
3. It extracts the files into `tmp/`, hashes each file and links it into `objects-v1`.
4. It checks the tree of the files against the catalogue, if the catalogue has one.
5. It writes a receipt, `.zan-toolchain`, and moves the directory into `toolchains-v1` with one rename.

If a step fails, nothing is left in `toolchains-v1`. The receipt records the name, the tree, the number of files and the size:

```console
$ cat ~/.cache/zan/toolchains-v1/leanprover--lean4---v4.37.1/.zan-toolchain
zan-toolchain 1
name leanprover/lean4:v4.37.1
tree d085776aeb9255ad727092813d9280a22936706ddf150a326a7f05c8c3667cf1
files 18711
bytes 3484985473
```

## Trees

A tree lists the files of a directory: the type, the path and the object id of each entry. Trees are in `trees-v1`. The id of a tree is the BLAKE3 hash of its text form:

```console
$ head -4 ~/.cache/zan/trees-v1/d085776aeb9255ad727092813d9280a22936706ddf150a326a7f05c8c3667cf1.tree
f LICENSE ad895b7f6d3df51a4e718a9d14516eb3de4dd299242746adfd3fcf4cbbc4e9fc
f LICENSES cfa8105bdec1d6f5fe910afb183fa5488728c1e9d8b8bd9bb587333f0d9d0435
d bin 
x bin/beam-daemon a2482f07cf983f2e4749cb050cffe674b327290f2ec99e6f53f185bfa09961b1
```

`f` is a file, `x` is an executable file and `d` is a directory.

## Remove data

`zan toolchain uninstall` removes the toolchain directory. The objects stay until `zan gc`, which is [planned for v0.1](/docs/guides/disk-space). The store also has a `CACHEDIR.TAG` file, so backup tools that know the tag skip the store.
