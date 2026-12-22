---
title: Download build outputs with zan cache get
nav: zan cache get
description: zan cache get --lake downloads the build outputs of your dependencies from a Lake cache service. The Mathlib cache part of zan cache get is planned.
status: available
---
`zan cache get` downloads the compiled files of the dependencies of a project, so that Lake does not build them. It has two parts, and only one works today:

| Command | What it gets | Status |
| --- | --- | --- |
| `zan cache get --lake` | Build outputs from a Lake cache service, as `lake cache get` of Lake 4.38 does | Available on the main branch |
| `zan cache get` | The Mathlib cache, as `lake exe cache get` does | Planned for v0.1 |

For a Mathlib project, keep using `lake exe cache get` for now. It works through the `lake` proxy as before.

## zan cache get --lake [[available]]

Lake 4.38 can download build outputs from a cache service with `lake cache get`. A service is Reservoir or a server with the S3 layout of Lake. `zan cache get --lake` does the same download:

1. It reads `lake-manifest.json` and takes the commit of each Git dependency. zan does not read the Git history.
2. For each package, it downloads the file that lists the outputs of that commit. Lake calls this the mappings file.
3. It writes one outputs file for each build step, with the same text as Lake.
4. It downloads the artifacts that are not in the Lake cache yet, on 16 threads. It checks the hash of each artifact. If a hash is wrong, it downloads the artifact again, at most 3 times.

The Lake cache is `LAKE_CACHE_DIR`, or `~/.cache/zan/lake-v1` if `LAKE_CACHE_DIR` is not set. The `lake` proxy gives Lake the same directory, so `lake build` finds the downloads. zan keeps one copy of each artifact in its [store](/docs/concepts/store) and puts a hard link in the Lake cache.

## Example with an S3 service

