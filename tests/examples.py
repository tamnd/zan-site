"""Run the examples of the docs with an installed zan, and compare the output.

Usage: python3 examples.py list
       python3 examples.py run [--home DIR] [--work DIR] SCENE...

Each `console` block in `docs/` shows commands and what they print. A scene in
`scenes.py` makes the project that a page talks about, then runs the blocks of
the page in it. Each line of a block must come out of the command, in the same
order. The command may print more lines than the page shows.

Times, sizes, versions and commits change, so any time matches any other time,
and so on. `...` alone on a line of a block stands for lines that the page
leaves out, and `…` in a line stands for any text.

`list` runs nothing. It fails if a block is in no scene and has no reason in
`NOT_RUN`, if a scene names a block that is gone, or if a code block uses a
command or an option that zan does not have.

The commands run in the home directory of the user and change the store of zan.
Use a clean machine, or give an empty directory with `--home`.
"""

import argparse
import ast
import inspect
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WINDOWS = os.name == "nt"
# Texts of zan and a command that zan does not have yet, on purpose in the docs.
NO_COMMAND = ("cannot", "fmt")
# These give their options to Lake or to the program.
GIVES_ON = ("run", "tool run", "lint", "check")
GROUPS = ("toolchain", "cache", "tool", "self", "elan", "pack", "export")
UNIT = r"(?:ms|s|m|h)"
SHAPES = [
    (r"\x1b\[[0-9;]*m", ""),
    (r"\{\{version\}\}", "0.0.0"),
    (r"\b[0-9a-f]{7,64}\b(?<![g-z])", "<hash>"),
    (r"\bnightly-\d{4}-\d\d-\d\d\b", "<version>"),
    (r"\bv?\d+\.\d+\.\d+(?:-rc\d+)?\b", "<version>"),
    (r"\b[\d.,]+ [KMGT]?i?B\b", "<size>"),
    (r"\d\d:\d\d:\d\d", "<clock>"),
    (rf"\b\d[\d.]*{UNIT}(?: \d+{UNIT})*(?!\w)", "<time>"),
    (r"\b\d+ (?:second|minute|hour)s?\b", "<time>"),
    (r'"(t|elapsed_ms)":\d+', r'"\1":<time>'),
    (r"\[\d+/\d+\]", "[<step>]"),
    (r"\b\d+ jobs", "<number> jobs"),
    (r"\b\d{1,3}(?:,\d{3})+\b", "<number>"),
]


class Failed(Exception):
    """A step that the rest of the scene needs did not work."""


def blocks(page):
    """The code blocks of a page: (line, language, text)."""
    lines = (ROOT / "docs" / f"{page}.md").read_text(encoding="utf-8").splitlines()
    found, start = [], None
    for number, line in enumerate(lines, 1):
        if start is None and line.startswith("```"):
            start = number
            language = line[3:].split(" ")[0]
        elif start is not None and line == "```":
            found.append((start, language, "\n".join(lines[start:number - 1]) + "\n"))
            start = None
    return found


def examples(page):
    """The console blocks of a page: (line, [(command, output lines)])."""
    found = []
    for line, language, text in blocks(page):
        if language != "console":
            continue
        steps = []
        for row in text.splitlines():
            if row.startswith("$ "):
                steps.append((row[2:], []))
            elif steps:
                steps[-1][1].append(row)
        # A block without a command is a part of a longer output.
        found.append((line, steps))
    return found


def pages():
    docs = ROOT / "docs"
    return sorted(p.relative_to(docs).with_suffix("").as_posix() for p in docs.rglob("*.md"))


def shape(line, homes, also):
    for home in homes:
        line = line.replace(home, "~")
    if WINDOWS:
        line = line.replace("\\", "/")
    line = line.replace("/home/ada", "~")
    for pattern, text in [*also, *SHAPES]:
        line = re.sub(pattern, text, line)
    return " ".join(line.split())


def matches(wanted, line):
    parts = [re.escape(part) for part in wanted.split("…")]
    return re.fullmatch(".*".join(parts), line) is not None


