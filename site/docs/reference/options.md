# All options

This page has every command with all its options. zan itself prints the same text when you add `--help` to a command. For a shorter list, see [Commands](/docs/reference/commands).

## Options of all commands

| Option | What it does |
| --- | --- |
| `-q, --quiet` | Write less output. Use `-qq` to write errors only. |
| `-v, --verbose` | Write more output. Use `-vv` and `-vvv` for more detail. |
| `--color <WHEN>` | Control the use of colour.<br>`auto`: Use colour when the output is a terminal.<br>`always`: Always use colour.<br>`never`: Never use colour.<br>You can also set `ZAN_COLOR`. |
| `--no-progress` | Do not show progress bars. You can also set `ZAN_NO_PROGRESS`. |
| `--json` | Write one JSON event on each line of stdout. You can also set `ZAN_JSON`. |
| `--offline` | Do not use the network. Fail if the operation needs data that is not in the store. zan and its git make no connection. zan cannot stop the network use of a program that you run through a proxy, for example `lake build`. You can also set `ZAN_OFFLINE`. |
| `--locked` | Fail if the command must change the manifest or `lean-toolchain`. You can also set `ZAN_LOCKED`. |
| `--frozen` | Use the manifest as it is. Do not check if it is current, and never write it. You can also set `ZAN_FROZEN`. |
| `-C, --directory <DIR>` | Run as if zan started in this directory. |
| `--project <DIR>` | Use the project in this directory. You can also set `ZAN_PROJECT`. |
| `--toolchain <TOOLCHAIN>` | Use this toolchain for this command. `+<toolchain>` before the command does the same. `ZAN_TOOLCHAIN` and `ELAN_TOOLCHAIN` also select a toolchain, after this option and before the files of the project. |
| `--cache-dir <DIR>` | The location of the store. You can also set `ZAN_CACHE_DIR`. |
| `--link-mode <MODE>` | How `zan cache get` puts the Mathlib build files into a project. With no mode, zan clones the files from a tree in the store if the store and the project are on XFS or btrfs, and unpacks them in all other cases. `clone` clones them on each file system that can, for example APFS. `hardlink` links them from the store, only on Linux. `copy` unpacks the files into the project and does not clone. It also replaces each linked build file of the project by its own copy, also with `--needed` or a list of modules. On Windows zan does not clone or link, and a note says so.<br>`clone`: Copy-on-write clones of a tree in the store, for the build files of Mathlib on Linux and macOS.<br>`hardlink`: Hard links to one copy in the store, for the build files of Mathlib on Linux.<br>`copy`: zan unpacks the files into the project, and copies the files that a tree linked.<br>You can also set `ZAN_LINK_MODE`. |
| `-j, --jobs <N>` | The number of threads of `zan cache verify`, and for `zan build` about the number of Lean processes at the same time. For `zan cache verify` the default is the number of CPUs. `zan build` gives N to Lake as `LEAN_NUM_THREADS`, and the programs that Lake starts get it too. Without this option, Lake and the engine of zan use `LEAN_NUM_THREADS` if it is set, else the number of CPUs. The other commands do not use this option. You can also set `ZAN_JOBS`. |
| `--mem <SIZE>` | The memory that the Lean processes can use, for example `16GiB` or `80%`. The build engine of zan (`--engine native`) starts another process only when there is memory for it. `zan pool` shares the memory between its workers. A percentage is of the memory that is free. The default is `80%`. Lake has no such limit: use `--jobs`. You can also set `ZAN_MEM`. |
| `--mirror <NAME=URL>` | Get data from a mirror in place of its server, for example `toolchains=https://mirror.example/lean`. The name is `toolchains`, `reservoir`, `mathlib-cache`, `leantar`, or the start of an upstream URL, for example `https://github.com=https://git.example`. This does not cover ssh remotes such as `git@github.com:a/b`: for them, give `ssh://github.com=URL` too. zan then asks only the mirror. Put `;` between two mirrors, or give the option again. You can also set `ZAN_MIRROR`. |
| `--native-tls` | Use the TLS stack and the certificates of the operating system. You can also set `ZAN_NATIVE_TLS`. |
| `--cert <FILE>` | A file with more CA certificates, for example for a company proxy. You can also set `ZAN_CA_BUNDLE`. |

