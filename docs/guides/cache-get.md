---
title: Download build artifacts with zan cache get
nav: zan cache get
description: zan cache get downloads the compiled files of Mathlib and other packages, so that you do not build them.
status: planned v0.1
---
`zan cache get` will download the compiled files of the dependencies of a project, so that Lake does not build them. It will work for Mathlib and for packages that use the Lake cache.

Today, the command exits with an error:

```console
$ zan cache get
error: `zan cache get` is not available in zan 0.0.2. See https://github.com/tamnd/zan/issues/1 for the plan
```

Until it is available, use `lake exe cache get` in a Mathlib project. It works through the `lake` proxy as before.

## The plan for v0.1

- With the Mathlib protocol, the result must be the same files that `lake exe cache get` writes, bit for bit.
- When all files are already in place, the command must finish in less than 20 ms. Today `lake exe cache get` takes between 2.4 and 9.5 seconds in this case.
- A cold download of Mathlib at 1 Gb/s must take less than 15 seconds.
- With the Lake protocol, zan will get the artifacts from Reservoir and S3 caches. Upload comes later.
- The files go into the zan store one time. A second project with the same Mathlib version links them and does not download them again.

The command line already shows the planned options:

```console
$ zan cache get -h
Download build artifacts for the workspace

Usage: zan cache get [OPTIONS] [ITEMS]...

Arguments:
  [ITEMS]...  Packages, files or modules. The default is the full workspace

Options:
      --service <NAME>  The name of the cache service
      --rev <REV>       Get the artifacts for this revision
      --mathlib         Use the Mathlib cache protocol
      --lake            Use the Lake cache protocol
      --force           Download again, also when the artifacts are in the store
  -h, --help            Print help (see more with '--help')
```

After these lines, the help lists the global options.

The options can change before the release. This page will show real commands and output when the feature is on the main branch. Follow the progress in [issue #1](https://github.com/tamnd/zan/issues/1).
