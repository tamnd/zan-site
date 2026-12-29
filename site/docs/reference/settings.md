# Settings

zan works without any settings. If you need to change something, there are two places for it: environment variables, and a file with the name `zan.toml`.

## Environment variables

To set one for good, add a line like this to `~/.bashrc` or `~/.zshrc`:

```sh
export ZAN_CACHE_DIR=/data/zan
```

| Variable | What it does |
| --- | --- |
| `ZAN_ALLOW_BUILD=<LIST>` | Let a build compile these libraries when their build files are not in the Mathlib download, for example `mathlib,aesop`. `all` means every library. The option `--allow-build` does the same for one command. See [below](#allow-build). |
| `ZAN_BUILD_ENGINE=<ENGINE>` | What builds the modules: `lake`, or the previews `auto` and `native`. The option `--engine` does the same for one command. See [The build engine](/docs/guides/build-engine). |
| `ZAN_BUILD_GATE=0` | Do not check a build before it starts, so that Lake compiles whatever it must. See [below](#allow-build). |
| `ZAN_CACHE_DIR=<DIR>` | The location of the store. The option `--cache-dir` does the same for one command. |
| `ZAN_CA_BUNDLE=<FILE>` | A file with more CA certificates, for example for a company proxy. The option `--cert` does the same for one command. |
| `ZAN_COLOR=<WHEN>` | Control the use of colour. The option `--color` does the same for one command. |
| `ZAN_CONFIG_DIR=<DIR>` | The folder with your settings. |
| `ZAN_FROZEN=1` | Use the manifest as it is. Do not check if it is current, and never write it. The option `--frozen` does the same for one command. See [Sync a project](/docs/guides/sync#in-ci). |
| `ZAN_GITHUB_TOKEN=<TOKEN>` | The token for requests to GitHub, which allows more of them. Without it, zan uses `GITHUB_TOKEN`. |
| `ZAN_HOME=<DIR>` | The folder with the data of zan, such as its list of projects. |
| `ZAN_HTTP_TIMEOUT=<SECONDS>` | How long to wait for a server that does not answer. The default is 30. |
| `ZAN_INSTALLER_DOWNLOAD_URL=<URL>` | Where `zan self update` gets a new zan, in place of GitHub. |
| `ZAN_JOBS=<N>` | The number of threads of `zan cache verify`, and for `zan build` about the number of Lean processes at the same time. The option `--jobs` does the same for one command. |
| `ZAN_JSON=1` | Write one JSON event on each line of stdout. The option `--json` does the same for one command. |
| `ZAN_LEANTAR=toolchain` | Unpack the Mathlib download with the `leantar` program that comes with Lean, not with the faster one of zan. |
| `ZAN_LEANTAR_URL=<URL>` | Where zan gets its own `leantar`, in place of GitHub. |
| `ZAN_LINK_MODE=<MODE>` | How `zan cache get` puts the Mathlib build files into a project. The option `--link-mode` does the same for one command. See [Free disk space](/docs/guides/disk-space#share-mathlib-between-projects). |
| `ZAN_LOCKED=1` | Fail if the command must change the manifest or `lean-toolchain`. The option `--locked` does the same for one command. See [Sync a project](/docs/guides/sync#in-ci). |
| `ZAN_LOCK_TIMEOUT=<TIME>` | How long to wait when another zan uses the same files, for example `90s` or `30m`. A number alone is in seconds, and `0` means do not wait. The default is `10m`. |
| `ZAN_MEM=<SIZE>` | The memory that the Lean processes can use, for example `16GiB` or `80%`. The option `--mem` does the same for one command. See [The build engine](/docs/guides/build-engine). |
| `ZAN_MIRROR=<NAME=URL>` | Get data from a mirror in place of its server, for example `toolchains=https://mirror.example/lean`. The option `--mirror` does the same for one command. See [Use a mirror](/docs/guides/mirror). |
| `ZAN_NATIVE_TLS=1` | Use the TLS stack and the certificates of the operating system. The option `--native-tls` does the same for one command. |
| `ZAN_NO_OVERRIDE_NOTICE=1` | Do not say that the version of Lean comes from an override of this folder. |
| `ZAN_NO_PROGRESS=1` | Do not show progress bars. The option `--no-progress` does the same for one command. |
| `ZAN_NO_SYNC=1` | Do not wait until the disk has written an installed Lean. Only for a computer that you throw away after the job. See [below](#zan-no-sync). |
| `ZAN_OBJECT_CACHE=0` | Compile the C files of libraries again in each project. |
| `ZAN_OFFLINE=1` | Do not use the network. Fail if the operation needs data that is not in the store. The option `--offline` does the same for one command. See [A computer with no network](/docs/guides/offline). |
| `ZAN_PROJECT=<DIR>` | Use the project in this directory. The option `--project` does the same for one command. |
| `ZAN_QUIET=<NUMBER>` | Write less output. `1` is `-q`, and `2` is `-qq`. The option `--quiet` does the same for one command. |
| `ZAN_RELEASES_URL=<URL>` | Where `zan self update` finds the list of releases, in place of GitHub. |
| `ZAN_RELEASE_KEY=<KEY>` | The public key of the releases at `ZAN_INSTALLER_DOWNLOAD_URL`, if you build and sign zan yourself. |
| `ZAN_SHARED_PACKAGES=<DIR>` | Use Mathlib and the other libraries of this project when it has the same version of Lean and the same commits. See [Containers and shared computers](/docs/guides/containers). |
| `ZAN_TOOLCHAIN=<TOOLCHAIN>` | Use this version of Lean, whatever the project says. The option `--toolchain` does the same for one command. |
| `ZAN_TRACE_INDEX=0` | Do not keep what zan read in the `.lake` folder of the project. The next build then starts more slowly. The option `--no-index` does the same for one command. |
| `ZAN_VERBOSE=<NUMBER>` | Write more output. `1` is `-v`, and `3` is `-vvv`. The option `--verbose` does the same for one command. |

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

| Key | Where | What it does |
| --- | --- | --- |
| `allow-build` | Both | The libraries that a build can compile when their build files are not in the Mathlib download. `["all"]` means every library. The key in a project replaces the one in your settings folder. |
| `test.drivers` | Project | The test drivers that `zan test` runs after the one in the lakefile. Write `PKG/NAME` for a driver of another package. |
| `toolchain.default` | Your own | The version of Lean for folders that do not name one. `zan toolchain default` writes this key. |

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