## zan new

Create a new project

```console
zan new [OPTIONS] <PATH>
```

| Option | What it does |
| --- | --- |
| `<PATH>` | The directory of the new project. |
| `--template <TEMPLATE>` | The project template.<br>`std`: A package with a library and an executable.<br>`lib`: A library.<br>`exe`: An executable.<br>`math`: A library that depends on Mathlib, with the Mathlib linters.<br>`math-lax`: A library that depends on Mathlib, with fewer linters. |
| `--mathlib [<REV>]` | Add Mathlib as a dependency, at this revision if one is given: a tag, a branch or the full hash of a commit. The project then uses the Lean version of that Mathlib, unless you give a toolchain. |
| `--lean` | Write `lakefile.lean` and not `lakefile.toml`. |
| `--no-artifacts` | Do not get the build files of Mathlib. Get them before `lake build`, or Lake builds Mathlib from source, and that takes hours. For only the modules that you use, add the imports to your files and run `zan cache get --needed`. For all of Mathlib, run `zan cache get`. |


## zan init

Make a directory a project

```console
zan init [OPTIONS] [PATH]
```

| Option | What it does |
| --- | --- |
| `<PATH>` | The directory. The default is the current directory. |
| `--template <TEMPLATE>` | The project template.<br>`std`: A package with a library and an executable.<br>`lib`: A library.<br>`exe`: An executable.<br>`math`: A library that depends on Mathlib, with the Mathlib linters.<br>`math-lax`: A library that depends on Mathlib, with fewer linters. |
| `--mathlib [<REV>]` | Add Mathlib as a dependency, at this revision if one is given: a tag, a branch or the full hash of a commit. The project then uses the Lean version of that Mathlib, unless you give a toolchain. |
| `--lean` | Write `lakefile.lean` and not `lakefile.toml`. |
| `--no-artifacts` | Do not get the build files of Mathlib. Get them before `lake build`, or Lake builds Mathlib from source, and that takes hours. For only the modules that you use, add the imports to your files and run `zan cache get --needed`. For all of Mathlib, run `zan cache get`. |


## zan add

Add dependencies to the lakefile and the manifest

```console
zan add [OPTIONS] <PACKAGES>...
```

| Option | What it does |
| --- | --- |
| `<PACKAGES>` | The packages, with an optional requirement: `<pkg>@<req>`. |
| `--git <URL>` | Get the package from this Git URL. |
| `--rev <REV>` | The Git revision. |
| `--path <DIR>` | Use the package in this local directory. |
| `--scope <SCOPE>` | The Reservoir scope of the package. |


## zan remove

Remove dependencies

```console
zan remove [OPTIONS] <PACKAGES>...
```

| Option | What it does |
| --- | --- |
| `<PACKAGES>` | The package names. |


## zan update

Update dependency pins within their requirements

```console
zan update [OPTIONS] [PACKAGES]...
```

| Option | What it does |
| --- | --- |
| `<PACKAGES>` | The packages to update. The default is all the packages. A package that a dependency pins follows that pin, as in `lake update`. |
| `--toolchain-update` | Also update the toolchain. |
| `--no-toolchain-update` | Do not update the toolchain. |
| `--dry-run` | Show the changes, and do not write them. |
| `--lake-compat` | Give the same result and the same messages as `lake update`, with none of the checks and the change table of zan. |
| `--no-hooks` | Do not run the `post_update` hooks of the packages. |
| `--promote` | Add each named package that a dependency pins to the lakefile, with the `inputRev` of that pin (or its commit if it has none). Then update the package to the newest commit of that revision. |
| `--resolver <NAME>` | How zan chooses the revisions.<br>`lake`: Take the revisions that `lake update` takes.<br>`pubgrub`: Search for revisions that fit all the direct dependencies, and explain a conflict. This is a preview and can change.<br>Default: `lake`. |


