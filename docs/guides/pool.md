---
title: Check many proofs
description: Send Lean commands from a program and get the answers back, without loading Mathlib each time.
---
A program that checks many small proofs, such as a grader or a proof search, spends most of its time on `import Mathlib`. `zan pool` loads the imports once and keeps several copies of Lean ready. Each command then starts at once, and commands run at the same time.

It works on Linux, macOS and Windows. On Windows, zan does not limit the memory that a command uses.

## Start a pool

Run this in a Lean project that has Mathlib:

```console
$ echo '{"cmd": "import Mathlib\n#eval 1 + 1"}' | zan pool --import Mathlib
{"env":0,"messages":[{"severity": "info", "pos": {"line": 2, "column": 0}, "endPos": {"line": 2, "column": 5}, "data": "2"}]}
```

The pool reads requests from its input and writes the answers to its output, one on each line. What it says about itself goes to stderr.

The messages are those of the [REPL](https://github.com/leanprover-community/repl) of leanprover-community, which the pool runs for you. A program that already uses that REPL can start `zan pool` instead. The first start builds the REPL for your version of Lean. This needs the network and can take some minutes.

## Send many commands

Write one request on each line and give each an `id`. The answer has the same `id` and comes as soon as it is ready, so a slow proof doesn't hold up the others. This Python program checks two proofs:

```python
import json, subprocess

proofs = [
    "import Mathlib\nexample : 2 + 2 = 4 := by norm_num",
    "import Mathlib\nexample : 2 + 2 = 5 := by norm_num",
]
requests = "".join(json.dumps({"id": n, "cmd": proof}) + "\n" for n, proof in enumerate(proofs))
pool = subprocess.run(["zan", "pool", "--import", "Mathlib"], input=requests, stdout=subprocess.PIPE, text=True)

for line in pool.stdout.splitlines():
    answer = json.loads(line)
    errors = [m for m in answer.get("messages", []) if m["severity"] == "error"]
    print(answer["id"], "wrong" if errors or "status" in answer else "correct")
```

A proof with `sorry` gives a warning and not an error, so look for `sorries` in the answer too.

Commands that start with the same imports share them. Write the full text in each request, and zan takes care of the rest.

## Limits

A command can use 60 seconds. `--timeout 10` changes that for all commands, and `"timeout": 10` in a request for one. If a command takes too long, uses too much memory or crashes Lean, only that command is lost. Its answer has a `status`, and zan starts a new worker for the next ones:

| `status` | What happened |
|---|---|
| `timeout` | The command took too long |
| `memory` | It used too much memory |
| `crashed` | Lean stopped by itself |
| `invalid` | The request is not one that the REPL knows |
| `stopped` | The pool ended before the command was done |

zan starts as many workers as your processors and memory allow. To choose yourself, use `--workers 4`. `--mem 32GiB` sets the memory for all of them together.

Many workers need less memory than you may expect, because they share the files of Mathlib. In our test with small proofs, one worker needed 6.2 GiB and 16 workers needed 8.0 GiB.

## Use it from several programs

With `--listen`, the pool stays open and takes connections:

```sh
zan pool --import Mathlib --listen unix:/tmp/lean.sock
```

Each connection sends and gets the same messages as above. `--listen tcp:127.0.0.1:4000` uses a port of your computer instead of a file. Press Ctrl-C to stop the pool.

## Proofs from people you don't know

Lean commands can read and write files and start programs, and the pool doesn't prevent that. If you check proofs from people you don't know, run the pool in a container or a virtual machine.
