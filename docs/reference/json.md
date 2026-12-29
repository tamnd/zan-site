---
title: JSON output
description: The fields that each zan command returns with --json.
---
With `--json`, the last line of a command is its result, and `data` in this line is what the command did or found. This page lists the fields of `data` for each command. [Use zan in scripts](/docs/guides/scripts) shows how to read them.

A name such as `toolchains[].name` is the field `name` of each entry in the list `toolchains`.

New versions of zan can add fields, and new values of a field. So skip what your script doesn't know. [What stays the same](/docs/reference/stability) says when a field can go away.

If a command fails, `data` can be `null`.

There is also a [JSON Schema](https://zan.tamnd.com/schemas/json-events-v1.json) of these lines, for programs that check their input or make types from it. The definition for `zan toolchain list` is `#/$defs/toolchain-list`, and the other commands follow the same rule.

{{json}}
