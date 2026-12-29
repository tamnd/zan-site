---
title: Build, run and test
description: Build a project, run its programs, tests and linters, and build again each time you save.
---
zan has a command for each Lake command that builds code: `zan build`, `zan run`, `zan test`, `zan lint` and `zan check`. Each one first checks that Lake won't compile a library that should come from the Mathlib download, then runs the Lake command. In a project without Mathlib, it just runs Lake. The examples on this page use a project made with `zan new demo`, as in [Your first project](/docs/first-steps).

## Build

```console
$ zan build
Build completed successfully (13 jobs).
```

When nothing has changed since the last build, zan says `Up to date` and doesn't start Lake. If the last build left warnings, Lake runs, so you see them again. `zan build -v` always runs Lake.

Arguments go to Lake, so `zan build Demo` builds only the library. With Mathlib, `zan build` stops when Lake would compile Mathlib. See [Build with `zan build`](/docs/guides/mathlib#build-with-zan-build).

`-j 2` runs about two Lean processes at the same time, which helps on a computer with little memory. `--fail-fast` stops at the first module that fails, and without it zan builds everything that doesn't need the failed module. With Lake, `--fail-fast` needs Lean v4.35.0 or later.

zan can also build without Lake. See [The build engine](/docs/guides/build-engine).

## Run a program

`zan run` builds a program of the project and starts it. Give the name from the lakefile. What comes after the name goes to the program:

```console
$ zan run demo --some-flag
Hello, world!
```

If the project has only one program, `zan run` is enough. The output of the build goes to stderr, so `zan run demo > out.txt` saves only what your program prints.

The first program that imports Mathlib takes a while, because the C code of all the modules it uses has to be compiled. zan keeps the result, and the next project takes it from there.

## Run a tool from GitHub

`zanx` builds a Lean program from a GitHub repository and runs it. You don't need a project for that:

```sh
zanx OWNER/REPO
```

Building a tool runs code from its repository on your computer. So zan first shows you the commit and asks. It asks again only when the commit is a new one. `zanx OWNER/REPO@VERSION` takes a tag or a commit, and `--exe` chooses the program when there is more than one.

## See where the time goes

`zan build --timings` writes a report of the build to `.lake/zan/timings.html`. Open it in a browser:

```console
$ zan build --timings
...
The slowest jobs:
   148ms  demo:exe
   140ms  Demo.Basic
   133ms  Main
   130ms  Demo
    61ms  Demo.Basic:c.o
Wrote the report to /home/ada/demo/.lake/zan/timings.html
```

The report shows when each module was built, how long it took, and why it was built. It also shows the longest chain of modules that import each other. If that chain takes almost as long as the whole build, more CPUs won't help. Then look at the slow modules in the chain. With the build engine of zan, the report also has the memory of each module.

The same data is in `timings.json`, for scripts.

## Test

Lake runs the tests of a project with its test driver. That is a program, a script or a library that you name in `lakefile.toml`. Here it is a program called `demotest`. The `testDriver` line goes at the top of the file, before the first `[[...]]` table:

```toml
testDriver = "demotest"

[[lean_exe]]
name = "demotest"
root = "DemoTest"
```

`DemoTest.lean` checks a definition of `Demo` and returns 1 when the check fails:

```lean
import Demo

def main : IO UInt32 := do
  if hello == "world" then
    IO.println "1 test passed"
    return 0
  else
    IO.println "hello is not \"world\""
    return 1
```

`zan test` builds the driver and runs it, as `lake test` does:

```console
$ zan test
✔ [10/13] Built DemoTest (26s)
✔ [12/13] Built DemoTest:c.o (5.9s)
✔ [13/13] Built demotest:exe (8.9s)
1 test passed
```

zan exits with the code of `lake test`, which is the code of the driver. So a failed test also fails a CI job.

## More than one test driver

Lake has room for one test driver. zan can run more. Put their names in a `zan.toml` file next to the lakefile:

```toml
[test]
drivers = ["DemoGuard"]
```

Each one is a program, a script or a library. A library passes when it builds, so a file with `#guard` lines works as a test. `#guard` stops the build when its condition is false:

```lean
import Demo

#guard hello == "world"
```

Add the library to `lakefile.toml` with `[[lean_lib]]` and `name = "DemoGuard"`. zan runs the driver of the lakefile first, then the ones in `zan.toml`:

```console
$ zan test
Running the test driver `demotest`
1 test passed
Running the test driver `DemoGuard`
✔ [8/10] Built DemoGuard (10s)
Build completed successfully (10 jobs).
All 2 test drivers passed
```

When one fails, zan still runs the others. At the end it names the ones that failed, and exits with the code of the first one:

```
1 of 2 test drivers failed: `DemoGuard`
```

`zan test DemoGuard` runs only that driver. `lake test` doesn't read `zan.toml`, so it runs only the driver of the lakefile.

## Lint

`zan lint` runs `lake lint`. Lake runs the lint driver that `lintDriver` names in the lakefile, in the same way as a test driver. Without one, Lake says so:

```console
$ zan lint
error: no lint driver configured and builtin linting is disabled
```

To run only the linters that come with Lake, use `zan lint --builtin-only`. `lake help lint` lists all the options. zan gives them to Lake as they are.

## Check the proofs

`zan check` runs `lake check`. Lake builds the project in a sandbox and checks the result with the kernel of Lean, the part that checks proofs. It fails when the project uses an axiom that is not one of the standard ones. Lake needs the `bwrap` program from the `bubblewrap` package for the sandbox. `lake help check` explains the options. Older versions of Lean have no `lake check`, and then the command stops with an error.

On Ubuntu 24.04, install it with `sudo apt install bubblewrap`. Ubuntu still stops `bwrap` from making the sandbox, and Lake shows the error of `bwrap`: `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`. This command allows it until the next restart:

```sh
sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0
```

This turns off a safety setting of Ubuntu for all programs, not only for `bwrap`. To turn it on again after the check, run the same command with `=1` at the end.

Lake also needs a `lake-manifest.json`, and a first `zan build` writes one. zan checks the build of Mathlib here only if an earlier zan command, such as `zan build`, has read the project.

## Build each time you save

`zan watch` is a preview. It builds the project, then builds it again each time you save a Lean file, the lakefile, `lake-manifest.json`, `lean-toolchain` or `zan.toml`:

```console
$ zan watch
Watching for changes (preview). Press Ctrl-C to stop.
Build completed successfully (11 jobs).
Build finished in 6.1s
[10:37:53] Tour/Basic.lean changed
✔ [5/11] Built Tour.Basic (10s)
✔ [7/11] Built Tour.Lemmas (8.1s)
✔ [9/11] Built Tour (15s)
Build completed successfully (11 jobs).
Build finished in 37.4s
```

This is the project from [Why did Lean rebuild that?](/docs/guides/rebuilds#an-example), after a new definition in `Tour/Basic.lean`. Each round checks the build as `zan build` does. If you save again while Lake builds, zan stops Lake and starts over. Press Ctrl+C to stop watching.

zan watches the files in the project folder. It doesn't see a library that the lakefile takes from a folder outside the project.