def missing(wanted, real):
    """The lines of `wanted` that are not in `real` in the same order."""
    lost, at = [], 0
    for shown, line in wanted:
        if line in ("", "..."):
            continue
        place = next((n for n in range(at, len(real)) if matches(line, real[n])), None)
        if place is None:
            lost.append(shown)
        else:
            at = place + 1
    return lost


class Scene:
    def __init__(self, name, home, work):
        self.name, self.home, self.faults = name, home, []
        self.at = work / name
        shutil.rmtree(self.at, ignore_errors=True)
        self.at.mkdir(parents=True)
        self.env = {**os.environ, "HOME": str(home)} if home else dict(os.environ)
        # The pages show what a person sees, and zan prints a little less in CI.
        self.env.pop("CI", None)
        self.homes = [str(self.at)]
        if home := home or pathlib.Path.home():
            self.homes.append(str(home))
        bins = str(home / ".local" / "bin")
        self.env["PATH"] = bins + os.pathsep + self.env["PATH"]
        self.env.setdefault("GIT_AUTHOR_NAME", "ada")
        self.env.setdefault("GIT_COMMITTER_NAME", "ada")
        self.env.setdefault("GIT_AUTHOR_EMAIL", "ada@example.org")
        self.env.setdefault("GIT_COMMITTER_EMAIL", "ada@example.org")

    def call(self, command, seconds=3600):
        """Run one line in the shell. `cd` counts for the next lines too."""
        print(f"[{self.name}] $ {command}", flush=True)
        if command.startswith("cd ") and "&&" not in command:
            where = command[3:].strip().replace("~", str(self.at), 1)
            self.at = (self.at / where).resolve()
            return 0, []
        bash = r"C:\Program Files\Git\bin\bash.exe" if WINDOWS else "bash"
        done = subprocess.run([bash, "-c", command], cwd=self.at, env=self.env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=seconds, check=False)
        lines = done.stdout.decode("utf-8", "replace").replace("\r\n", "\n").splitlines()
        for line in lines[-60:]:
            print("   ", line[:400])
        return done.returncode, lines

    def run(self, command, code=0):
        """A step that no page shows. It must exit with `code`."""
        real, lines = self.call(command)
        if real != code:
            raise Failed(f"`{command}` ended with {real}, not {code}")
        return lines

    def doc(self, page, command, nth=1, also=()):
        """Run the block of a page that starts with `command`."""
        line, steps = find(page, command, nth)
        for step, wanted in steps:
            code, real = self.call(step)
            seen = [shape(row, self.homes, also) for row in real]
            lost = missing([(row, shape(row, self.homes, also)) for row in wanted], seen)
            should_fail = any(row.startswith("error") or '"ok":false' in row for row in wanted)
            place = f"docs/{page}.md:{line} `{step}`"
            if lost:
                self.fault(f"{place} does not print:\n" + "\n".join(f"    {row}" for row in lost))
            if (code != 0) != should_fail:
                self.fault(f"{place} ended with {code}")

    def fault(self, text):
        self.faults.append(text)
        print(f"FAULT {text}", flush=True)

    def text(self, page, part):
        """The first block of code of a page that has `part` in it."""
        found = [text for _, language, text in blocks(page) if part in text and language != "console"]
        if not found:
            raise Failed(f"docs/{page}.md has no code block with {part!r}")
        return found[0]

    def write(self, file, text):
        file = self.at / file
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8", newline="\n")

    def append(self, file, text):
        self.write(file, (self.at / file).read_text(encoding="utf-8") + text)

    def replace(self, file, old, new):
        text = (self.at / file).read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise Failed(f"{file} has {old!r} {text.count(old)} times")
        self.write(file, text.replace(old, new))


def find(page, command, nth):
    found = [(line, steps) for line, steps in examples(page) if steps and steps[0][0] == command]
    if len(found) < nth:
        raise Failed(f"docs/{page}.md has no example {nth} that starts with `{command}`")
    return found[nth - 1]


