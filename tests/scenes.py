"""The projects that the pages of the docs talk about. See `examples.py`.

The pages show Lean v4.37.1, so most scenes pin it. `first_steps` and
`toolchains` take the newest one, as a new user does.
"""

LEAN = "v4.37.1"
BATTERIES = """
[[require]]
name = "batteries"
scope = "leanprover-community"
rev = "v4.37.0"
"""


def new(s, name, *options):
    s.run(" ".join([f"zan +{LEAN} new", name, *options]))
    s.call(f"cd {name}")


def first_steps(s):
    s.doc("installation", "zan --version")
    s.doc("guides/vscode", "elan --version")
    s.doc("first-steps", "zan new hello")
    s.doc("first-steps", "cd hello")
    s.append("Hello/Basic.lean", "\n" + s.text("first-steps", "theorem add_swap"))
    s.run("lake build")
    s.replace("Hello/Basic.lean", "a + b = b + a", "a + b = b + b")
    s.run("lake build", code=1)


def toolchains(s):
    s.run("zan toolchain install beta")
    s.run("zan toolchain install stable && zan toolchain uninstall stable")
    s.doc("guides/toolchains", "zan toolchain install stable")
    s.doc("guides/toolchains", "zan toolchain list")
    s.run("zan new hello")
    s.call("cd hello")
    s.doc("guides/toolchains", "zan toolchain show")
    s.doc("guides/toolchains", "zan toolchain pin beta")
    s.doc("guides/toolchains", "zan toolchain default stable")


def build_and_test(s):
    page = "guides/build-and-test"
    new(s, "demo")
    s.doc(page, "zan build")
    s.doc(page, "zan run demo --some-flag")
    s.append("Demo/Basic.lean", "\ndef one := 1\n")
    # The slowest job is not the same one each time.
    s.doc(page, "zan build --timings", also=[(r"^\s*\d+ms  \S+$", "<job>")])
    s.run("test -s .lake/zan/timings.html && test -s .lake/zan/timings.json")
    s.doc(page, "zan lint")
    driver, table = s.text(page, 'testDriver = "demotest"').split("\n", 1)
    s.write("lakefile.toml", driver + "\n" + (s.at / "lakefile.toml").read_text() + table)
    s.write("DemoTest.lean", s.text(page, "def main : IO UInt32"))
    s.doc(page, "zan test")
    s.write("zan.toml", s.text(page, "drivers ="))
    s.append("lakefile.toml", '\n[[lean_lib]]\nname = "DemoGuard"\n')
    s.write("DemoGuard.lean", s.text(page, "#guard hello"))
    s.doc(page, "zan test", 2)


def build_engine(s):
    new(s, "demo", "--template lib")
    # Lake does the first build, which writes lake-manifest.json.
    s.run("zan build && rm -r .lake/build")
    s.doc("guides/build-engine", "zan build --engine auto --verify-with-lake")


def scripts(s):
    new(s, "hello")
    s.run("zan sync")
    s.doc("guides/scripts", "zan sync --json")
    s.doc("guides/scripts", "zan add --json")


def dependencies(s):
    page = "guides/dependencies"
    new(s, "proofs")
    s.doc(page, "zan add batteries")
    s.doc(page, "zan add aesop")
    s.doc(page, "zan why batteries")
    s.doc(page, "zan remove aesop")
    s.replace("lakefile.toml", "v4.37.0", "v4.36.0")
    s.run("zan lock")
    s.doc(page, "zan outdated")
    s.replace("lakefile.toml", "v4.36.0", "v4.37.0")
    s.doc(page, "zan update")
    s.doc(page, "zan update", 2)
    s.doc(page, "zan update foo")

    s.call("cd ..")
    new(s, "other")
    s.run("zan add aesop")
    s.doc(page, "zan update batteries")
    s.doc(page, "zan update batteries --promote")

    s.call("cd ..")
    new(s, "inlean")
    s.run("rm lakefile.toml")
    s.write("lakefile.lean", "import Lake\nopen Lake DSL\n\npackage inlean\n\n@[default_target]\nlean_lib Inlean\n")
    s.doc(page, "zan add batteries", 2)


def tour(s):
    """The library of the page about rebuilds."""
    new(s, "tour", "--template lib")
    s.run("rm -rf Tour Tour.lean")
    for part in s.text("guides/rebuilds", "-- Tour/Basic.lean").split("-- ")[1:]:
        name, text = part.split("\n", 1)
        s.write(name, text)
    s.run("lake build")


def rebuilds(s):
    page = "guides/rebuilds"
    tour(s)
    before = (s.at / "Tour/Basic.lean").read_text()
    after = s.text(page, "def triple")
    s.write("Tour/Basic.lean", after)
    s.doc(page, "zan plan")
    s.doc(page, "zan why-rebuild Tour.Basic")
    s.doc(page, "zan why-rebuild Tour")
    s.doc(page, "lake build")
    s.append("Tour/Basic.lean", "-- A comment\n")
    s.doc(page, "lake build", 2)
    s.write("Tour/Basic.lean", before)
    s.run("lake build")
    s.run("zan why-rebuild Tour.Extra | grep -Fx 'Tour.Extra is up to date.'")
    lakefile = (s.at / "lakefile.toml").read_text()
    s.append("lakefile.toml", "\n[leanOptions]\nmaxRecDepth = 1000\n")
    s.doc(page, "zan why-rebuild Tour.Extra")
    s.doc("guides/troubleshooting", "zan why-rebuild Tour.Extra")
    s.write("lakefile.toml", lakefile)
    s.run("zan toolchain install v4.37.0 v4.38.0-rc1")
    s.write("lean-toolchain", "leanprover/lean4:v4.37.0\n")
    s.doc(page, "zan why-rebuild Tour.Basic", 2)
    s.write("lean-toolchain", "leanprover/lean4:v4.38.0-rc1\n")
    s.doc(page, "zan why-rebuild Tour.Basic", 3)

    s.call("cd ..")
    new(s, "demo")
    s.run("zan build")
    s.doc(page, "zan plan", 2)


