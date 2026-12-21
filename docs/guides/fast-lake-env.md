---
title: Fast lake env and lake setup-file
nav: Fast lake env and setup-file
description: How the lake proxy records the answers of lake env, lake --version and lake setup-file, when it replays them, and what we measured.
status: available
---
Lake loads the workspace before it answers `lake env` or `lake setup-file`. In a big project, this takes seconds and hundreds of megabytes of memory. The answer is usually the same as last time. The `lake` proxy records the answer and gives it again while the inputs stay the same.

This works on Linux and macOS. On Windows, the proxy always runs Lake.

## What we measured

We ran each command in the `hello` project from [First steps](/docs/first-steps), with Lean 4.37.1, on a 4-core Linux x86_64 server. "Lake" is the toolchain's own `lake`, with no zan. "zan" is the `lake` proxy with a record in place.

| Command | Lake | zan | Peak memory, Lake | Peak memory, zan |
| --- | ---: | ---: | ---: | ---: |
| `lake env true` | 217 ms | 10.7 ms | 110 MB | 4.4 MB |
| `lake setup-file Main.lean` | 297 ms | 8.1 ms | 111 MB | 4.6 MB |
| `lake --version` | not measured | 4 ms | | |

The times are means: 10 runs for Lake and 100 runs for zan. So the replay was about

$$
\frac{217\ \text{ms}}{10.7\ \text{ms}} \approx 20 \quad\text{and}\quad \frac{297\ \text{ms}}{8.1\ \text{ms}} \approx 37
$$

times faster here. The project is small. In a project with many packages, Lake takes longer, and the replay time stays about the same.

You can see the effect with `/usr/bin/time`. The first call runs Lake and records the answer. The later calls replay it. A change to a source file makes zan run Lake again:

```console
$ /usr/bin/time -f "%e s %M KB" lake setup-file Main.lean > /dev/null
0.23 s 111360 KB
$ /usr/bin/time -f "%e s %M KB" lake setup-file Main.lean > /dev/null
0.00 s 4736 KB
$ touch Hello/Basic.lean
$ /usr/bin/time -f "%e s %M KB" lake setup-file Main.lean > /dev/null
0.19 s 111360 KB
```

## lake --version

zan records the output of `lake --version` for each toolchain in the zan cache directory. The record stays valid while the `lake` binary of the toolchain stays the same. Only the exact command `lake --version` uses the record.

## lake env

zan records `lake env` and `lake env <program> <args>` when the command has no Lake options and the current directory has `lakefile.lean` or `lakefile.toml`. The record is `.lake/zan/env-v1.json`.

The record has a key. The key is a BLAKE3 hash $H$ of the toolchain, the directory, the file data of each input file, and some variables:

$$
k = H\big(\text{toolchain},\ \text{dir},\ s(f_1), \dots, s(f_n),\ \text{vars}\big)
$$

Here $s(f)$ is the size, the modification time, the change time, the device and the inode of the file $f$. zan does not read the files. The input files are:

- `bin/lake` of the toolchain, and `lean-toolchain`
- `lakefile.lean` or `lakefile.toml`, and `lake-manifest.json`
- the Lake configuration: `LAKE_CONFIG`, or `~/.lake/config.toml`
- the packages directory (`.lake/packages` by default), the lakefiles of each package, and the lakefiles of path dependencies

The variables are those whose names start with `ELAN`, `LAKE`, `LEAN`, `RESERVOIR` or `ZAN`, and `HOME`, `XDG_CACHE_HOME`, `XDG_CONFIG_HOME`, `AR` and `CC`. `LEAN_RECURSION_COUNT` is not part of the key.

`PATH`, `LEAN_PATH`, `LEAN_SRC_PATH` and the library search path are special. Lake puts its directories before the value that it gets. zan records only the part that Lake adds, and puts it before the value of the current call. So a different `PATH` does not make zan run Lake again.

zan gives the recorded answer when the key of the call is the key of the record. If not, zan runs Lake and records the new answer.

## lake setup-file

The language server runs `lake setup-file <file>` each time it opens a file. Lake answers with the paths of the compiled imports. zan records the answer in `.lake/zan/setup-file-v1`, with one file for each request.

The request covers the directory, the file, the header (from the argument or from stdin), the options and the variables. zan records only calls whose options are `--no-build`, `--no-cache` or none.

A recorded answer names files: for each imported module, its compiled files, its `.ilean` and `.trace` files and its source. zan replays the answer only if the key is equal and the file data of all these files $g_1, \dots, g_m$ is equal:

$$
\text{replay} \iff k = k_{\text{rec}} \ \land\ \forall i:\ s(g_i) = s_{\text{rec}}(g_i)
$$

With 256 or more files, zan reads the file data on up to 8 threads.

### What zan does not record

- An answer with an exit code that is not 0
- An answer that loads shared libraries or plugins
- An answer that depends on a `.lean` source or a configuration file that changed less than 2 seconds before Lake finished. For each such file $f$, zan records only if

$$
\text{mtime}(f) + 2\ \text{s} \le t_{\text{end}}
$$

Some file systems store times with a coarse step. A file that changed in the same step as the record could look unchanged later. The 2 second margin prevents a wrong replay.

## In the editor

The language server uses the record only when it runs `lake setup-file` through the zan proxy. That is the case when the editor starts `lean --server` through the `lean` proxy. In a Lake project, VS Code runs `lake serve`. Lake then gives the server the path of the toolchain's own `lake`, and the server does not reach zan. See [Editors](/docs/guides/vscode).

## Start again

To remove all records of a project, remove `.lake/zan`. The next call runs Lake and makes new records.
