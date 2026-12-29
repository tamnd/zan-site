# JSON output

With `--json`, the last line of a command is its result, and `data` in this line is what the command did or found. This page lists the fields of `data` for each command. [Use zan in scripts](/docs/guides/scripts) shows how to read them.

A name such as `toolchains[].name` is the field `name` of each entry in the list `toolchains`.

New versions of zan can add fields, and new values of a field. So skip what your script doesn't know. [What stays the same](/docs/reference/stability) says when a field can go away.

If a command fails, `data` can be `null`.

There is also a [JSON Schema](https://zan.tamnd.com/schemas/json-events-v1.json) of these lines, for programs that check their input or make types from it. The definition for `zan toolchain list` is `#/$defs/toolchain-list`, and the other commands follow the same rule.

## zan new

| Field | Type | What it says |
| --- | --- | --- |
| `name` | text | The name of the project. |
| `path` | text | The directory of the project. |
| `template` | text | The template. Values: `std`, `exe`, `lib`, `math-lax`, `math`. |
| `config` | text | The name of the lakefile. |
| `toolchain` | text | The toolchain in `lean-toolchain`. |
| `installed` | true or false | The toolchain is installed. |
| `files` | list of texts | The files that zan wrote, or `null` if Lake wrote them. |

## zan init

| Field | Type | What it says |
| --- | --- | --- |
| `name` | text | The name of the project. |
| `path` | text | The directory of the project. |
| `template` | text | The template. Values: `std`, `exe`, `lib`, `math-lax`, `math`. |
| `config` | text | The name of the lakefile. |
| `toolchain` | text | The toolchain in `lean-toolchain`. |
| `installed` | true or false | The toolchain is installed. |
| `files` | list of texts | The files that zan wrote, or `null` if Lake wrote them. |

## zan add

| Field | Type | What it says |
| --- | --- | --- |
| `written` | list of texts | The files that zan wrote. |
| `changed` | number | The number of packages that zan checked out or changed, or `null` if this failed. |

## zan remove

| Field | Type | What it says |
| --- | --- | --- |
| `written` | list of texts | The files that zan wrote. |
| `changed` | number | The number of packages that zan checked out or changed, or `null` if this failed. |

## zan update

| Field | Type | What it says |
| --- | --- | --- |
| `written` | list of texts | The files that zan wrote. |
| `changed` | number | The number of packages that zan checked out or changed, or `null` if this failed. |

`data` is `null` if Lake did the update.

With `--dry-run`:

| Field | Type | What it says |
| --- | --- | --- |
| `would_write` | list of texts | The files that zan would write. |
| `would_change` | number | The packages that would change. |

## zan upgrade

| Field | Type | What it says |
| --- | --- | --- |
| `package` | text | The package that you upgrade. |
| `rev` | text | Its new revision. |
| `toolchain` | object | The toolchain before and after. |
| `toolchain.old` | text | The toolchain before. |
| `toolchain.new` | text | The toolchain after. |
| `requires` | list of objects | The changed `require`s of the lakefile. |
| `requires[].name` | text | The package. |
| `requires[].old` | text | The revision before, or `null` if there was none. |
| `requires[].new` | text | The new revision. |
| `packages` | list of objects | The changed packages. |
| `packages[].name` | text | The name. |
| `packages[].old` | text | The commit or the directory before, or `null` if the package is new. |
| `packages[].new` | text | The commit or the directory after, or `null` if the package is gone. |
| `packages[].why` | text | Why it changed. |
| `build` | text | The build that tests the upgrade. Values: `not-run`, `skipped`, `ok`, `failed`. |
| `applied` | true or false | The project has the new versions. |

For a package that is at this revision already:

| Field | Type | What it says |
| --- | --- | --- |
| `package` | text | The package. |
| `rev` | text | The revision that it asks for. |
| `applied` | true or false | It is `false`: there was nothing to change. |

## zan sync

| Field | Type | What it says |
| --- | --- | --- |
| `packages` | number | The Git packages in the manifest. |
| `checked_out` | number | The packages that zan checked out. |
| `kept` | list of texts | The packages that stay as they are, because they have changes of yours. |
| `written` | list of texts | The files that zan wrote. |
| `mathlib_cache` | true or false | zan got the build files of Mathlib. |

With `--check`:

| Field | Type | What it says |
| --- | --- | --- |
| `missing` | list of texts | What is missing or wrong, as messages. |
| `toolchain` | true or false | The toolchain is installed. |
| `commits` | number | The Git packages in the manifest. |
| `archives` | number | The Mathlib files that zan looked for, or `null` if it did not look. |
| `not_checked` | list of texts | The packages whose build zan did not check. |
| `hashes` | object | The result of `--hashes`, or `null`. |
| `hashes.clones` | number | The packages whose source zan compared. |
| `hashes.modules` | number | The modules whose build zan compared. |
| `hashes.modules_not_checked` | number | The modules with no saved hashes. |
| `hashes.packages` | list of objects | The packages with a difference. |
| `hashes.packages[].name` | text | The name. |
| `hashes.packages[].changed` | list of texts | The changed source files. Only there if zan compared the source. |
| `hashes.packages[].untracked` | list of texts | The files that are not in Git. Only there if zan compared the source. |
| `hashes.packages[].filters` | list of texts | The files that zan did not compare, because Git changes them at checkout. Only there if zan compared the source. |
| `hashes.packages[].build_files` | list of objects | The changed build files. Only there if zan compared the build. |
| `hashes.packages[].build_files[].module` | text | The module. |
| `hashes.packages[].build_files[].path` | text | The file. |
| `hashes.packages[].build_files[].why` | text | What is wrong with it. |

## zan lock

| Field | Type | What it says |
| --- | --- | --- |
| `written` | list of texts | The files that zan wrote. |

With `--check`:

| Field | Type | What it says |
| --- | --- | --- |
| `differences` | number | The differences between the lakefile and the manifest. |
| `not_checked` | list of texts | The packages that zan could not check, with the reason. |
| `ignored` | list of texts | The files that the check does not read. |

With `--normalize`:

| Field | Type | What it says |
| --- | --- | --- |
| `file` | text | The manifest. |
| `changed` | true or false | zan wrote the file again. |

## zan tree

| Field | Type | What it says |
| --- | --- | --- |
| `root` | object | The project. |
| `root.name` | text | The name. |
| `root.toolchain` | text | The `lean-toolchain`, or `null`. |
| `root.requires` | list of objects | The `require`s, or `null` if zan did not read them. |
| `root.requires[].name` | text | The package that it requires. |
| `root.requires[].file` | text | The lakefile. |
| `root.requires[].line` | number | The line, or `null`. |
| `root.requires[].rev` | text | The revision, or `null`. |
| `root.not_read` | text | Why zan did not read all `require`s, or `null`. |
| `packages` | list of objects | The packages. |
| `packages[].name` | text | The name. |
| `packages[].rev` | text | The commit. For a path package, the directory. |
| `packages[].input_rev` | text | The revision in the `require`, or `null`. |
| `packages[].inherited` | true or false | Another package requires it, not the project. |
| `packages[].toolchain` | text | The `lean-toolchain`, or `null`. |
| `packages[].missing` | true or false | The package is not on the disk. |
| `packages[].requires` | list of objects | The `require`s, or `null` if zan did not read them. |
| `packages[].requires[].name` | text | The package that it requires. |
| `packages[].requires[].file` | text | The lakefile. |
| `packages[].requires[].line` | number | The line, or `null`. |
| `packages[].requires[].rev` | text | The revision, or `null`. |
| `packages[].not_read` | text | Why zan did not read all `require`s, or `null`. |
| `not_reached` | list of texts | The packages in the manifest that no `require` leads to. |

Next to `data`, the line has:

| Field | Type | What it says |
| --- | --- | --- |
| `summary` | object | The counts. |
| `summary.packages` | number | The packages in the manifest. |
| `summary.missing` | number | The packages that are not on the disk. |

## zan why

| Field | Type | What it says |
| --- | --- | --- |
| `package` | text | The package. |
| `root` | true or false | The package is the project itself. |
| `rev` | text | The commit. For a path package, the directory. `null` for the project. |
| `input_rev` | text | The revision in the `require`, or `null`. |
| `pinned_by` | object | What decided the revision, or `null` if zan does not know it. |
| `pinned_by.kind` | text | The manifest of a package, or a `require`. Values: `manifest`, `require`. |
| `pinned_by.package` | text | The package with this file. |
| `pinned_by.file` | text | The file. |
| `pinned_by.line` | number | The line, or `null`. Only there if `kind` is `require`. |
| `chains` | list of objects | The ways from the project to the package. |
| `chains[].steps` | list of objects | The `require`s, from the project on. |
| `chains[].steps[].package` | text | The package with the `require`. |
| `chains[].steps[].file` | text | Its lakefile. |
| `chains[].steps[].line` | number | The line, or `null`. |
| `chains[].steps[].rev` | text | The revision in the `require`, or `null`. |
| `chains[].used` | true or false | This way decided the revision, or `null` if zan does not know it. |
| `chains_total` | number | The number of all ways. |
| `chains_cut` | true or false | There are more ways than zan counted. |
| `not_read` | list of objects | The packages whose `require`s zan did not read. |
| `not_read[].package` | text | The name. |
| `not_read[].why` | text | The reason. |

Next to `data`, the line has:

| Field | Type | What it says |
| --- | --- | --- |
| `summary` | object | The counts. |
| `summary.chains` | number | The ways from the project to the package. |

## zan outdated

| Field | Type | What it says |
| --- | --- | --- |
| `toolchain` | text | The toolchain of the project. |
| `packages` | list of objects | The packages. |
| `packages[].name` | text | The name. |
| `packages[].kind` | text | A Git package or a directory. Values: `git`, `path`. |
| `packages[].inherited` | true or false | Another package requires it, not the project. |
| `packages[].url` | text | The Git repository. Only there if `kind` is `git`. |
| `packages[].parent` | text | The package that decides the revision, or `null`. Only there if `kind` is `git`. |
| `packages[].current` | object | The version now. Only there if `kind` is `git`. |
| `packages[].current.rev` | text | The tag of the commit, or `null`. |
| `packages[].current.commit` | text | The commit. |
| `packages[].current.input_rev` | text | The revision in the `require`, or `null`. |
| `packages[].compatible` | object | The newest version for the toolchain of the project, or `null`. Only there if `kind` is `git`. |
| `packages[].compatible.rev` | text | The tag, the branch or the commit. |
| `packages[].compatible.commit` | text | The commit. |
| `packages[].compatible.tag` | true or false | `rev` is a tag. |
| `packages[].compatible.rule` | text | How zan found this version. `unchecked` means that zan did not see its toolchain. Values: `release-tag`, `reservoir`, `other-tag`, `branch-tip`, `same-minor`, `older`, `unchecked`. |
| `packages[].compatible.toolchain` | text | Its `lean-toolchain`, or `null` if zan does not know it. |
| `packages[].latest` | object | The newest version, or `null`. Only there if `kind` is `git`. |
| `packages[].latest.rev` | text | The tag or the branch. |
| `packages[].latest.commit` | text | The commit. |
| `packages[].latest.tag` | true or false | `rev` is a tag. |
| `packages[].latest.toolchain` | text | Its `lean-toolchain`, or `null` if zan does not know it. |
| `packages[].error` | object | Why there is no answer, or `null`. Only there if `kind` is `git`. |
| `packages[].error.code` | text | The error code. |
| `packages[].error.message` | text | The message. |

Next to `data`, the line has:

| Field | Type | What it says |
| --- | --- | --- |
| `summary` | object | The counts. |
| `summary.packages` | number | The packages in the manifest. |
| `summary.checked` | number | The Git packages that zan checked. |
| `summary.failed` | number | The Git packages with an error. |
| `summary.pack_bytes` | number | The size of the Git downloads. |

## zan vendor

| Field | Type | What it says |
| --- | --- | --- |
| `dir` | text | The directory of the copies. |
| `packages` | number | The Git packages in the manifest. |
| `copied` | number | The new copies. |
| `removed` | number | The old copies that are gone. |

## zan pack

| Field | Type | What it says |
| --- | --- | --- |
| `file` | text | The bundle. |
| `bytes` | number | Its size. |
| `id` | text | Its id. The same content gives the same id. |
| `toolchain` | text | The toolchain in it. |
| `platforms` | list of texts | The platforms that it works on. |
| `not_in_bundle` | list of texts | The packages whose build is not in it. |
| `mathlib_check_ms` | number | The time to check the Mathlib files, or `null` if there are none. |

## zan pack import

| Field | Type | What it says |
| --- | --- | --- |
| `file` | text | The bundle. |
| `id` | text | Its id. |
| `toolchain` | text | The toolchain in it. |
| `git_new` | number | The commits that are new in the store. |
| `git_present` | number | The commits that the store had before. |
| `mathlib_new` | number | The Mathlib files that are new in the store. |
| `mathlib_present` | number | The Mathlib files that the store had before. |
| `mathlib_kept` | number | The Mathlib files that the store has with other content. zan kept its own. |

## zan export nix

| Field | Type | What it says |
| --- | --- | --- |
| `file` | text | The Nix file. |
| `toolchain` | text | The toolchain in it. |
| `packages` | number | The packages in it. |
| `mathlib_files` | number | The Mathlib files in it. |
| `current` | true or false | The file was up to date before. |

`data` is `null` if the build in `zan.nix` runs it.

## zan publish

| Field | Type | What it says |
| --- | --- | --- |
| `package` | text | The name of the package. |
| `version` | text | Its version. |
| `tag` | text | The Git tag. |
| `commit` | text | The commit of the tag. |
| `remote` | text | The Git remote. |
| `dry_run` | true or false | zan published nothing, because of `--dry-run`. |
| `pushed` | true or false | The tag is on the remote. |

## zan build

| Field | Type | What it says |
| --- | --- | --- |
| `builder` | text | Who did the build. Values: `zan`, `lake`. |
| `built` | number | The modules that zan built, or `null` if Lake did the build. |
| `up_to_date` | number | The modules that needed no work, or `null` if Lake did the build. |
| `failed` | number | The modules with an error, or `null` if Lake did the build. |

## zan plan

| Field | Type | What it says |
| --- | --- | --- |
| `tag` | text | The Lean version. |
| `githash` | text | The commit of Lean. |
| `exact` | true or false | zan knows for each module what Lake does. |
| `why_not_exact` | text | Why `exact` is false, or `null`. |
| `counts` | object | The length of each list. |
| `counts.builds` | number | The modules in `builds`. |
| `counts.restores` | number | The modules in `restores`. |
| `counts.may_build` | number | The modules in `may_build`. |
| `counts.mismatch` | number | The modules in `mismatch`. |
| `counts.unknown` | number | The modules in `unknown`. |
| `counts.up_to_date` | number | The modules in `up_to_date`. |
| `counts.objects` | number | The files in `objects`. |
| `counts.links` | number | The files in `links`. |
| `builds` | list of objects | The modules that Lake builds. |
| `builds[].module` | text | The module. |
| `builds[].package` | text | Its package, or `null`. |
| `builds[].reason` | text | The reason. |
| `builds[].kind` | text | The kind of the reason. Values: `untested-lake`, `custom-target`, `native-libs`, `postpone-compile`, `platform-target`, `not-utf8`, `imports-itself`, `missing-artifact`, `import`, `ambiguous`, `missing-source`, `header`, `cycle`, `trace`, `config`, `artifact`, `cache-service`, `checkout`, `hidden`. Only there if it is in `unknown`. |
| `builds[].job` | text | The word that Lake prints for this job. Values: `replayed`, `reused`, `unpacked`. Only there if it is in `restores`. |
| `restores` | list of objects | The modules that Lake restores. |
| `restores[].module` | text | The module. |
| `restores[].package` | text | Its package, or `null`. |
| `restores[].reason` | text | The reason. |
| `restores[].kind` | text | The kind of the reason. Values: `untested-lake`, `custom-target`, `native-libs`, `postpone-compile`, `platform-target`, `not-utf8`, `imports-itself`, `missing-artifact`, `import`, `ambiguous`, `missing-source`, `header`, `cycle`, `trace`, `config`, `artifact`, `cache-service`, `checkout`, `hidden`. Only there if it is in `unknown`. |
| `restores[].job` | text | The word that Lake prints for this job. Values: `replayed`, `reused`, `unpacked`. Only there if it is in `restores`. |
| `may_build` | list of objects | The modules that Lake builds only if the build of an import changes. |
| `may_build[].module` | text | The module. |
| `may_build[].package` | text | Its package, or `null`. |
| `may_build[].reason` | text | The reason. |
| `may_build[].kind` | text | The kind of the reason. Values: `untested-lake`, `custom-target`, `native-libs`, `postpone-compile`, `platform-target`, `not-utf8`, `imports-itself`, `missing-artifact`, `import`, `ambiguous`, `missing-source`, `header`, `cycle`, `trace`, `config`, `artifact`, `cache-service`, `checkout`, `hidden`. Only there if it is in `unknown`. |
| `may_build[].job` | text | The word that Lake prints for this job. Values: `replayed`, `reused`, `unpacked`. Only there if it is in `restores`. |
| `mismatch` | list of objects | The modules with a custom target whose hash is not the saved one. |
| `mismatch[].module` | text | The module. |
| `mismatch[].package` | text | Its package, or `null`. |
| `mismatch[].reason` | text | The reason. |
| `mismatch[].kind` | text | The kind of the reason. Values: `untested-lake`, `custom-target`, `native-libs`, `postpone-compile`, `platform-target`, `not-utf8`, `imports-itself`, `missing-artifact`, `import`, `ambiguous`, `missing-source`, `header`, `cycle`, `trace`, `config`, `artifact`, `cache-service`, `checkout`, `hidden`. Only there if it is in `unknown`. |
| `mismatch[].job` | text | The word that Lake prints for this job. Values: `replayed`, `reused`, `unpacked`. Only there if it is in `restores`. |
| `unknown` | list of objects | The modules that zan has no answer for. |
| `unknown[].module` | text | The module. |
| `unknown[].package` | text | Its package, or `null`. |
| `unknown[].reason` | text | The reason. |
| `unknown[].kind` | text | The kind of the reason. Values: `untested-lake`, `custom-target`, `native-libs`, `postpone-compile`, `platform-target`, `not-utf8`, `imports-itself`, `missing-artifact`, `import`, `ambiguous`, `missing-source`, `header`, `cycle`, `trace`, `config`, `artifact`, `cache-service`, `checkout`, `hidden`. Only there if it is in `unknown`. |
| `unknown[].job` | text | The word that Lake prints for this job. Values: `replayed`, `reused`, `unpacked`. Only there if it is in `restores`. |
| `up_to_date` | list of texts | The modules that need no work. |
| `objects` | list of objects | The object files. |
| `objects[].target` | text | The target of Lake. |
| `objects[].package` | text | The package. |
| `objects[].file` | text | The path. |
| `objects[].action` | text | What Lake does. Values: `up-to-date`, `restores`, `builds`, `may-build`, `unknown`. |
| `objects[].reason` | text | The reason, or `null`. |
| `links` | list of objects | The static libraries and the executables. |
| `links[].target` | text | The target of Lake. |
| `links[].package` | text | The package. |
| `links[].file` | text | The path. |
| `links[].action` | text | What Lake does. Values: `up-to-date`, `restores`, `builds`, `may-build`, `unknown`. |
| `links[].reason` | text | The reason, or `null`. |
| `not_planned` | list of texts | The parts of the build that zan does not plan. |

## zan why-rebuild

| Field | Type | What it says |
| --- | --- | --- |
| `module` | text | The module, or `null`. |
| `verdict` | text | The answer. Values: `up-to-date`, `rebuilds`, `may-rebuild`, `restores`, `unknown`. |
| `chain` | list of objects | The imports from the module to the one that changed. |
| `chain[].module` | text | The module. |
| `chain[].action` | text | What Lake does with it. Values: `up-to-date`, `builds`, `restores`, `may-build`, `mismatch`, `unknown`. |
| `cause` | object | What changed, or `null` if the module is up to date. |
| `cause.kind` | text | The kind of change. Values: `toolchain`, `source`, `option`, `setting`, `imports`, `import-artifacts`, `extra-dep`, `libs`, `platform`, `inputs`, `dep-hash`, `no-trace`, `artifact`, `build`, `restore`, `download`, `mismatch`, `unknown`. |
| `cause.input` | text | The part that changed, such as a file or the name of an option. |
| `cause.recorded` | text | The value of the last build, or `null`. |
| `cause.current` | text | The value now, or `null`. |
| `cause.text` | text | The answer as a sentence. |
| `cause.unknown_kind` | text | Why zan does not know, or `null`. The words are those of `zan plan`. Values: `untested-lake`, `custom-target`, `native-libs`, `postpone-compile`, `platform-target`, `not-utf8`, `imports-itself`, `missing-artifact`, `import`, `ambiguous`, `missing-source`, `header`, `cycle`, `trace`, `config`, `artifact`, `cache-service`, `checkout`, `hidden`. |

## zan run

For a build that failed. If it works, stdout is the output of the program:

| Field | Type | What it says |
| --- | --- | --- |
| `builder` | text | Who did the build. Values: `zan`, `lake`. |
| `built` | number | The modules that zan built, or `null` if Lake did the build. |
| `up_to_date` | number | The modules that needed no work, or `null` if Lake did the build. |
| `failed` | number | The modules with an error, or `null` if Lake did the build. |

## zan test

| Field | Type | What it says |
| --- | --- | --- |
| `drivers` | list of objects | The test drivers that ran. |
| `drivers[].name` | text | The driver, or `null` for the one that Lake runs. |
| `drivers[].ok` | true or false | The tests passed. |

## zan lint

| Field | Type | What it says |
| --- | --- | --- |
| `lake` | list of texts | The arguments of the `lake` that zan ran. |

## zan toolchain install

| Field | Type | What it says |
| --- | --- | --- |
| `paths` | list of texts | The directories of the toolchains. |

## zan toolchain list

| Field | Type | What it says |
| --- | --- | --- |
| `toolchains` | list of objects | The installed toolchains. |
| `toolchains[].name` | text | The name. |
| `toolchains[].path` | text | The directory. |
| `toolchains[].source` | text | The program that installed it. Values: `zan`, `elan`. |
| `toolchains[].bytes` | number | The disk use. Only there if zan measured it. |
| `available` | object | The newest release of each channel. It is empty if zan did not get the list of releases. |
| `available.stable` | text | The newest stable release. Only there if there is one. |
| `available.beta` | text | The newest release candidate. Only there if there is one. |
| `available.nightly` | text | The newest nightly release. Only there if there is one. |

## zan toolchain uninstall

| Field | Type | What it says |
| --- | --- | --- |
| `removed` | list of texts | The toolchains that are gone. |

## zan toolchain pin

| Field | Type | What it says |
| --- | --- | --- |
| `name` | text | The name that zan wrote to `lean-toolchain`. |
| `resolved` | text | The release of this name. |
| `path` | text | The `lean-toolchain` file. |
| `old` | text | The name before, or `null` if there was no file. |
| `changed` | true or false | The file is new or different. |

With `--override`:

| Field | Type | What it says |
| --- | --- | --- |
| `path` | text | The directory with the override. |
| `name` | text | The name of the toolchain. |
| `resolved` | text | The release of this name. |

With `--override --unset`:

| Field | Type | What it says |
| --- | --- | --- |
| `path` | text | The directory. |
| `old` | text | The override that is gone, or `null` if there was none. |

## zan toolchain default

| Field | Type | What it says |
| --- | --- | --- |
| `name` | text | The new default, or `null` after `zan toolchain default none`. |
| `resolved` | text | The release of this name, or `null`. |

## zan toolchain which

| Field | Type | What it says |
| --- | --- | --- |
| `name` | text | The active toolchain. |
| `program` | text | The name of the program. |
| `path` | text | The file of the program. |

## zan toolchain show

| Field | Type | What it says |
| --- | --- | --- |
| `name` | text | The active toolchain. |
| `channel` | text | The channel that gave this release, such as `stable`, or `null`. |
| `reason` | object | Why this toolchain is active. |
| `reason.kind` | text | What names the toolchain. Values: `argument`, `environment`, `override`, `toolchain-file`, `leanpkg-file`, `in-toolchain-dir`, `default`. |
| `reason.path` | text | The file or directory, or `null`. |
| `installed` | true or false | The toolchain is installed. |
| `path` | text | Its directory, or `null` if it is not installed. |
| `source` | text | The program that installed it, or `null`. Values: `zan`, `elan`. |

## zan cache get

| Field | Type | What it says |
| --- | --- | --- |
| `backend` | text | The cache. It is `mathlib`. |
| `needed` | true or false | zan got only the modules that the project needs. |
| `leantar` | text | The `leantar` that unpacked the files: the one of zan, or the one of the toolchain. Values: `fork`, `toolchain`. |
| `leantar_failures` | number | How often the `leantar` of the toolchain took over. |
| `closure` | text | A hash of the modules. It is the same for the same files. Only there if `needed` is true. |
| `modules` | number | The modules. |
| `cached` | number | The files that were in the store before. |
| `downloaded` | number | The files that zan downloaded. |
| `bytes` | number | The size of the downloads. |
| `missing` | number | The files that the cache does not have. |
| `unpacked` | number | The files that zan unpacked. |
| `up_to_date` | number | The modules that were in place before. |
| `linked` | number | The modules that zan linked from the store. |

`data` is `null` if the Mathlib of the project is in a shared directory.

With `--lake`:

| Field | Type | What it says |
| --- | --- | --- |
| `packages` | list of objects | The packages. |
| `packages[].name` | text | The name. |
| `packages[].rev` | text | The commit. |
| `packages[].artifacts` | number | The files of the build. |
| `packages[].present` | number | The files that were there before. |
| `packages[].downloaded` | number | The files that zan downloaded. |
| `packages[].bytes` | number | The size of the downloads. |

## zan cache put

| Field | Type | What it says |
| --- | --- | --- |
| `rev` | text | The commit. |
| `artifacts` | number | The files of the build. |
| `uploaded` | number | The files that zan uploaded. |
| `present` | number | The files that the cache had before. |
| `bytes` | number | The size of the uploads. |
| `mappings` | text | What zan did with the list of the files. `different` means that the cache has another list, and zan did not replace it. Values: `uploaded`, `replaced`, `same`, `different`, `not-compared`. |

## zan cache stage

| Field | Type | What it says |
| --- | --- | --- |
| `dir` | text | The directory with the copies. |
| `artifacts` | number | The files of the build. |
| `copied` | number | The files that zan copied. |
| `kept` | number | The files that were there before. |
| `bytes` | number | The size of the copied files. |

## zan cache unstage

| Field | Type | What it says |
| --- | --- | --- |
| `package` | text | The name of the package. |
| `artifacts` | number | The files of the build. |
| `placed` | number | The files that zan copied to the cache. |
| `kept` | number | The files that were in the cache before. |
| `bytes` | number | The size of the copied files. |
| `outputs` | number | The records of builds that zan wrote. |
| `outputs_kept` | number | The records of builds that were there before. |

## zan cache put-staged

| Field | Type | What it says |
| --- | --- | --- |
| `rev` | text | The commit. |
| `artifacts` | number | The files of the build. |
| `uploaded` | number | The files that zan uploaded. |
| `present` | number | The files that the cache had before. |
| `bytes` | number | The size of the uploads. |
| `mappings` | text | What zan did with the list of the files. `different` means that the cache has another list, and zan did not replace it. Values: `uploaded`, `replaced`, `same`, `different`, `not-compared`. |

## zan cache clean

| Field | Type | What it says |
| --- | --- | --- |
| `path` | text | The directory of the store. |
| `entries` | number | The files and directories that are gone. |
| `bytes` | number | Their size. |
| `busy` | list of texts | The paths that stay, because another process uses them. |

`data` is `null` if there is no store yet.

## zan cache prune

| Field | Type | What it says |
| --- | --- | --- |
| `objects` | number | The files of the store that are gone. |
| `tmp` | number | The old temporary files that are gone. |
| `compiled` | number | The compiled files that are gone, because no build used them for a long time. |
| `buckets` | list of texts | The parts of an older store that are gone. |
| `bytes` | number | The size of all that is gone. |
| `linked` | number | The files that stay, because a project shares them. |
| `young` | number | The files that stay, because they are new. |
| `young_bytes` | number | Their size. |
| `young_until_ms` | number | The time when the last of them is old, in milliseconds since 1970, or `null`. |
| `busy` | number | The temporary files that stay, because a process uses them. |
| `trees` | number | The file lists of the store that are gone. |
| `dry_run` | true or false | zan removed nothing, because of `--dry-run`. |
| `toolchains` | number | The toolchains that are gone, because of `--ci`. |
| `entries` | number | The downloads that are gone, because of `--ci`. |
| `entry_bytes` | number | Their size. |

`data` is `null` if there is no store yet.

## zan cache dir

| Field | Type | What it says |
| --- | --- | --- |
| `path` | text | The directory of the store. |

## zan cache size

| Field | Type | What it says |
| --- | --- | --- |
| `path` | text | The directory of the store. |
| `exists` | true or false | The store is there. |
| `bytes` | number | The disk use of the store. |
| `shared` | number | The part that projects share. |
| `buckets` | list of objects | The parts of the store. |
| `buckets[].name` | text | The name of the directory. |
| `buckets[].bytes` | number | The disk use. |
| `buckets[].shared` | number | The part that projects share. |
| `buckets[].files` | number | The files. |
| `buckets[].dirs` | number | The entries that are directories. |
| `projects` | list of objects | The projects that used zan. |
| `projects[].path` | text | The directory of the project. |
| `projects[].exists` | true or false | The directory is there. |
| `projects[].toolchain` | text | The toolchain of the last use. |
| `projects[].own_bytes` | number | The disk use of the project alone. |
| `projects[].shared_bytes` | number | The part that it shares with the store. |
| `projects[].archives` | number | The Mathlib files in the store for this project. |
| `projects[].archive_bytes` | number | Their size. |

## zan cache verify

| Field | Type | What it says |
| --- | --- | --- |
| `trees` | number | The Mathlib builds that zan checked. |
| `modules` | number | Their modules. |
| `damaged` | number | The builds with a changed file. |

`data` is `null` if there is no store yet.

## zan gc

| Field | Type | What it says |
| --- | --- | --- |
| `objects` | number | The files of the store that are gone. |
| `tmp` | number | The old temporary files that are gone. |
| `compiled` | number | The compiled files that are gone, because no build used them for a long time. |
| `buckets` | list of texts | The parts of an older store that are gone. |
| `bytes` | number | The size of all that is gone. |
| `linked` | number | The files that stay, because a project shares them. |
| `young` | number | The files that stay, because they are new. |
| `young_bytes` | number | Their size. |
| `young_until_ms` | number | The time when the last of them is old, in milliseconds since 1970, or `null`. |
| `busy` | number | The temporary files that stay, because a process uses them. |
| `object_trees` | number | The file lists of the store that are gone. |
| `toolchains` | number | The toolchains that are gone. |
| `toolchain_bytes` | number | Their size. Only there with `--dry-run`. |
| `archives` | number | The Mathlib files that are gone. |
| `archive_bytes` | number | Their size. |
| `archives_kept_unknown` | number | The Mathlib files that stay, because zan does not know who uses them. |
| `archives_kept_unknown_bytes` | number | Their size. |
| `archives_busy` | true or false | All Mathlib files stay, because a download runs. |
| `trees` | number | The Mathlib builds that are gone. |
| `tree_bytes` | number | Their size. |
| `trees_kept_unused` | number | The Mathlib builds that no project uses, but that are not old. |
| `trees_kept_unused_bytes` | number | Their size. |
| `trees_busy` | number | The Mathlib builds that stay, because a process uses them. |
| `packs` | number | The Git downloads that are gone. |
| `pack_bytes` | number | Their size. |
| `package_trees` | number | The package sources that are gone. |
| `package_tree_bytes` | number | Their size. |
| `hash_lists` | number | The lists of hashes that are gone. |
| `hash_list_bytes` | number | Their size. |
| `toolchain_files` | number | The records of old toolchains that are gone. |
| `toolchain_file_bytes` | number | Their size. |
| `tools` | number | The built tools that are gone. |
| `tool_bytes` | number | Their size. |
| `tools_kept_unused` | number | The tools that no project uses, but that are not old. |
| `tools_kept_unused_bytes` | number | Their size. |
| `tools_busy` | number | The tools that stay, because a process uses them. |
| `lake_bytes` | number | The size of the artifact cache of Lake. zan removes nothing there. |
| `lake_old_bytes` | number | The part of it that is old. |
| `projects` | number | The projects that used zan. |
| `projects_missing` | number | The projects whose directory is gone. |

`data` is `null` if there is no store yet.

## zan self update

| Field | Type | What it says |
| --- | --- | --- |
| `from` | text | The version before. |
| `to` | text | The version after. |
| `binary` | text | The file of zan. |
| `relinked` | number | The names, such as `lean` and `lake`, that now start the new zan. |
| `asset` | text | The archive that zan downloads. |
| `sha256` | text | The SHA-256 of the archive. |
| `dry_run` | true or false | zan changed nothing, because of `--dry-run`. |
| `changed` | true or false | zan is another version now. |

## zan self install

| Field | Type | What it says |
| --- | --- | --- |
| `dir` | text | The directory of the names. |
| `manager` | text | The package manager that installed zan, or `null`. |
| `made` | list of texts | The new names, such as `lean` and `lake`. |
| `relinked` | list of texts | The names that started another zan. |
| `unchanged` | list of texts | The names that were right before. |
| `kept` | list of texts | The names that zan did not touch, because they are not from zan. |
| `elan` | text | The directory of elan, or `null`. |
| `changed` | true or false | A name is new or different. |
| `taken_over` | list of objects | The directories of elan whose names start zan now, because of `--as-elan`. |
| `taken_over[].dir` | text | The directory. |
| `taken_over[].replaced` | list of texts | The programs of elan that zan put away. |
| `taken_over[].linked` | list of texts | The new names. |
| `taken_over[].unchanged` | list of texts | The names that started zan before. |

## zan self uninstall

| Field | Type | What it says |
| --- | --- | --- |
| `version` | text | The version that is gone. |
| `manager` | text | The package manager that installed zan, or `null`. |
| `binary_removed` | true or false | zan removed its own program. |
| `files` | number | The files that are gone. |
| `path_edits` | number | The shell files where zan took its line out. |
| `elan_restored` | list of texts | The directories where elan has its names again. |
| `purged` | list of texts | The directories that are gone, because of `--purge`. |
| `bytes` | number | The size of all that is gone. |
| `next` | text | What you have to do now, or `null`. |

## zan elan restore

| Field | Type | What it says |
| --- | --- | --- |
| `changed` | true or false | zan gave a name back. |
| `dirs` | list of objects | The directories of elan. |
| `dirs[].dir` | text | The directory. |
| `dirs[].restored` | list of texts | The programs of elan that are back. |
| `dirs[].removed` | list of texts | The names of zan that are gone. |
| `dirs[].kept` | list of texts | The names that another program changed, so zan did not touch them. |
| `dirs[].lost` | list of texts | The programs of elan that zan did not find. |

## zan doctor

`data` is a list. Each entry has these fields:

| Field | Type | What it says |
| --- | --- | --- |
| `area` | text | What the check is about. Values: `install`, `path`, `elan`, `toolchains`, `store`, `link-mode`, `project`, `system`, `network`, `windows`, `editor`, `completions`. |
| `check` | text | The name of the check. |
| `status` | text | The result. Values: `ok`, `warn`, `fail`. |
| `detail` | text | What zan found. |
| `fix` | text | What you can do, or `null`. |
| `code` | text | The error code, or `null`. |
| `long_paths_enabled` | true or false | Windows allows long paths, or `null` if zan did not find the setting. Only there if the check is about long paths on Windows. |

Next to `data`, the line has:

| Field | Type | What it says |
| --- | --- | --- |
| `summary` | object | The counts. |
| `summary.problems` | number | The checks with `fail`. |
| `summary.warnings` | number | The checks with `warn`. |
| `summary.network` | true or false | zan made the network checks. |
| `report` | text | The report as Markdown, to paste into an issue. Only there with `--report`. |