## zan upgrade

Move to a newer Mathlib and toolchain together, and show a report

```console
zan upgrade [OPTIONS] [PACKAGE]
```

| Option | What it does |
| --- | --- |
| `<PACKAGE>` | The package to upgrade. The default is Mathlib. |
| `--to <REV>` | Upgrade to this tag or revision. |
| `--dry-run` | Show the changes, and do not write them. |
| `--no-build` | Do not build after the upgrade. |


## zan sync

Make `.lake` agree with the manifest: sources, artifacts and toolchain

```console
zan sync [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--no-artifacts` | Do not download build artifacts. |
| `--no-toolchain` | Do not install the toolchain. |
| `--check` | Change nothing and use no network. Exit with 1 if this machine does not have all that `zan sync --offline` needs. |
| `--hashes` | With `--check`, also hash each file of the clones and compare it with the pin, and each build file from the Mathlib cache with its trace. |


## zan lock

Resolve the manifest again, and do not change `.lake`

```console
zan lock [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--check` | Change nothing. Exit with 1 if the manifest does not match the lakefile. |
| `--normalize` | Write the manifest again in the format of Lake, and do not resolve. |


## zan tree

Show the dependency tree

```console
zan tree [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--depth <N>` | The maximum depth. |
| `--invert <PKG>` | Show the packages that depend on this package. |
| `--toolchains` | Show the toolchain of each package. |


## zan why

Tell why a package or a module is in the graph

```console
zan why [OPTIONS] <NAME>
```

| Option | What it does |
| --- | --- |
| `<NAME>` | A package or a module name. |


## zan outdated

List dependencies that have newer versions

```console
zan outdated [OPTIONS]
```

## zan vendor

Copy the sources of the Git packages into the project, and build from the copies.

The copies are plain files that you can commit. After that, a build needs no network and no Git for the packages, with zan and also with Lake. `lake-manifest.json` does not change.

Run the command again after each update: it copies only the packages with a new commit, and removes the ones that the project does not need now. It never replaces a copy that you edited.

Lake reads the places of the copies from `.lake/package-overrides.json`. Git ignores `.lake`, so run `zan vendor` once in each new clone of the project. To go back to the Git packages, remove this file and the directory.

The Lean toolchain and the build files of Mathlib are not in the copies. For these, use `zan pack`.

```console
zan vendor [OPTIONS] [DIR]
```

| Option | What it does |
| --- | --- |
| `<DIR>` | The directory for the copies, inside the project. The default is the one in use, or `vendor`. |
| `--check` | Compare the copies with the manifest, and change nothing. This uses no network. |


## zan pack

Write one file with all that a computer with no network needs to open the project, or load it there.

The bundle has the Git packages at their pins, the Lean toolchain for each platform, zan, and the build files of Mathlib. It has no file of the project itself: copy the project in the usual way. On the other computer, run `zan pack import FILE`, then `zan sync --offline` in the project.

The bundle is a tar file. On a computer with no zan, take zan out of it first, with the `tar` that Linux, macOS and Windows have: `tar -xf FILE zan/linux-x86_64/zan`. The other names are `zan/macos-aarch64/zan` and `zan/windows-x86_64/zan.exe`.

This zan and the build files are only as trustworthy as the person who made the bundle. zan prints a bundle id on both sides. Compare the two, and send the id in another way than the bundle.

The URL of each Git package is in the bundle, so the receiver can see the name of a private server.

```console
zan pack [OPTIONS] <FILE>
       zan pack <COMMAND>
```

| Option | What it does |
| --- | --- |
| `<FILE>` | The bundle file to write, for example `course.zanpack`. |
| `--platform <LIST>` | The computers that the bundle is for. The default is this computer.<br>`linux-x86_64`: Linux on x86-64.<br>`linux-aarch64`: Linux on ARM64.<br>`macos-x86_64`: macOS on Intel.<br>`macos-aarch64`: macOS on Apple silicon.<br>`windows-x86_64`: Windows on x86-64. |


