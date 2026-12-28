---
title: Settings
description: The environment variables that change how zan works.
---
zan works without any settings. If you need to change something, set one of these environment variables.

| Variable | What it does |
| --- | --- |
| `ZAN_CACHE_DIR` | Keep Lean and all downloads in this folder, for example on a larger disk |
| `ZAN_CONFIG_DIR` | Keep the settings of zan in this folder |
| `ZAN_HOME` | Keep the data of zan, such as its list of projects, in this folder |
| `ZAN_TOOLCHAIN` | Use this version of Lean, whatever the project says |
| `ZAN_OFFLINE` | Set to `1` to stop all downloads |
| `ZAN_LOCKED` | Set to `1` to act as `--locked` in every zan command. See [Sync a project](/docs/guides/sync#in-ci) |
| `ZAN_FROZEN` | Set to `1` to act as `--frozen` in every zan command |
| `ZAN_LINK_MODE` | How projects share the Mathlib build files: `clone`, `hardlink`, or `copy` for no sharing. See [Free disk space](/docs/guides/disk-space#share-mathlib-between-projects) |
| `ZAN_MIRROR` | Download from a mirror in place of a server on the internet. See [Use a mirror](/docs/guides/mirror) |
| `ZAN_SHARED_PACKAGES` | Take Mathlib and the other libraries from this project, when it has the same version of Lean and the same commits. See [Containers and shared computers](/docs/guides/containers) |
| `ZAN_CA_BUNDLE` | A certificate file, for networks with their own certificates |
| `ZAN_HTTP_TIMEOUT` | Seconds to wait for a server that doesn't answer. The default is 30 |
| `ZAN_LOCK_TIMEOUT` | How long to wait when another zan command uses the same files. Give seconds, or a number with `s`, `m` or `h`, for example `90s` or `30m`. `0` means don't wait. The default is 10 minutes |
| `ZAN_ALLOW_BUILD` | Let `zan build` and `lake build` compile these libraries, for example `mathlib` or `mathlib,aesop`. `all` means every library. See [below](#allow-build) |
| `ZAN_BUILD_GATE` | Set to `0` to turn off the check of `zan build` and `lake build`, so that Lake compiles whatever it must. See [below](#allow-build) |
| `ZAN_TRACE_INDEX` | `zan plan` and `zan build` remember what they read, in the `.lake` folder of the project, so that the next run is faster. Set to `0` to turn this off. `zan plan --no-index` does the same for one run |
| `ZAN_BUILD_ENGINE` | Set to `native` to build without Lake. This is a preview. See [The build engine](/docs/guides/build-engine) |
| `ZAN_MEM` | How much memory the Lean processes of the build engine can use, for example `8GiB` or `50%` |
| `ZAN_OBJECT_CACHE` | Set to `0` to compile the C files of packages again in each project |
| `ZAN_NO_PROGRESS` | Set to `1` to hide progress bars |
| `ZAN_NO_SYNC` | Set to `1` to make `zan toolchain install` faster on a machine that you throw away after the job. See [below](#zan-no-sync) |
| `NO_COLOR` | Set to `1` for output without colour |

To set one for good, add a line like this to `~/.bashrc` or `~/.zshrc`:

```sh
export ZAN_CACHE_DIR=/data/zan
```

zan also reads `ELAN_TOOLCHAIN` and `ELAN_HOME`, so a setup for elan keeps working.

If you keep a copy of the Mathlib cache on your own server, put its address in `MATHLIB_CACHE_GET_URL`. The address must start with `https://`. For a server on the same computer, `http://` works too, for example `http://127.0.0.1:8080`.

## `ZAN_NO_SYNC`

When zan installs a version of Lean, it waits until the disk has written all the files. With `ZAN_NO_SYNC=1`, `zan toolchain install` returns without this wait. On a GitHub-hosted runner, an install and a first `zan cache get` took about 3 seconds less, of 41.

If the machine loses power before the disk has written the files, the store of zan can have damaged files. So use this only on a machine that nobody uses after the job, such as a GitHub-hosted runner:

```sh
ZAN_NO_SYNC=1 zan toolchain install stable
```

Don't set it on your own computer.

## `allow-build`

`zan build` stops before Lake compiles a library that should come from the Mathlib download. So do `zan test`, `zan lint`, `zan check`, `zan watch` and `lake build`. See [Use Mathlib](/docs/guides/mathlib#build-with-zan-build). To let Lake compile a library in every build of a project, put a `zan.toml` file next to the lakefile:

```toml
allow-build = ["mathlib"]
```

`["all"]` lets Lake compile every library. A `zan.toml` in the settings folder (see below) does the same for all your projects. For one run, use `zan build --allow-build=mathlib`. The flag and `ZAN_ALLOW_BUILD` come first, then the `zan.toml` of the project, then your own.

`ZAN_BUILD_GATE=0` turns the check off for everything. Lake then compiles what it must, which for all of Mathlib takes hours. `zan doctor` warns while it is set.

## Test drivers

`zan test` runs the test driver of the lakefile, then the drivers listed under `[test]` in `zan.toml`:

```toml
[test]
drivers = ["DemoGuard"]
```

To name a driver of another package, write `PKG/NAME`. See [Build, run and test](/docs/guides/build-and-test#more-than-one-test-driver).

## Where things are

| | Linux and macOS | Windows |
| --- | --- | --- |
| Lean and downloads | `~/.cache/zan` | `%LOCALAPPDATA%\zan\cache` |
| Settings | `~/.config/zan` | `%APPDATA%\zan\config` |
| Data, such as the list of projects | `~/.local/share/zan` | `%APPDATA%\zan\data` |
