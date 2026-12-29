---
title: Use zan in scripts
description: Read the result of a zan command from a script or another program.
---
The normal output of zan is for people, and we improve its wording from time to time. A script should use `--json` instead. zan then writes one JSON object per line to stdout.

The last line is always the result:

```console
$ zan sync --json
{"zan":1,"type":"sync.done","t":66,"packages":0,"checked_out":0,"kept":[],"written":[],"mathlib_cache":false}
{"zan":1,"type":"result","t":66,"ok":true,"exit_code":0,"elapsed_ms":66,"data":{"packages":0,"checked_out":0,"kept":[],"written":[],"mathlib_cache":false}}
```

Most scripts need only this line. With [jq](https://jqlang.org), this prints the versions of Lean on your computer:

```sh
zan toolchain list --json | tail -n 1 | jq -r '.data.toolchains[].name'
```

## The result line

- `ok` is `true` if the command worked.
- `exit_code` is the exit code of zan. It is 0 if the command worked, and 2 if the command line was wrong.
- `elapsed_ms` is the time in milliseconds.
- `data` is what the command did or found. Each command has its own fields. After an error it can be `null`.

For example, `data` of `zan build` has `builder`, which is `"zan"` if zan did the build itself or found that there was nothing to do, and `"lake"` if Lake did it.

The page [JSON output](/docs/reference/json) lists the fields of each command. New versions of zan can add fields, so ignore what you don't know.

You can depend on the lines with the type `result`, `error` and `warning`. The other lines tell you about the progress, and they can change in any version.

## Errors

An error has its own line before the result:

```console
$ zan add --json
{"zan":1,"type":"error","t":0,"message":"the following required arguments were not provided: …","exit":2,"exit_code":2}
{"zan":1,"type":"result","t":0,"ok":false,"exit_code":2,"elapsed_ms":0,"data":null}
```

Many errors also have a code, such as `Z0308`. The [list of error codes](/docs/errors/) explains each one. A code keeps its meaning, so a script can depend on it.

## Example in Python

This script builds the project and says what went wrong:

```python
import json, subprocess

run = subprocess.run(["zan", "build", "--json"], stdout=subprocess.PIPE, text=True)
events = [json.loads(line) for line in run.stdout.splitlines()]
result = events[-1]

if result["ok"]:
    print("The build took", result["elapsed_ms"] / 1000, "seconds")
else:
    for event in events:
        if event["type"] == "error":
            print(event["message"])
```

The messages of Lean and Lake, such as an error in a proof, are not JSON. They go to stderr, as they do without `--json`.

## Commands without a result line

- `zan run` and `zanx` start another program, and the output is the output of that program.
- `zan check --json` prints the JSON of Lake.
- `zan pool` has [its own messages](/docs/guides/pool).

The line is also missing if you stop zan with Ctrl-C or the system kills it. A script that finds no result line should treat that as an error.