## zan pack import

Load a bundle into the store. This uses no network.

zan checks the toolchain against its own catalogue, and Git checks each package against its commit. Nothing can prove that the build files of Mathlib come from its sources: they are only as trustworthy as the person who made the bundle. zan prints the bundle id first. Ask that person for the id, in another way than you got the bundle, and compare the two.

zan never runs a program from the bundle.

```console
zan pack import [OPTIONS] <FILE>
```

| Option | What it does |
| --- | --- |
| `<FILE>` | The bundle file. |


## zan export nix

Write `zan.nix`, a file that builds the project with Nix.

The file has the SHA-256 of the Lean toolchain, of zan, and of the packages with the build files of Mathlib, so a build with Nix gets the same files each time. Run `nix-build zan.nix`, or import the file from a flake. Write it again after each change of Lean or of a package.

```console
zan export nix [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--out <FILE>` | The file to write. Default: `zan.nix`. |
| `--check` | Check that the file is current, and do not write it. |


## zan publish

Check the project, build it, run its tests, and push the tag of its version.

The version of a Lean package is a Git tag: version 1.2.0 of the lakefile gets the tag `v1.2.0`. Reservoir finds the tags of public repositories on GitHub by itself, so there is nothing to upload. zan asks you before it pushes the tag.

```console
zan publish [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--dry-run` | Do all the checks, the build and the tests, but push nothing. |
| `--no-verify` | Do not build the project and do not run its tests. |
| `--remote <NAME>` | The Git remote that gets the tag. The default is the remote of the current branch, else `origin`. |
| `-y, --yes` | Push the tag and do not ask. |


## zan build

Plan the build, check that no cached dependency compiles, then run `lake build`.

With `--offline`, zan and the git of Lake use no network, but a script in a lakefile can still use it.

```console
zan build [OPTIONS] [TARGETS]...
```

| Option | What it does |
| --- | --- |
| `<TARGETS>` | The targets. The default is the default targets of the workspace. |
| `--allow-build [<PKG>]` | Let Lake compile these dependencies that should come from the cache. With no value, all of them. `ZAN_ALLOW_BUILD=all\|PKG,...` does the same. For each build, add `allow-build = ["PKG"]` to the zan.toml next to the lakefile. `ZAN_BUILD_GATE=0` turns this check off, but Lake can then compile Mathlib for hours. |
| `--keep-going` | Build all that does not need a module that failed. This is the default. |
| `--fail-fast` | Start no new module after the first one that fails. This needs Lean v4.35.0 or later. |
| `--timings` | Write a report of the time that each module took to `.lake/zan/timings.html`, and the data to `timings.json` next to it. |
| `--engine <ENGINE>` | What builds the modules. The default is `lake`. With `auto`, a preview, zan builds them itself and writes the same files as Lake. Lake still does the builds that zan does not know. `ZAN_BUILD_ENGINE` does the same.<br>`auto`: zan builds the modules itself when it can. If not, Lake builds them. This is a preview.<br>`lake`: Lake builds the modules.<br>`native`: The same as `auto`, but zan also says why Lake does a build, and looks at each module of a build that is up to date. This is a preview. |
| `--verify-with-lake` | After a build with `--engine auto` or `--engine native`, ask Lake if it would build something again, and fail if it would. |


## zan plan

Show what a build would do, and do not do it.

zan keeps a trace index in `.lake/zan-trace-index` of the root package, and its kept answers beside it. You may delete these files, or all of `.lake`, at any time. On network file systems, zan uses no index. `--no-index` or `ZAN_TRACE_INDEX=0` turns it off.

```console
zan plan [OPTIONS] [TARGETS]...
```

| Option | What it does |
| --- | --- |
| `<TARGETS>` | The targets. |
| `--no-index` | Do not use the trace index in `.lake/zan-trace-index`. Compute the trace of each module from its files. `ZAN_TRACE_INDEX=0` does the same. |


## zan why-rebuild

