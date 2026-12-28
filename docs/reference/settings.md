---
title: Settings
description: The environment variables and the zan.toml file that change how zan works.
---
zan works without any settings. If you need to change something, there are two places for it: environment variables, and a file with the name `zan.toml`.

## Environment variables

To set one for good, add a line like this to `~/.bashrc` or `~/.zshrc`:

```sh
export ZAN_CACHE_DIR=/data/zan
```

{{variables}}

zan also reads some variables of other tools:

- `NO_COLOR=1` turns colour off.
- `ELAN_TOOLCHAIN` and `ELAN_HOME` work as they do with elan, so a setup for elan keeps working.
- `HTTPS_PROXY`, `HTTP_PROXY` and `ALL_PROXY` name the proxy of your network.
- `GITHUB_TOKEN` is the token for GitHub if `ZAN_GITHUB_TOKEN` is not set.

If you keep a copy of the Mathlib cache on your own server, put its address in `MATHLIB_CACHE_GET_URL`. The address must start with `https://`. For a server on the same computer, `http://` works too, for example `http://127.0.0.1:8080`.

### `ZAN_NO_SYNC`

When zan installs a version of Lean, it waits until the disk has written all the files. With `ZAN_NO_SYNC=1`, `zan toolchain install` returns without this wait. On a GitHub-hosted runner, an install and a first `zan cache get` took about 3 seconds less, of 41.

If the machine loses power before the disk has written the files, the store of zan can have damaged files. So use this only on a machine that nobody uses after the job, such as a GitHub-hosted runner:

```sh
ZAN_NO_SYNC=1 zan toolchain install stable
```

Don't set it on your own computer.

## The `zan.toml` file

A project can have a `zan.toml` next to its lakefile. You can also have one of your own for all projects, in the [settings folder](#where-things-are). Some keys work in only one of them:

{{settings}}

If zan finds a key that it doesn't know, it warns you and names the nearest one.

### `allow-build`

`zan build` stops before Lake compiles a library that should come from the Mathlib download. So do `zan test`, `zan lint`, `zan check`, `zan watch` and `lake build`. See [Use Mathlib](/docs/guides/mathlib#build-with-zan-build). To let Lake compile a library in every build of a project, write this in its `zan.toml`:

```toml
allow-build = ["mathlib"]
```

`["all"]` lets Lake compile every library. In your own `zan.toml`, the key works for all your projects. For one run, use `zan build --allow-build=mathlib`. The flag and `ZAN_ALLOW_BUILD` come first, then the `zan.toml` of the project, then your own.

`ZAN_BUILD_GATE=0` turns the check off for everything. Lake then compiles what it must, which for all of Mathlib takes hours. `zan doctor` warns while it is set.

### Test drivers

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