We could not show a download from a public service here. Reservoir had no outputs for the revisions that we tried, and the Mathlib server uses its own layout (see [Limits](#limits)). So we made a small package `greet`, built it with Lake 4.38, and served its outputs from a local HTTPS server with the S3 layout. The commands and the output below come from that test, on Linux with Lean v4.38.0-rc2.

The project `app` requires `greet`:

```toml
name = "app"
defaultTargets = ["App"]

[[require]]
name = "greet"
git = "/home/ada/src/greet"
rev = "main"

[[lean_lib]]
name = "App"
```

The service goes in the Lake configuration, `~/.lake/config.toml`, or the file in `LAKE_CONFIG`. zan reads the same file as Lake:

```toml
[[cache.service]]
name = "local"
kind = "s3"
artifactEndpoint = "https://127.0.0.1:8765/artifacts"
revisionEndpoint = "https://127.0.0.1:8765/revisions"
```

zan uses only HTTPS. Our test server had its own certificate, so we gave zan the file of its CA with `ZAN_CA_BUNDLE` (or `--cert`). After `lake update`, get the outputs of `greet`:

```console
$ zan cache get --lake --service local greet
greet: 3 artifacts downloaded (4.9 KiB), 0 in the cache
```

This took 0.14 s. A second run finds the files and downloads nothing. It took 0.018 s:

```console
$ zan cache get --lake --service local greet
greet: 0 artifacts downloaded (0 B), 3 in the cache
```

`lake build` then unpacks `greet` from the cache, and builds only the module of the project:

```console
$ lake build
✔ [5/13] Unpacked Greet.Basic
✔ [7/13] Unpacked Greet.Twice
✔ [9/13] Unpacked Greet
ℹ [11/13] Built App (432ms)
info: App.lean:2:0: "Hello, Ada! Hello, Ada!"
Build completed successfully (13 jobs).
```

The Lake cache now has the mappings file, the outputs files and the artifacts:

```console
$ cd ~/.cache/zan/lake-v1 && find . -type f | sort
./artifacts/5b1c78cefd1ea702.ltar
./artifacts/6cfa6d7c09428126.ltar
./artifacts/819dbbfced83eec7.ltar
./outputs/greet/aa8b653fb96421ab.json
./outputs/greet/b3054ce7574bd5ec.json
./outputs/greet/f73f9fd20719fafb.json
./revisions/greet/8d45846a2a19f22594a304a37e98162860fe1f3f.jsonl
```

For this service, zan asked for these two kinds of URL. The mappings file has the platform and the toolchain in its path:

```text
https://127.0.0.1:8765/revisions/pt/x86_64-unknown-linux-gnu/tc/leanprover--lean4---v4.38.0-rc2/<commit>.jsonl
https://127.0.0.1:8765/artifacts/<hash>.art
```

## Choose the service

zan picks the service as `lake cache get` does when it gets more than one package:

1. `--service <NAME>`. The name can be a service in the Lake configuration, or a `[[cache_service]]` in the `lakefile.toml` of a package.
2. The old variables `LAKE_CACHE_ARTIFACT_ENDPOINT` and `LAKE_CACHE_REVISION_ENDPOINT`. zan then gives the warning of Lake that these variables are deprecated.
3. For each package, its `downloadCacheService`, or else the default service. The default is `cache.defaultService` in the Lake configuration, or else Reservoir.

Without package names, zan gets all Git dependencies, and the service must be Reservoir:

```console
$ zan cache get --lake --service local
error[Z0309]: multi-package `cache get` requires a Reservoir service
hint: Name one package to use a different service
```

Name one package to use another service. `--rev <REV>` also works only with one package.

## Reservoir

Reservoir finds a package by its scope, for example `leanprover-community`. The scope comes from `lake-manifest.json`. A package that you require with a Git URL and no `scope` has no scope, and zan skips it:

```console
$ zan cache get --lake
note: greet: skipping non-Reservoir package without its own cache service
```

We tried Reservoir in a project that requires Mathlib at commit `c10f854c` with Lean v4.38.0-rc2. Reservoir had no outputs for any of the dependencies at these commits. The error text is the text of Lake:

```console
$ zan cache get --lake
note: mathlib: skipping non-Reservoir package without its own cache service
error[Z0102]: failed to download artifacts for some packages
  cause: plausible: leanprover-community/plausible: outputs not found for revision 727982a6e4429c9700b7922891dc1cc912858e55
  cause: LeanSearchClient: leanprover-community/LeanSearchClient: outputs not found for revision a80446b3b976e4057d01185d727bfe095cdd2ee5
  cause: importGraph: leanprover-community/importGraph: outputs not found for revision f056aa77bfb9d33973444dc50bde42e58afbdc39
  cause: proofwidgets: leanprover-community/proofwidgets: outputs not found for revision 1e899575261fdacba2dfae571817964af264aee9
  cause: aesop: leanprover-community/aesop: outputs not found for revision f87ccd51e281863b9c2122609584fed4e6146ead
  cause: Qq: leanprover-community/Qq: outputs not found for revision 8fd9207ab2d145907fc9e34d772fe56a188c195f
  cause: batteries: leanprover-community/batteries: outputs not found for revision 208461cbfb241b1a1c2bcb0b3f8e5d8f26a0d5a4
  cause: Cli: leanprover/Cli: outputs not found for revision 176e4337311004b244d9b1ff6574406153a40960
```

So we have not seen a real artifact download from Reservoir yet. The Reservoir requests of zan are covered by tests against a local server.

## Options

| Option | What it does |
| --- | --- |
| `[PACKAGE]...` | Get only these dependencies. A name that is not in `lake-manifest.json` is an error |
| `--service <NAME>` | Use this service for all packages |
| `--rev <REV>` | Get the outputs of this commit. Give the full hash. Only with one package |
| `--force` | Download the mappings file and the artifacts again, also when they are in the Lake cache |

With `--json`, zan writes one event for each package:

```console
$ zan --json cache get --lake --service local greet
{"zan":1,"type":"cache_get","t":3,"package":"greet","rev":"8d45846a2a19f22594a304a37e98162860fe1f3f","artifacts":3,"present":3,"downloaded":0,"bytes":0}
```

## Limits

- zan only downloads. There is no `put` and no staging. Use `lake cache put` and `lake cache stage` to upload.
- There is no `--scope` option yet. If a package names an S3 service with package scopes as its `downloadCacheService`, zan skips the package with the warning of Lake.
- zan reads the cache settings of a package only from `lakefile.toml`. A package with a `lakefile.lean` gets the default settings, because zan does not run Lean to read it. Its `[[cache_service]]` entries, `downloadCacheService`, `platformIndependent` and `fixedToolchain` are not seen.
- Mathlib has a `lakefile.lean`. Its Lake cache at `lakecache.mathlib.org` uses a layout of the Mathlib cache tool, with the Mathlib commit in the path. `zan cache get --lake` does not read that layout.
- The platform names for macOS and Windows are not yet checked against a Lean build.

## The Mathlib cache [[planned v0.1]]

`zan cache get` without `--lake` will download the Mathlib cache in place of `lake exe cache get`. Today it stops with an error:

```console
$ zan cache get
error: `zan cache get` is not available in zan 0.0.2. See https://github.com/tamnd/zan/issues/1 for the plan
```

The plan for v0.1:

- The result must be the same files that `lake exe cache get` writes, bit for bit.
- When all files are already in place, the command must finish in less than 20 ms. Today `lake exe cache get` takes between 2.4 and 9.5 seconds in this case.
- A cold download of Mathlib at 1 Gb/s must take less than 15 seconds.
- The files go into the zan store one time. A second project with the same Mathlib version links them and does not download them again.

Follow the progress in [issue #1](https://github.com/tamnd/zan/issues/1).