def sync(s):
    page = "guides/sync"
    new(s, "algebra", "--template lib")
    s.append("lakefile.toml", BATTERIES)
    s.run("zan lock && rm -rf .lake/packages")
    s.doc(page, "zan sync")
    s.run("zan sync 2>&1 | grep 'it was in place already'")
    s.doc(page, "zan sync --check")
    s.doc(page, "zan sync --check --hashes")
    s.replace("lakefile.toml", "v4.37.0", "v4.36.0")
    s.doc(page, "zan lock --check")
    s.doc(page, "zan sync --locked")
    s.env["ZAN_LOCKED"] = "1"
    s.doc(page, "zan add aesop")
    del s.env["ZAN_LOCKED"]
    s.run("cp lake-manifest.json ../saved.json")
    s.doc(page, "zan lock")
    s.run("cp ../saved.json lake-manifest.json")
    s.doc(page, "zan sync", 2)
    s.run(f"zan toolchain uninstall {LEAN}")
    s.doc(page, "zan sync --check", 2)


def disk_space(s):
    page = "guides/disk-space"
    s.run(f"zan toolchain install v4.37.0 && zan toolchain install {LEAN} && zan toolchain install v4.36.0")
    for name in ("hello", "leanfile", "proofs"):
        s.run(f"zan +v4.37.0 new {name}")
    s.doc(page, "zan toolchain list")
    s.doc(page, "zan cache size")
    s.doc(page, "zan gc --dry-run")
    # zan keeps the files of the last hour, so it removes less here.
    s.doc(page, "zan gc --keep-days 0", also=[(r"(Removed 1 toolchain), .*", r"\1")])


def mathlib(s):
    page = "guides/mathlib"
    changed = ".lake/packages/mathlib/Mathlib/Order/Defs/Prop.lean"
    new(s, "math", f"--mathlib={LEAN}")
    s.write("Math.lean", "import Mathlib.Logic.Relation\n")
    s.run("zan build")
    s.append(changed, "-- A comment\n")
    s.doc("guides/rebuilds", "zan why-rebuild Math")
    s.doc(page, "zan build")
    s.doc(page, "zan build --allow-build=mathlib")
    s.doc("guides/rebuilds", "zan cache get")
    s.run("git -C .lake/packages/mathlib checkout -q .")
    s.doc("guides/pool", """echo '{"cmd": "import Mathlib\\n#eval 1 + 1"}' | zan pool --import Mathlib""")


def upgrade(s):
    page = "guides/upgrade"
    s.run("zan new math --mathlib=v4.36.0")
    s.call("cd math")
    s.doc(page, "zan upgrade --dry-run")
    s.doc(page, "zan upgrade")
    s.doc(page, "zan upgrade --dry-run", 2)


def offline(s):
    page = "guides/offline"
    new(s, "course", f"--mathlib={LEAN}")
    s.run("git init -q . && git add . && git commit -qm course")
    s.doc(page, "zan pack course.zanpack --platform linux-x86_64,windows-x86_64")
    s.run("mv course.zanpack .. && cd .. && git clone -q course copy && rm -rf course")
    s.call("cd ..")
    # The other computer: a home with nothing in it.
    other = s.at / "ada"
    other.mkdir()
    s.env.update(HOME=str(other), PATH="/usr/bin:/bin")
    s.homes.insert(0, str(other))
    s.run(s.text(page, "tar -xf course.zanpack").strip())
    s.doc(page, "mkdir -p ~/.local/bin")
    s.env["PATH"] = f"{other}/.local/bin:{s.env['PATH']}"
    s.doc(page, "zan pack import course.zanpack")
    s.call("cd copy")
    s.doc(page, "zan sync --offline")


def vendor(s):
    new(s, "mathdemo", f"--mathlib={LEAN}")
    s.run("zan sync && git init -q . && git add . && git commit -qm first")
    s.run("git clone -q . ../clone")
    s.doc("guides/vendor", "zan vendor")
    s.call("cd ../clone")
    s.doc("guides/sync", "zan sync --check", 3)


SCENES = {scene.__name__.replace("_", "-"): scene for scene in (
    first_steps, toolchains, build_and_test, build_engine, scripts, dependencies, rebuilds, sync, disk_space,
    mathlib, upgrade, offline, vendor,
)}

# Page, first command, which block of the page with this command, and why.
NOT_RUN = [
    ("guides/build-and-test", "zan watch", 1, "runs until someone stops it; tests of zan cover it"),
    ("guides/mirror", "zan toolchain install v4.36.0", 1, "needs a mirror that lacks a file"),
    ("guides/troubleshooting", "zan doctor --deep", 1, "needs a damaged disk; tests of zan cover it"),
    ("guides/troubleshooting", "cd ~/.cache/zan/git-v1/11ce37b35d63ade4/zan-packs", 1, "deletes that damaged file"),
    ("guides/vscode", "zan toolchain install leanprover/lean4:v4.37.1", 1, "needs a changed file of Lean"),
]