Tell which input of a module is different from the last build

```console
zan why-rebuild [OPTIONS] <MODULE>
```

| Option | What it does |
| --- | --- |
| `<MODULE>` | The module name. |


## zan watch

Build the targets again each time a source file changes (preview).

Each round plans the build, checks it with the build gate, and runs `lake build TARGETS`, as `zan build` does. A change while Lake runs stops Lake and its `lean` processes. Press Ctrl-C to stop.

zan watches the files under the project root. It does not watch a package by path outside the root, or a directory behind a link.

```console
zan watch [OPTIONS] [TARGETS]...
```

| Option | What it does |
| --- | --- |
| `<TARGETS>` | The targets. |
| `--debounce <MS>` | The time to wait after the last change before a new round, in milliseconds. The default is 50. |


## zan run

Build an executable of the project and run it.

The program runs in the current directory, with the environment of the project. All after its name goes to the program, so the options of zan come before the name.

```console
zan run [OPTIONS] [NAME] [ARGS]...
       zan run [OPTIONS] -- [ARGS]...
```

Other names: `exe`.

| Option | What it does |
| --- | --- |
| `<NAME>` | The executable, then its arguments. With no name, zan runs the only executable of the project. `PACKAGE/NAME` is one of a dependency. |
| `--allow-build [<PKG>]` | Let Lake compile these dependencies that should come from the cache. With no value, all of them. This is the same as for `zan build`. |
| `--engine <ENGINE>` | What builds the modules. The default is `lake`. With `auto`, a preview, zan builds them itself and writes the same files as Lake. Lake still does the builds that zan does not know. `ZAN_BUILD_ENGINE` does the same.<br>`auto`: zan builds the modules itself when it can. If not, Lake builds them. This is a preview.<br>`lake`: Lake builds the modules.<br>`native`: The same as `auto`, but zan also says why Lake does a build, and looks at each module of a build that is up to date. This is a preview. |
| `--verify-with-lake` | After a build with `--engine auto` or `--engine native`, ask Lake if it would build something again, and fail if it would. |


## zan test

Check the build of the test driver, then run `lake test`.

The exit code is the one of Lake. If the driver is an executable or a library, zan plans its build and checks it as `zan build` does. zan does not know what a script driver builds, so it does not check that.

Lake has one test driver. To add more, put `drivers = ["NAME", "PKG/NAME"]` in the table `[test]` of the zan.toml next to the lakefile. Each one is a script, an executable or a library. zan runs the driver of Lake first, then these. If one fails, the others still run, and the exit code is that of the first one that failed. `lake test` does not read this setting.

```console
zan test [OPTIONS] [DRIVER]... [-- <ARGS>...]
```

| Option | What it does |
| --- | --- |
| `<DRIVER>` | Run only these test drivers of the project. The default is all. |
| `<ARGS>` | The arguments for each driver. A library takes none. |
| `--allow-build [<PKG>]` | Let Lake compile these dependencies that should come from the cache. With no value, all of them. This is the same as for `zan build`. |


## zan check

Check the build of the default targets, then run `lake check`.

`lake check` builds the project in a sandbox and checks its proofs with the checkers of the toolchain. The exit code is the one of Lake. A Lean with no `lake check` gives an error.

Lake needs a lake-manifest.json here. If the project has none, run `lake build` there first.

Options of zan come first. zan gives all from the first other argument on to Lake, for example `--paranoid`. `lake check --help` shows the options of Lake. With `--json`, stdout has only the report of Lake.

zan does not run a lakefile here, because only the sandbox of Lake can do that safely. It uses what an earlier command, such as `zan build`, saved. With nothing saved, it does not check the build.

```console
zan check [OPTIONS] [ARGS]...
```

| Option | What it does |
| --- | --- |
| `<ARGS>` | The arguments for Lake. |
| `--allow-build [<PKG>]` | Let Lake compile these dependencies that should come from the cache. With no value, all of them. This is the same as for `zan build`. |


## zan lint

Check the build of the linters, then run `lake lint`.

