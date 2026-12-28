---
title: Publish a library
description: Check a new version of your library, tag it and make it show up on Reservoir.
---
In Lean, a version of a library is a Git tag such as `v1.2.0` in its repository. There is no server to upload to: [Reservoir](https://reservoir.lean-lang.org), the site that lists Lean libraries, looks at GitHub by itself. `zan publish` checks that the version is ready, then makes the tag and pushes it.

## Before the first version

Give the library a version and a short description in `lakefile.toml`:

```toml
name = "my-lib"
version = "0.1.0"
description = "Facts about prime numbers"
license = "Apache-2.0"
```

In a `lakefile.lean`, the version is `version := v!"0.1.0"`.

Reservoir lists a library when all of this is true:

- Its repository is public on GitHub and isn't a fork.
- `lakefile.toml` and `lake-manifest.json` are in the top folder.
- It has a `LICENSE` file with an open source license.
- It has at least 2 stars.

Your library is useful without Reservoir too. Anybody can add it with its GitHub address.

## Publish a version

Commit and push your work, then try it out first:

```sh
zan publish --dry-run
```

This does all the checks, builds the library and runs its tests, and changes nothing. zan stops if:

- a file isn't committed, or the last commit isn't on the server
- the lakefile has no version, or that version has a tag already
- `lake-manifest.json` doesn't match the lakefile

It lists all the problems at once, so you can fix them together. Then publish:

```sh
zan publish
```

zan asks you before it pushes the tag. In a script, `--yes` answers the question.

Reservoir looks for new versions about once a day.

## The next version

Raise the version in the lakefile, commit it, push it and run `zan publish` again. A version that is published doesn't change: if you find a mistake, publish a new one.

## Good to know

- `zan publish` pushes to the server that your branch follows, or to `origin`. To choose another, use `--remote`.
- `--no-verify` skips the build and the tests, for example when your CI ran them on the same commit.
- `zan publish` uploads no finished builds. To save your users the build, see `zan cache put` in the [commands](/docs/reference/commands).
