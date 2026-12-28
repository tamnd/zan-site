---
title: What stays the same
description: What a new version of zan can change, and what it can't.
---
Your scripts, your CI and your colleagues' computers all depend on zan doing tomorrow what it does today. This page says what you can count on.

## Your project is a normal Lake project

zan reads and writes the files that Lake uses: `lean-toolchain`, the lakefile and `lake-manifest.json`. It writes them the way the Lake of your project would, and there is no format of its own that your project needs. You can stop using zan on any day and go on with elan and Lake. People you work with don't have to install zan.

## You can always build with Lake

`zan build --engine lake` lets Lake do the build. This is the default today. Later, zan will build many projects itself, because its [build engine](/docs/guides/build-engine) writes the same files. The option stays for all versions 1.x, so you can go back to Lake at any time, and you don't have to build your project again when you do.

## Version numbers

A version of zan has three numbers, such as 0.5.0.

- The **last** number changes for fixes. An update like this never breaks something that worked.
- The **middle** number changes for new features. Before 1.0, it can also change or remove something that you use. The [changelog](https://github.com/tamnd/zan/blob/main/CHANGELOG.md) then lists this under "Breaking".
- The **first** number becomes 1 when we stop making such changes. After that, only 2.0 may break something in the list below.

## What counts as a breaking change

- A command, an option, a setting or an environment variable goes away or gets a new name.
- A default changes so that you get another result, for example other versions of your libraries.
- An exit code gets another meaning.
- A field in the output of `--json` goes away or gets another meaning.
- zan no longer works with a version of Lean or on a system that it supported.

When we want to remove something, zan first warns about it for at least one middle version, and the warning says what to use in its place.

## What can change at any time

- The words that zan prints. In a script, use `--json` and the exit code, and don't search the text.
- New commands, options, settings, error codes and fields in the output of `--json`. A script should skip fields that it doesn't know.
- The files in zan's own folder of downloads. Several versions of zan can use the same folder. A newer version may download something again, but you never need to empty the folder after an update.
- Features marked as a preview, such as `zan watch`. Try them, and [tell us](https://github.com/tamnd/zan/issues) what you miss, but don't build your CI on them yet.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | It worked |
| `1` | It failed. For example, a proof has an error |
| `2` | The command line is wrong |
| `101` | zan itself has a bug. Please [report it](https://github.com/tamnd/zan/issues) |
| `130` | You stopped it with Ctrl-C |

`lean`, `lake` and `elan` give the exit codes of the real programs. A program that you start with `zan run` or `zanx` gives its own.

## Error codes

Each error has a code such as `Z0201`, and [a page that says how to fix it](/docs/errors/). A code always means the same, and we never use an old code for another error.

## Old versions of Lean

zan works with Lean v4.30.0 and newer. When a new version of zan no longer supports an old Lean, the changelog says so. Projects on older versions still build, because zan then leaves the work to their own Lake.