The exit code is the one of Lake. zan checks the build of the lint driver, and that of the modules for the linters of Lake. zan does not know what a script driver builds, so it does not check that.

Options of zan come first. zan gives all from the first other argument on to Lake, for example `--builtin-lint` or `-- ARGS`. `lake lint --help` shows the options of Lake.

```console
zan lint [OPTIONS] [ARGS]...
```

| Option | What it does |
| --- | --- |
| `<ARGS>` | The arguments for Lake. |
| `--allow-build [<PKG>]` | Let Lake compile these dependencies that should come from the cache. With no value, all of them. This is the same as for `zan build`. |


## zan toolchain install

Install toolchains

```console
zan toolchain install [OPTIONS] <TOOLCHAINS>...
```

| Option | What it does |
| --- | --- |
| `<TOOLCHAINS>` | The toolchain names, for example `stable` or `v4.21.0`. |


## zan toolchain list

List the installed and the available toolchains

```console
zan toolchain list [OPTIONS]
```

## zan toolchain uninstall

Remove toolchains

```console
zan toolchain uninstall [OPTIONS] <TOOLCHAINS>...
```

| Option | What it does |
| --- | --- |
| `<TOOLCHAINS>` | The toolchain names. |


## zan toolchain pin

Write `lean-toolchain` for this project

```console
zan toolchain pin [OPTIONS] [TOOLCHAIN]
```

| Option | What it does |
| --- | --- |
| `<TOOLCHAIN>` | The toolchain name. A channel such as `stable` is written as the release it names today, unless `--channel` is given. |
| `--override` | Set a directory override, as `elan override set` does, and do not write `lean-toolchain`. |
| `--path <PATH>` | The directory of the override. The default is the current directory. |
| `--unset` | Remove the override, as `elan override unset` does. |
| `--channel` | Write a channel such as `stable` as it is. The project then uses a new release when the channel moves. |


## zan toolchain default

Set the default toolchain

```console
zan toolchain default [OPTIONS] <TOOLCHAIN>
```

| Option | What it does |
| --- | --- |
| `<TOOLCHAIN>` | The toolchain name, or `none` to remove the default. |


## zan toolchain which

Write the path of a program in the active toolchain

```console
zan toolchain which [OPTIONS] <TOOL>
```

| Option | What it does |
| --- | --- |
| `<TOOL>` | The program name, for example `lean`. |


## zan toolchain show

Show the active toolchain and the reason for it

```console
zan toolchain show [OPTIONS]
```

## zan cache get

Download build artifacts for the workspace

```console
zan cache get [OPTIONS] [ITEMS]...
```

| Option | What it does |
| --- | --- |
| `<ITEMS>` | Packages, files or modules. The default is the full workspace. |
| `--service <NAME>` | The name of the cache service. |
| `--rev <REV>` | Get the artifacts for this revision. |
| `--mathlib` | Use the Mathlib cache protocol. |
| `--lake` | Use the Lake cache protocol. |
| `--force` | Download again, also when the artifacts are in the store. |
| `--needed` | Get only the Mathlib modules that the files of the project import, with their imports. This is for CI: after it, an import of a module that zan did not get makes `lake build` build that part of Mathlib from source. Run `zan cache get` to get all. |


## zan cache put

Upload the artifacts of a mappings file from the Lake cache to an S3 cache service, as `lake cache put` does.

The key is in `LAKE_CACHE_KEY` as `ID:SECRET`, and a session token can be in `LAKE_CACHE_SESSION_TOKEN`. The global `--toolchain` sets the toolchain of the upload.

```console
zan cache put [OPTIONS] <MAPPINGS>
```