def used(scenes):
    """The lines of the blocks that the scenes run, without running them."""
    found = set()
    for scene in scenes:
        tree = ast.parse(inspect.getsource(scene))
        names = {node.targets[0].id: node.value for node in ast.walk(tree)
                 if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "doc":
                page, command = (ast.literal_eval(names[a.id] if isinstance(a, ast.Name) else a) for a in node.args[:2])
                nth = ast.literal_eval(node.args[2]) if len(node.args) > 2 else 1
                found.add((page, find(page, command, nth)[0]))
    return found


def calls_in(page):
    """The command lines of a page: in code blocks, and in `code` in the text."""
    inside = set()
    for line, language, text in blocks(page):
        rows = text.splitlines()
        inside.update(range(line, line + len(rows) + 2))
        for number, row in enumerate(rows, line + 1):
            if language == "console" and row.startswith("$ "):
                yield number, row[2:]
            elif language in ("sh", "yaml", "ps1"):
                yield number, row
    for number, row in enumerate((ROOT / "docs" / f"{page}.md").read_text(encoding="utf-8").splitlines(), 1):
        if number not in inside:
            for code in re.findall(r"`(zan [^`]+)`", row):
                yield number, code


def unknown_options():
    """The commands and options in code blocks that zan does not have."""
    reference = json.loads((ROOT / "tools" / "reference.json").read_text(encoding="utf-8"))
    names = lambda options: {name for option in options for name in option["names"]}
    everywhere = names(reference["global"]) | {"-h", "--help", "-V", "--version"}
    commands = {}
    for command in reference["commands"]:
        for name in [command["name"], *command["aliases"]]:
            commands[name] = everywhere | names(command["options"])
    faults = []
    for page in pages():
        for line, row in calls_in(page):
            for call in re.findall(r"(?:^|[\s;&|(])zan ((?:[^\s;&|)#]+ ?)+)", row):
                words = call.split()
                name = next((" ".join(words[:n]) for n in (3, 2, 1) if " ".join(words[:n]) in commands), None)
                if name is None:
                    if words[0][0] not in "-+{0123456789" and words[0] not in GROUPS + NO_COMMAND:
                        faults.append(f"docs/{page}.md:{line}: no command `zan {call.strip()}`")
                    continue
                for word in words[len(name.split()):]:
                    if name in GIVES_ON or word == "--":
                        break
                    if word.startswith("-") and word.split("=")[0] not in commands[name]:
                        faults.append(f"docs/{page}.md:{line}: `zan {name}` has no option {word}")
    return faults


def check_list(scenes, not_run):
    run, faults = used(scenes.values()), unknown_options()
    skipped = set()
    for page, command, nth, reason in not_run:
        skipped.add((page, find(page, command, nth)[0]))
        print(f"not run: docs/{page}.md `{command}`: {reason}")
    for page in pages():
        for line, steps in examples(page):
            if steps and (page, line) not in run | skipped:
                faults.append(f"docs/{page}.md:{line} `{steps[0][0]}` is in no scene")
    print(f"{len(run)} examples in {len(scenes)} scenes, {len(skipped)} not run, {len(faults)} faults")
    for fault in faults:
        print("FAULT", fault)
    return not faults


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from scenes import NOT_RUN, SCENES
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    run = commands.add_parser("run")
    run.add_argument("--home", type=pathlib.Path)
    run.add_argument("--work", type=pathlib.Path)
    run.add_argument("scenes", nargs="+", choices=SCENES)
    args = parser.parse_args()
    if args.command == "list":
        sys.exit(0 if check_list(SCENES, NOT_RUN) else 1)
    home = args.home and args.home.resolve()
    first = Scene("version", home, (home or pathlib.Path.home()) / "examples")
    wanted = re.search(r'^VERSION = "(.+)"', (ROOT / "tools" / "build.py").read_text(encoding="utf-8"), re.M)[1]
    if (found := first.run("zan --version")[0].split()[1]) != wanted:
        sys.exit(f"The docs are for zan {wanted}, and this is zan {found}")
    work = (args.work or (home or pathlib.Path.home()) / "examples").resolve()
    faults = []
    for name in args.scenes:
        scene = Scene(name, home, work)
        try:
            SCENES[name](scene)
        except (Failed, OSError, subprocess.TimeoutExpired) as error:
            scene.fault(f"scene {name} stopped: {error}")
        faults += scene.faults
    print(f"\n{len(args.scenes)} scenes, {len(faults)} faults")
    for fault in faults:
        print("FAULT", fault)
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
