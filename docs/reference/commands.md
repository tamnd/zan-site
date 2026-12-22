---
title: Commands
description: Every zan command, with its arguments, and which commands work on the main branch today.
---
`zan --help` shows the full command tree of the plan. On the main branch, only some commands work. The other commands parse their arguments and then stop with exit code 1:

```console
$ zan cache get
error: `zan cache get` is not available in zan 0.0.2. See https://github.com/tamnd/zan/issues/1 for the plan
```

This page lists the commands that work first, then the global options, then the planned commands.

## zan --version [[available]]

Writes the version and stops. `-V` does the same.

```console
$ zan --version
zan 0.0.2
```

## zan help [[available]]

```text
Usage: zan help [OPTIONS] [TOPIC]...

Arguments:
  [TOPIC]...  A command (for example `cache get`), an error code (for example `Z0201`) or a topic
```

With an error code, it writes the title of the error and a link to its page:

```console
$ zan help Z0501
Z0501: The toolchain name is not known

Level: error
More information: https://zan.tamnd.com/docs/errors/Z0501
```

## zan generate-shell-completion [[available]]

```text
Usage: zan generate-shell-completion [OPTIONS] <SHELL>

Arguments:
  <SHELL>  The shell [possible values: bash, elvish, fish, powershell, zsh]
```

Writes a completion script to stdout. See [Shell completions](/docs/guides/shell-completions).

## zan toolchain install [[available]]

```text
Usage: zan toolchain install [OPTIONS] <TOOLCHAINS>...

Arguments:
  <TOOLCHAINS>...  The toolchain names, for example `stable` or `v4.21.0`
```

Downloads each toolchain, checks its SHA-256 and puts it in the store. A toolchain that is already installed is not downloaded again. See [Install and switch toolchains](/docs/guides/toolchains).

## zan toolchain list [[available]]

```text
Usage: zan toolchain list [OPTIONS]
```

Lists the installed toolchains with their size, the toolchains of elan, and the release that each channel names today.

## zan toolchain uninstall [[available]]

```text
Usage: zan toolchain uninstall [OPTIONS] <TOOLCHAINS>...

Arguments:
  <TOOLCHAINS>...  The toolchain names
```

Removes each toolchain from the store. The objects of the toolchain stay in the store until store cleanup is available. See [Free disk space](/docs/guides/disk-space).

## zan toolchain show [[available]]

```text
Usage: zan toolchain show [OPTIONS]
```

Writes the active toolchain for the current directory and the rule that selected it. With `-v`, it writes every rule that zan checked. See [Toolchain resolution](/docs/concepts/toolchain-resolution).

## zan toolchain which [[available]]

```text
Usage: zan toolchain which [OPTIONS] <TOOL>

Arguments:
  <TOOL>  The program name, for example `lean`
```

Writes the full path of a program in the active toolchain.

## zan toolchain default [[available]]

```text
Usage: zan toolchain default [OPTIONS] <TOOLCHAIN>

Arguments:
  <TOOLCHAIN>  The toolchain name, or `none` to remove the default
```

Sets the default toolchain in `zan.toml` in the config directory.

## zan toolchain pin [[available]]

```text
Usage: zan toolchain pin [OPTIONS] [TOOLCHAIN]

Arguments:
  [TOOLCHAIN]  The toolchain name. A channel such as `stable` is written as the release it names
               today, unless `--channel` is given

Options:
      --override     Set a directory override, as `elan override set` does, and do not write
                     `lean-toolchain`
      --path <PATH>  The directory of the override. The default is the current directory
      --unset        Remove the override, as `elan override unset` does
      --channel      Write a channel such as `stable` as it is. The project then uses a new release
                     when the channel moves
```

See [Pin a toolchain](/docs/guides/pin-a-toolchain).

## zan cache get --lake [[available]]

```text
Usage: zan cache get --lake [OPTIONS] [ITEMS]...
```

Downloads the build outputs of the Git dependencies from a Lake cache service, as `lake cache get` of Lake 4.38 does. `ITEMS` are package names from `lake-manifest.json`. The default is all Git dependencies. `--service <NAME>` selects the service, `--rev <REV>` selects the commit for one package, and `--force` downloads again. Without `--lake`, `zan cache get` is the planned Mathlib command.

```console
$ zan cache get --lake --service local greet
greet: 3 artifacts downloaded (4.9 KiB), 0 in the cache
```

See [zan cache get](/docs/guides/cache-get).

## Proxies [[available]]

The same binary runs as `lean`, `lake`, `leanc`, `leanchecker` or `elan` when a link with that name starts it. A proxy does not take the zan options. [How the proxies work](/docs/guides/proxies) describes them.

