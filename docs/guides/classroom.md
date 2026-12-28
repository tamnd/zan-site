---
title: Teach a class with Lean
description: Give all students the same Lean and the same Mathlib, and avoid thirty long downloads in the first hour.
---
In the first hour of a course with Lean, everybody downloads Lean and Mathlib at the same time, and some computers end up with another version. You can avoid both with one prepared project.

## Prepare the project

Make the project once, on your own computer:

```sh
zan new --mathlib course
cd course
```

Give each week its own file, such as `Course/Week1.lean`:

```lean
import Mathlib

theorem week1_a (a b : ℕ) (h : a ≤ b) : a ≤ b + 1 := by
  sorry
```

`sorry` stands for the part that the student has to write. Lean accepts it with a warning, so the file still builds. Check that it does before you give it out:

```sh
lake build Course.Week1
```

Then put the project on GitHub or on the server of your school. Two files in it decide what everybody gets: `lean-toolchain` names the version of Lean, and `lake-manifest.json` names the exact Mathlib. Always hand them out with the project.

## What the students do

Each student [installs zan](/docs/installation) and [sets up VS Code](/docs/guides/vscode). Then they get the project and its libraries:

```sh
git clone https://github.com/your-name/course
cd course
zan sync
code .
```

Ask them to do this at home before the first lesson. They need about 8 GB of free disk space. If something doesn't work, `zan doctor` finds the most common problems and says how to fix them.

## When the network is slow

Choose what fits your room:

| Your situation | What to do |
| --- | --- |
| Students bring laptops, and the network is slow | [Run a mirror](/docs/guides/run-a-mirror) on one computer in the room |
| The computers have no network, for example in an exam | [Make a bundle](/docs/guides/offline) and carry it over on a USB stick |
| Everybody works on one server | [Share one Mathlib](/docs/guides/containers#share-mathlib-on-one-computer) between all users |
| Each student gets a container | Use [the ready images](/docs/guides/containers#the-images) |

## During the course

To give out the next week, add its file and push. The students run `git pull`, and nothing else has to be downloaded.

Don't change the version of Lean or Mathlib in the middle of a course. If you have to, tell the students to run `zan sync` after `git pull`.

## Check homework

A file with a `sorry` in it still builds, so a build alone doesn't tell you that the homework is done. Build the file and look for `sorry` in the output:

```sh
lake build Course.Week1
```

Each unfinished proof gives a warning that the declaration uses `sorry`. You can ignore the warnings about file headers and copyright, which are style rules of Mathlib.

To be sure about one theorem, add this line below it:

```lean
#print axioms week1_a
```

Lean then lists the axioms that the proof stands on. `propext`, `Classical.choice` and `Quot.sound` are normal. `sorryAx` means that a part is missing, and any other name is something that the student has assumed.

If the homework comes in through GitHub, [GitHub can build it for you](/docs/guides/github-actions) each time a student pushes.
