---
title: Environment variables
description: The environment variables that zan reads, the ones it sets for Lean and Lake, and the ones that it accepts but does not use yet.
---
This page lists only the variables that the code on main reads. A command-line option is stronger than its variable.

## Toolchain selection

| Variable | Effect |
| --- | --- |
| `ZAN_TOOLCHAIN` | The toolchain to use. It comes after `+toolchain` and `--toolchain`, and before the files of the project. See [Toolchain resolution](/docs/concepts/toolchain-resolution) |
| `ELAN_TOOLCHAIN` | The same, after `ZAN_TOOLCHAIN` |
| `ZAN_NO_OVERRIDE_NOTICE`, `ELAN_NO_OVERRIDE_NOTICE` | If set to any value, the proxies do not write the note about a directory override |

## Directories

| Variable | Effect |
| --- | --- |
| `ZAN_CACHE_DIR` | The store. The same as `--cache-dir` |
| `ZAN_CONFIG_DIR` | The directory of `zan.toml` and `overrides.toml` |
| `XDG_CACHE_HOME`, `XDG_CONFIG_HOME` | Used on Linux and macOS when the zan variables are not set. zan uses them only if the path is absolute |
| `ELAN_HOME` | The home of elan. The default is `~/.elan` |

[Files and directories](/docs/reference/files) gives the full rules.

## Output

| Variable | Effect |
| --- | --- |
| `ZAN_QUIET` | A number. `1` is the same as `-q`, `2` is the same as `-qq` |
| `ZAN_VERBOSE` | A number. `1` to `3` are the same as `-v` to `-vvv` |
| `ZAN_COLOR` | `auto`, `always` or `never`. The same as `--color` |
| `ZAN_JSON` | On writes JSON events. The same as `--json` |
| `ZAN_NO_PROGRESS` | On turns off progress bars. The same as `--no-progress` |
| `NO_COLOR` | Any value that is not empty turns off colour, unless `--color always` is given |
| `FORCE_COLOR` | Any value that is not empty turns on colour, unless `--color never` is given |
| `TERM` | `dumb` turns off colour |

zan reads `ZAN_QUIET` and `ZAN_VERBOSE` only when `-q` and `-v` are not on the command line.

## Network

| Variable | Effect |
| --- | --- |
| `ZAN_OFFLINE` | On stops all downloads. A command that needs a download fails with [Z0101](/docs/errors/Z0101) |
| `ZAN_HTTP_TIMEOUT` | The longest time between two reads, in seconds. The default is 30 |
| `ZAN_NATIVE_TLS` | On uses the certificate store of the operating system on Linux. macOS and Windows always use it. Same as `--native-tls` |
| `ZAN_CA_BUNDLE` | A PEM file with more root certificates, for example for a company proxy. Same as `--cert` |
| `SSL_CERT_FILE` | Used when `--cert` and `ZAN_CA_BUNDLE` are not set |

The variables for on and off options, such as `ZAN_OFFLINE`, `ZAN_JSON` and `ZAN_NO_PROGRESS`, take the same values in zan commands and in the proxies. An empty value, `0`, `false`, `no` and `off` turn the option off, in upper or lower case. All other values turn it on:

```console
$ ZAN_OFFLINE=1 zan toolchain install v4.36.0
Downloading leanprover/lean4:v4.36.0 (579.5 MiB)
error[Z0101]: offline mode is on, so zan cannot download https://releases.lean-lang.org/lean4/v4.36.0/lean-4.36.0-linux.tar.zst
hint: Run the same command once without --offline
```

A certificate file that zan cannot read stops the command:

```console
$ zan --cert /nope toolchain install v4.36.0
error[Z0309]: the value `/nope` of --cert, ZAN_CA_BUNDLE or SSL_CERT_FILE is not valid; use a readable PEM file with at least one certificate
  cause: No such file or directory (os error 2)
```

## Lake

| Variable | Effect |
| --- | --- |
| `LAKE_CACHE_DIR` | If it is not set, the `lake` proxy sets it to `lake-v1` in the store. If you set it, the proxy keeps your value. An empty value turns the Lake cache off, and `zan cache get --lake` stops with an error |
| `LAKE` | If it is not set, the `lean` proxy sets it to the `lake` proxy when it starts `lean --server` |
| `LAKE_CONFIG` | The Lake configuration file with the cache services. The default is `~/.lake/config.toml`. Read by `zan cache get --lake` |
| `LAKE_CACHE_ARTIFACT_ENDPOINT`, `LAKE_CACHE_REVISION_ENDPOINT` | An S3 service for `zan cache get --lake`, as in Lake. Set both or neither. zan gives the deprecation warning of Lake |
| `LAKE_CACHE_SERVICE` | The name of the service that the two variables above make |
| `RESERVOIR_API_URL`, `RESERVOIR_API_BASE_URL` | The Reservoir API for `zan cache get --lake`. The default is `https://reservoir.lean-lang.org/api/v1` |

## Variables that zan sets

A proxy sets these variables for the program that it starts:

| Variable | Value |
| --- | --- |
| `ZAN_TOOLCHAIN`, `ELAN_TOOLCHAIN` | The full name of the toolchain, for example `leanprover/lean4:v4.37.1` |
| `LEAN_RECURSION_COUNT` | One more than before. At 5, a proxy that cannot find its program stops |
| `ELAN_HOME` | The home of elan, if that directory exists |
| `ELAN` | Empty, for Lake only. Lake then stops with exit code 4 after it changes `lean-toolchain`, and zan runs it again |
| `PATH` | The directory of the proxies comes first. On Windows, the `bin` directory of the toolchain comes next |

## Accepted but not used yet

zan accepts these variables, because the planned options have them. They have no effect on main: `ZAN_LOCKED`, `ZAN_FROZEN`, `ZAN_REFRESH`, `ZAN_PROJECT`, `ZAN_LINK_MODE`, `ZAN_JOBS`, `ZAN_MEM`, `ZAN_MIRROR`, `ZAN_TLS_NO_REVOCATION`, `ZAN_PREVIEW`, `ZAN_CONFIG_FILE` and `ZAN_NO_CONFIG`.

zan still checks their values. For example, `ZAN_JOBS=many` is a usage error.
