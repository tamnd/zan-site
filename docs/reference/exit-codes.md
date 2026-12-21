---
title: Exit codes
description: The exit codes of zan commands and of the proxies.
---
## zan commands

| Code | Meaning |
| ---: | --- |
| 0 | The command completed |
| 1 | The command failed. The error message tells you why |
| 2 | The options or arguments are not correct |
| 101 | An internal error. This is a bug in zan. Please [report it](https://github.com/tamnd/zan/issues) |

A command that is not available yet stops with code 1. An unknown command or option stops with code 2:

```console
$ zan foo
error: unrecognized subcommand 'foo'

  tip: some similar subcommands exist: 'tool', 'pool'

Usage: zan [OPTIONS] <COMMAND>

For more information, try '--help'.
$ echo $?
2
```

zan also defines these codes. No command on main uses them yet:

| Code | Meaning |
| ---: | --- |
| 3 | `setup-file` only: the imports are out of date |
| 4 | `lake` proxy only: the toolchain changed, and a second run would loop |
| 130 | You stopped the command with Ctrl-C |

## Proxies

`lean`, `lake`, `leanc` and `leanchecker` stop with the exit code of the program that they start. On Linux and macOS, the `lean`, `leanc` and `leanchecker` proxies replace themselves with the program, so the code comes directly from the program. The `lake` proxy waits for Lake and then stops with the same code. If a proxy cannot start the program, it stops with code 1 and an error.

The `lake` proxy has one special case. Lake stops with code 4 when it changes `lean-toolchain`. If the active toolchain is then different, the proxy runs the same Lake command again with the new toolchain and stops with the code of the second run. If the toolchain is the same, it stops with code 4.

The `elan` proxy stops with code 1 for an elan command that it does not run, and with code 2 for a word that is not an elan command.