| Option | What it does |
| --- | --- |
| `<MAPPINGS>` | The mappings file, for example from `lake build -o`. |
| `--package <NAME>` | The package of the outputs. The default is the root package. |
| `--service <NAME>` | The cache service. zan looks for it only in the Lake system configuration, as Lake does for uploads. |
| `--scope <SCOPE>` | Upload under this scope, as it is. |
| `--repo <REPO>` | Upload under this GitHub repository, as `owner/name`, with the platform and the toolchain. |
| `--platform <TARGET>` | The platform of the upload, for example `x86_64-unknown-linux-gnu`. |
| `--force-overwrite` | Replace the artifacts and the mappings file that are on the service. |
| `--max-transfers <N>` | The most uploads at the same time. Default: `16`. |


## zan cache stage

Copy the artifacts of a mappings file to a staging directory, as `lake cache stage` does

```console
zan cache stage [OPTIONS] <MAPPINGS> <DIR>
```

| Option | What it does |
| --- | --- |
| `<MAPPINGS>` | The mappings file, for example from `lake build -o`. |
| `<DIR>` | The staging directory. zan makes it if it does not exist. |
| `--force-overwrite` | Copy each artifact again, also if it is in the staging directory. |


## zan cache unstage

Copy the artifacts of a staging directory into the Lake cache and write their outputs files, as `lake cache unstage` does

```console
zan cache unstage [OPTIONS] <DIR> [PACKAGE]
```

| Option | What it does |
| --- | --- |
| `<DIR>` | The staging directory. |
| `<PACKAGE>` | The package of the outputs. The default is the root package. |
| `--service <NAME>` | The cache service that the outputs come from. |
| `--scope <SCOPE>` | The scope of the outputs on the service. It needs `--service`. |
| `--repo <REPO>` | The GitHub repository of the outputs on the service, as `owner/name`. It needs `--service`. |
| `--force-overwrite` | Replace the artifacts and the outputs files that are in the Lake cache. |


## zan cache put-staged

Upload the artifacts of a staging directory to an S3 cache service, as `lake cache put-staged` does.

The global `--toolchain` sets the toolchain of the upload. There is none by default.

```console
zan cache put-staged [OPTIONS] <DIR>
```

| Option | What it does |
| --- | --- |
| `<DIR>` | The staging directory. |
| `--rev <REV>` | The Git revision of the outputs. |
| `--service <NAME>` | The cache service. zan looks for it only in the Lake system configuration, as Lake does for uploads. |
| `--scope <SCOPE>` | Upload under this scope, as it is. |
| `--repo <REPO>` | Upload under this GitHub repository, as `owner/name`, with the platform and the toolchain. |
| `--platform <TARGET>` | The platform of the upload, for example `x86_64-unknown-linux-gnu`. |
| `--force-overwrite` | Replace the artifacts and the mappings file that are on the service. |
| `--max-transfers <N>` | The most uploads at the same time. Default: `16`. |


## zan cache clean

Remove all cached data from the store

```console
zan cache clean [OPTIONS]
```

## zan cache prune

Remove the data that no installed toolchain uses

```console
zan cache prune [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--ci` | Also remove the toolchains and the data that zan can download again. |
| `--dry-run` | Show what zan would remove, and do not remove it. |


## zan cache dir

Write the path of the store

```console
zan cache dir [OPTIONS]
```

## zan cache size

Show the disk use of the store and of each bucket

```console
zan cache size [OPTIONS]
```

## zan cache verify

Hash the Mathlib build trees in the store again, and mark a damaged tree to build again

```console
zan cache verify [OPTIONS]
```

## zan gc

Remove toolchains, Mathlib archives and other store data that no project uses

```console
zan gc [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--dry-run` | Show what zan would remove, and do not remove it. |
| `--keep-days <N>` | Keep a toolchain that zan used in the last N days, and the projects in the record of zan that somebody used in this time. The default is 30. |


## zan tool run

Run a tool for the active toolchain. `zanx TOOL ARGS` does the same.

zan builds the tool from source the first time, one time for each toolchain, and keeps it in the cache. The first run needs the network and can take some minutes. The tool then gets stdin, stdout and stderr with no change, and its exit code is the exit code of zan.

In a project, the tool gets the toolchain of the project and the environment of `lake env`, so it can import the modules that are built. zan does not build the project. Outside a project, the tool gets the default toolchain and can import only Lean itself.

