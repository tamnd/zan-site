---
title: Containers and shared computers
description: Use one built Mathlib for many projects, in container images, sandboxes and classrooms.
---
Mathlib and its build take about 7 GB. On a server with many projects, or in a container for each student or each proof, you want that once and not once per project. zan has ready images for this, and a setting for your own computers.

## The images

There are two images for each of the three newest Mathlib releases, for x64 and ARM:

| Image | What is in it |
| --- | --- |
| `ghcr.io/tamnd/zan:lean-v4.37.1` | zan and Lean |
| `ghcr.io/tamnd/zan:mathlib-v4.37.1` | zan, Lean, Mathlib with its build, and the REPL for `zan pool` |

The image with Lean is a download of 1 GB. The one with Mathlib is 3.3 GB to download and takes about 15 GB on disk.

To start a project that uses the Mathlib of the image:

```sh
mkdir demo
cd demo
docker run --rm -v "$PWD:/work" ghcr.io/tamnd/zan:mathlib-v4.37.1 \
  sh -c 'cp /opt/mathlib/lakefile.toml /opt/mathlib/lean-toolchain /opt/mathlib/lake-manifest.json .'
```

Add a file `Work.lean` next to them:

```lean
import Mathlib

example (a b : ℝ) : (a + b) ^ 2 = a ^ 2 + 2 * a * b + b ^ 2 := by ring
```

And build it. This works with no network, with a read-only container and as a user that isn't root:

```sh
docker run --rm --network none --read-only --tmpfs /tmp --user "$(id -u):$(id -g)" \
  -v "$PWD:/work" ghcr.io/tamnd/zan:mathlib-v4.37.1 zan build
```

The project has no copy of Mathlib. It has only its own build files.

To check many proofs in one container, use [`zan pool`](/docs/guides/pool):

```sh
docker run --rm -i --network none -v "$PWD:/work" ghcr.io/tamnd/zan:mathlib-v4.37.1 \
  zan pool --import Mathlib
```

## Share Mathlib on one computer

You don't need containers for this. Prepare one project in a folder that everybody can read:

```sh
cd /srv/lean
zan new shared --mathlib
cd shared
lake build Mathlib
```

The last command compiles nothing. Lake writes a few small files next to the Mathlib files the first time, and the other users can't do that for you.

Then give each user its address, for example in `/etc/profile.d/zan.sh`:

```sh
export ZAN_SHARED_PACKAGES=/srv/lean/shared
```

From now on, each project takes Mathlib and the other libraries from there when it has the same version of Lean and the same commits. If one of them differs, zan says which one and downloads the libraries as usual. So a project never gets another Mathlib than the one in its `lake-manifest.json`.

Nobody but you needs write access to the folder.

To turn it off for one command, give an empty value:

```sh
ZAN_SHARED_PACKAGES= zan sync
```

## Move to a new Mathlib

Don't update the shared project in place, because the projects of other people still need the old one. Make a second folder with the new Mathlib, and change the setting when the class or the lab moves on.

## Good to know

- `zan doctor` in such a container gives a warning that the store is read-only. That is as it should be.
- A program that imports Mathlib and that you compile with `lean_exe` needs some extra files next to the Mathlib files. In a read-only folder Lean can't write them, and the build stops.
