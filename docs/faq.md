---
title: Questions
description: Short answers to common questions about zan.
---
## Is zan an official Lean project?

No. It is independent of the Lean FRO, which makes Lean. Please report problems with zan to [zan](https://github.com/tamnd/zan/issues).

## Is it ready to use?

Yes. Version 0.1 is made for daily use on Linux, macOS and Windows. Until 1.0, a new release can still change a command, and the [changelog](https://github.com/tamnd/zan/blob/main/CHANGELOG.md) tells you when it does. Your projects stay ordinary Lean projects, so you can go back to elan at any time.

## Do I still need elan?

No. If you have it, you can keep it. See [Coming from elan and Lake](/docs/guides/elan).

## Do I still need Lake?

Yes, and you have it. Lake comes with Lean and builds your project. zan starts the right one.

## Does zan make my proofs check faster?

No. Lean checks proofs at the same speed. zan shortens the waiting around it: setting up projects, and the small Lake commands that editors run all the time.

## Which systems does it run on?

Linux, macOS and Windows. We test on all three. Some of the speed-ups are not on Windows yet.

## Does zan collect data?

No. It connects to the internet only to download what you ask for, or a version of Lean that a project needs. To stop all downloads, set `ZAN_OFFLINE=1`.

## Where does zan keep its files?

In `~/.cache/zan` on Linux and macOS, and in `%LOCALAPPDATA%\zan\cache` on Windows. See [Settings](/docs/reference/settings) to change it.
