---
title: Caches and records
description: The Lake cache in the zan store, and the records of the lake proxy in the store and in each project.
status: available
---
zan keeps three kinds of data next to the [store](/docs/concepts/store) objects. You can remove each of them at any time. zan or Lake makes the data again when it needs it.

| Data | Location | Written by |
| --- | --- | --- |
| The Lake cache | `lake-v1` in the store | Lake and `zan cache get --lake` |
| `lake --version` records | `lake-proxy-v1` in the store | the `lake` proxy |
| `lake env`, `lake serve` and `lake setup-file` records | `.lake/zan` in each project | the `lake` proxy |

## The Lake cache

Lake has a cache for build outputs. Its location is `LAKE_CACHE_DIR`. With elan, Lake puts the cache inside the toolchain directory, so each toolchain has its own cache, and removing a toolchain removes it.

The `lake` proxy sets `LAKE_CACHE_DIR` to `lake-v1` in the store:

```console
$ lake env printenv LAKE_CACHE_DIR
/home/ada/.cache/zan/lake-v1
```

`zan cache get --lake` downloads build outputs into the same directory, so `lake build` finds them. See [zan cache get](/docs/guides/cache-get).

If you set `LAKE_CACHE_DIR` yourself, zan keeps your value. If you set it to an empty value, it stays empty, and Lake uses no cache. The toolchain directories in the store stay unchanged, because Lake no longer writes into them.

## Records of the lake proxy

The `lake` proxy records the answers of some Lake commands and gives them again while their inputs stay the same. A record is never a guess. If zan cannot prove that the inputs are the same, it runs Lake.

- `lake --version`: one record for each toolchain, in `lake-proxy-v1/version-<hash>` in the store.
- `lake env` and `lake serve`: one record for each project, in `.lake/zan/env-v1.json`. `lake serve` uses the same variables as `lake env`.
- `lake setup-file`: one record for each request, in `.lake/zan/setup-file-v1/`.

[Fast lake env and lake setup-file](/docs/guides/fast-lake-env) explains the keys and the checks.

## What is not cached

- The Mathlib cache of `lake exe cache get` stays in `~/.cache/mathlib`. zan does not change it.
- zan does not cache builds. Lake builds as it does without zan.