The `elan` proxy runs `show`, `default`, `toolchain list`, `toolchain gc --json`, `override list`, `override set`, `override unset`, `dump-state` and `which`, with the output of elan 4.5.0. `elan --help` lists them. For the other elan commands, it stops with exit code 1 and names the zan command. See [Use zan next to elan](/docs/guides/elan#the-elan-proxy).

## Global options

Every command accepts the global options. Not all of them have an effect yet.

These options work on main:

| Option | Variable | Effect |
| --- | --- | --- |
| `+<toolchain>` before the command, or `--toolchain <TOOLCHAIN>` | | Use this toolchain |
| `-C, --directory <DIR>` | | Run as if zan started in this directory |
| `--cache-dir <DIR>` | `ZAN_CACHE_DIR` | The location of the store |
| `--offline` | `ZAN_OFFLINE` | Do not download. A command that needs a download fails |
| `-q, --quiet` | `ZAN_QUIET` | Write less. `-qq` writes errors only |
| `-v, --verbose` | `ZAN_VERBOSE` | Write more. Up to `-vvv` |
| `--color <WHEN>` | `ZAN_COLOR` | `auto`, `always` or `never` |
| `--no-progress` | `ZAN_NO_PROGRESS` | Do not show progress bars |
| `--json` | `ZAN_JSON` | Write one JSON event on each line of stdout |
| `--cert <FILE>` | `ZAN_CA_BUNDLE` | A PEM file with more root certificates. Without it, zan reads `SSL_CERT_FILE` |
| `--native-tls` | `ZAN_NATIVE_TLS` | Use the certificate store of the operating system on Linux |

`ZAN_QUIET` and `ZAN_VERBOSE` take a number, for example `ZAN_QUIET=2`. They apply only when `-q` and `-v` are not on the command line. The variables for the on and off options take `1`, `true`, `yes` or `on` to turn the option on, and `0`, `false`, `no`, `off` or an empty value to turn it off.

zan accepts these options, but they do nothing yet: `--locked`, `--frozen`, `--refresh`, `--project`, `--link-mode`, `-j, --jobs`, `--mem`, `--mirror`, `--no-revocation-check`, `--preview`, `--preview-features`, `--config-file`, `--no-config`, `-R, --reconfigure` and `--show-settings`. See [Environment variables](/docs/reference/environment).

## Planned commands

These commands are in `zan --help`, but they stop with the error above. The milestone issues on GitHub give the plan for each release.

| Command | What it will do | Planned |
| --- | --- | --- |
| `zan cache get` (without `--lake`) | Download the Mathlib cache | [v0.1](/docs/guides/cache-get#the-mathlib-cache) |
| `zan cache dir`, `size`, `clean`, `prune` | Show and free the space of the caches | [v0.1](/docs/guides/disk-space) |
| `zan gc` | Remove toolchains and store objects that no project uses | [v0.1](/docs/guides/disk-space) |
| `zan new`, `zan init` | Make a project with the same files as Lake | [v0.1](/docs/guides/new-project) |
| `zan self update`, `zan self uninstall` | Update or remove zan | [v0.1](/docs/guides/update-and-uninstall) |
| `zan doctor` | Find problems in the setup and show how to fix them | [v0.1](/docs/guides/doctor) |
| `zan add`, `remove`, `update`, `upgrade` | Change the dependencies of a project | v0.2 |
| `zan sync`, `zan lock` | Make `.lake` and the manifest agree | v0.2 |
| `zan tree`, `zan why`, `zan outdated` | Show the dependency graph | v0.2 |
| `zan plan`, `zan why-rebuild` | Show what a build will do, and why a module builds again | v0.3 |
| `zan watch` | Build again when files change | v0.3 |
| `zan build`, `run`, `test` | Build with the native engine of zan | v0.4 |
| `zan tool` | Run and install tools for a toolchain | v0.4 |
| `zan cache put` and the staging commands | Upload artifacts for a cache | v0.4 |
| `zan pool` | Run a pool of Lean workers with imports loaded | v0.5 |
| `zan vendor`, `zan pack`, `zan export` | Offline bundles and files for other build systems | v0.5 |
| `zan fmt`, `zan lint`, `zan check` | Run the formatter, linters and checkers | v0.5 |
| `zan publish` | Tag a release and register it with Reservoir | v0.5 |
| `zan toolchain import-elan` | Use the toolchains that elan installed, without a copy | Not scheduled yet |
| `zan toolchain keep` | Keep a toolchain when `zan gc` runs | Not scheduled yet |
| `zan env` | Write the Lean environment of the project, or run a command in it | Not scheduled yet |
| `zan clean` | Remove the build outputs of the project | Not scheduled yet |
| `zan serve` | Run the Lean language server | Not scheduled yet |
| `zan workspace`, `zan lakefile` | Change the workspace or the lakefile | Not scheduled yet |
