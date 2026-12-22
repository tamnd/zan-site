---
title: Settings
description: The environment variables that change how zan works.
---
zan works without any settings. If you need to change something, set one of these environment variables.

| Variable | What it does |
| --- | --- |
| `ZAN_CACHE_DIR` | Keep Lean and all downloads in this folder, for example on a larger disk |
| `ZAN_CONFIG_DIR` | Keep the settings of zan in this folder |
| `ZAN_TOOLCHAIN` | Use this version of Lean, whatever the project says |
| `ZAN_OFFLINE` | Set to `1` to stop all downloads |
| `ZAN_CA_BUNDLE` | A certificate file, for networks with their own certificates |
| `ZAN_HTTP_TIMEOUT` | Seconds to wait for a server that doesn't answer. The default is 30 |
| `ZAN_LOCK_TIMEOUT` | How long to wait when another zan command uses the same files. Give seconds, or a number with `s`, `m` or `h`, for example `90s` or `30m`. `0` means don't wait. The default is 10 minutes |
| `ZAN_NO_PROGRESS` | Set to `1` to hide progress bars |
| `NO_COLOR` | Set to `1` for output without colour |

To set one for good, add a line like this to `~/.bashrc` or `~/.zshrc`:

```sh
export ZAN_CACHE_DIR=/data/zan
```

zan also reads `ELAN_TOOLCHAIN` and `ELAN_HOME`, so a setup for elan keeps working.

If you keep a copy of the Mathlib cache on your own server, put its address in `MATHLIB_CACHE_GET_URL`. The address must start with `https://`. For a server on the same computer, `http://` works too, for example `http://127.0.0.1:8080`.

## Where things are

| | Linux and macOS | Windows |
| --- | --- | --- |
| Lean and downloads | `~/.cache/zan` | `%LOCALAPPDATA%\zan\cache` |
| Settings | `~/.config/zan` | `%APPDATA%\zan\config` |
