---
title: The build engine
description: Let zan build your project by itself, without Lake.
---
Normally `zan build` checks a few things and then starts Lake, which builds the project. zan can also do the build by itself. This is a preview, so you have to ask for it:

```sh
zan build --engine auto
```

With `auto`, zan does the build when it can. When it can't, Lake does it, and you don't have to do anything. To use it for every build in a terminal, set `ZAN_BUILD_ENGINE=auto`.

You can switch back at any time. zan writes the same files as Lake, in the same places. So Lake continues where zan stopped, and the other way around.

## Why use it

The engine watches how much memory Lean uses. Lake starts one Lean process for each CPU, and on a computer with many CPUs and little memory that can be too much. The engine starts a new Lean process only when there is room for it.

By default, a build can use 80% of the memory that is free. `--mem` sets another limit:

```sh
zan build --engine auto --mem 8GiB
```

`--mem 50%` works too, and so does the variable `ZAN_MEM`.

A single module can need more than the limit. zan then lets it run alone. It never stops a module that is running, because its work would be lost. If the system still stops a Lean process because there is no memory left, zan runs that module once more, alone.

Don't expect a shorter build. Almost all the time goes into Lean's own work, and that stays the same.

## Where it works

The engine runs on Linux, macOS and Windows, with Lean v4.35.0, v4.36.0, v4.37.0, v4.37.1 and v4.38.0-rc2. It builds libraries and programs.

If zan can't do a build, `-v` shows why. These always go to Lake for now:

- other versions of Lean
- the first build of a project that has no `lake-manifest.json` yet, because Lake writes this file
- static and shared libraries, and a project with `precompileModules`
- a project with its own build steps in `lakefile.lean`, such as `extern_lib` or a custom `target`
- a module that belongs to two libraries or programs with different settings

## Check a build with Lake

With `--verify-with-lake`, zan asks Lake after the build if there is anything left to do:

```console
$ zan build --engine auto --verify-with-lake
✔ Built Demo.Basic
✔ Built Demo
Build completed successfully: zan built 2 modules and 0 were up to date.
Lake agrees that all is up to date
```

If Lake would build something again, zan stops with [Z0208](/docs/errors/Z0208). Please [tell us](https://github.com/tamnd/zan/issues) when that happens.

## `auto` or `native`

There is also `--engine native`, which we use for tests. It builds in the same way as `auto`, with two differences: it always tells you when Lake takes over, and it looks at every module again when nothing changed. For your own work, use `auto`.

## How we test it

We build the same project twice, once with Lake and once with zan, and compare every file in `.lake/build`. They must have the same bytes. The tests do this for clean builds of Batteries and Aesop, and for a project that uses Mathlib. After that they change a random file, build again with both, and compare again.

When we change how the engine builds, we do the same with all of Mathlib on Linux before the release. For zan 0.6.0 that was 419,408 files with three versions of Lean, and [all of them were the same](https://github.com/tamnd/zan/issues/6#issuecomment-8165133021).

We also stop builds in the middle. The test changes a small project, starts the engine and kills it, again and again. The next build must give the same files as a build that nobody stopped.