The tool can also be a repository on GitHub, for example `leanprover/lean4export`. Its build runs its lakefile, so zan asks you before the first build of each commit. zan keeps only the program, so a tool that needs other files of its build can fail.

```console
zan tool run [OPTIONS] <TOOL> [-- <ARGS>...]
```

| Option | What it does |
| --- | --- |
| `<TOOL>` | The tool: `repl` (the REPL of leanprover-community), or OWNER/REPO on GitHub. zan takes the version of the tool with the name of the toolchain. Use `repl@v4.36.0` for another version: a tag, or a full commit. |
| `<ARGS>` | The arguments for the tool. |
| `--exe <NAME>` | The executable of the repository. The default is the only one, or the one with the name of the repository. |
| `-y, --yes` | Answer yes to the question before the first build. zan keeps the answer for this commit of this repository, until `zan cache clean`. |


## zan pool

Run many Lean commands on workers that have their imports loaded.

Each worker is a process of the REPL of leanprover-community. zan builds the REPL for the toolchain of the project at the first use. The pool reads the messages of the REPL from stdin, and writes the answers to stdout. A worker that needs too long or too much memory starts again, and the others go on.

Give each request an `id` to get the answers as soon as they are ready. `timeout` in a request is its time in seconds.

```console
zan pool [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--import <MODULE>` | A module that each worker loads before its first command. You can give this more than once. A command with the same imports then starts at once. |
| `-w, --workers <N>` | The number of workers. The default is as many as the CPUs and the memory allow. |
| `--threads-per-worker <N>` | The threads of each worker. The default shares the CPUs between the workers. |
| `--timeout <SECONDS>` | The time for one command in seconds. 0 is no limit. Default: `60`. |
| `--worker-mem <SIZE>` | The memory for one worker, for example `4GiB`. The memory of the `.olean` files does not count, because the workers share it. The default is an equal part of `--mem`. |
| `--max-requests <N>` | Start a worker again after this number of commands. The default is to do it only when the worker has grown. |
| `--listen <ADDRESS>` | Take requests from a socket instead of stdin: `unix:PATH` or `tcp:127.0.0.1:PORT`. Each connection has its own environments. |


## zan self update

Update zan

```console
zan self update [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--version <VERSION>` | Install this version. |
| `--dry-run` | Show what zan would do, and do not do it. |


## zan self install

Make the proxies next to zan, or take over the names of elan

```console
zan self install [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--as-elan` | Also put zan at the names in the `bin` directory of elan, so that VS Code runs zan. `zan elan restore` undoes it. |


## zan self uninstall

Remove zan, its proxies and the lines that the installer added to shell profiles. If a package manager installed zan, zan keeps the binary and names the command that removes it

```console
zan self uninstall [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--purge` | Also remove the store, the settings and the data directory of zan. |
| `-y, --yes` | Do not ask before `--purge` removes files. |


## zan elan restore

Undo `zan self install --as-elan`: put each file of elan back

```console
zan elan restore [OPTIONS]
```

## zan doctor

Find problems in the environment and show how to fix them

```console
zan doctor [OPTIONS]
```

| Option | What it does |
| --- | --- |
| `--deep` | Do the slow checks too. |
| `--network` | Check that the network hosts are reachable. |
| `--report` | Write a block with no private data for a bug report. |


## zan generate-shell-completion

Write a shell completion script to stdout

```console
zan generate-shell-completion [OPTIONS] <SHELL>
```

| Option | What it does |
| --- | --- |
| `<SHELL>` | The shell.<br>`bash`: Bash.<br>`elvish`: Elvish.<br>`fish`: Fish.<br>`nushell`: Nushell.<br>`powershell`: PowerShell.<br>`zsh`: Zsh. |


## zan help

Show help for a command, an error code or a topic

```console
zan help [OPTIONS] [TOPIC]...
```

| Option | What it does |
| --- | --- |
| `<TOPIC>` | A command (for example `cache get`), an error code (for example `Z0201`) or a topic. |


