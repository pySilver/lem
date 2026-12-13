"""`scripts/release.py`, on real git in a throwaway repository with a bare origin and a bare tap,
and stubs first on `PATH` for `uv`, `gh`, `lem` and `curl`, and for the checkout's
`.venv/bin/python`, which takes the place of the test entry and of `move_before.py`
(`docs/plans/2026-12-13-release-in-one-command-nightly-and-by-hand.md`, criteria 1 to 6 and 8).
No case reaches GitHub or the network: the stub `gh` clones the bare tap, and the stub `curl`
writes a text of its own as the tag's archive.

The repository holds the release `v0.4.32` (`chore(release): Lem 0.4.32`, tagged), then three
commits, `feat(board): a column`, `fix(land): a wait` and `docs: a page`, and an untracked file
`amp`. Each stub appends its call to a file the case reads, so a case sees which steps ran and in
which order.

On the base the script does not exist: the case writes an empty file in its place, which runs,
says nothing and exits 0, so each case fails on what the run did and not on its setup."""

import hashlib
import os
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes.repo import git_env, run_git, write

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "release.py"
PREVIOUS = "0.4.32"
NUMBER = "0.4.33"
TAG = f"v{NUMBER}"
MAIN = "refs/heads/main"
ARCHIVE = f"https://github.com/pySilver/lem/archive/refs/tags/{TAG}.tar.gz"
MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
)
MOVED = (
    "tests/unit/store/before.py",
    "tests/unit/store/records/before-rich.json",
    "tests/unit/store/records/before-leaving.json",
    "tests/unit/store/records/before-shape.json",
)
OLD_SHA256 = "b" * 64
OLD_COMMIT = "c" * 40
FORMULA = f"""class Lem < Formula
  desc "Lem"
  url "https://github.com/pySilver/lem/archive/refs/tags/v{PREVIOUS}.tar.gz"
  version "{PREVIOUS}"
  sha256 "{OLD_SHA256}"

  resource "uv" do
    url "https://example.com/uv.tar.gz"
    sha256 "{"d" * 64}"
  end

  def install
    (buildpath/"src/lem/build-commit").write("{OLD_COMMIT}\\n")
  end

  test do
    said = {{}}
    assert_equal "{OLD_COMMIT}", said.fetch("commit")
  end
end
"""
# The stubs, each first on `PATH` or in the checkout's `.venv`; each appends its call to
# `$STUB_CALLS`, and runs in the checkout, where the script starts its commands. The stubs of
# `uv` and of the `.venv`'s python write `$STUB_EDIT_TEXT` into `$STUB_EDIT` when their call is
# `$STUB_EDIT_AT`: the owner's edit made during that step.
STUBS = {
    "uv": """#!/bin/sh
echo "uv $*" >> "$STUB_CALLS"
if [ "uv $*" = "${STUB_EDIT_AT:-}" ]; then printf '%s' "$STUB_EDIT_TEXT" > "$STUB_EDIT"; fi
grep -o '"version": *"[^"]*"' .claude-plugin/plugin.json > .venv/synced
""",
    "gh": """#!/bin/sh
echo "gh $*" >> "$STUB_CALLS"
if [ "$1 $2" = "repo clone" ]; then exec git clone -q "$STUB_TAP" "$4"; fi
""",
    "lem": """#!/bin/sh
echo "lem $*" >> "$STUB_CALLS"
if [ "$*" = "use" ]; then printf '{"ok":true,"result":{"runs":"%s"}}\\n' "$STUB_RUNS"; fi
""",
    "curl": """#!/bin/sh
echo "curl $*" >> "$STUB_CALLS"
printf 'archive of %s\\n' "$4" > "$3"
""",
}
PYTHON_STUB = """#!/bin/sh
echo "python $*" >> "$STUB_CALLS"
if [ "python $*" = "${STUB_EDIT_AT:-}" ]; then printf '%s' "$STUB_EDIT_TEXT" > "$STUB_EDIT"; fi
if [ -n "${STUB_RED:-}" ] && [ "$*" = "-I -B tests --level $STUB_RED" ]; then
  echo "stub level $STUB_RED: 1 failed"
  exit 1
fi
case "$3" in
  *move_before.py) printf 'BEFORE = "%s"\\n' "$4" > tests/unit/store/before.py ;;
esac
exit 0
"""
REFUSE = "#!/bin/sh\necho 'refused by the case'\nexit 1\n"
# The calls of the steps up to the push, in their order, with the full run.
BEFORE_PUSH = [
    "python -I -B tests --level full",
    "uv sync --locked",
    f"python -I -B tests/unit/store/move_before.py {PREVIOUS}",
    "python -I -B tests --level release",
]


@dataclass(frozen=True)
class World:
    """The checkout, its origin, the tap, the stubs' calls and the script's temporary folder."""

    checkout: Path
    seed: Path
    origin: Path
    tap: Path
    calls: Path
    temporary: Path
    stubs: Path


def executable(path: Path, text: str) -> None:
    """A file that runs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def commit(where: Path, subject: str, files: Mapping[str, bytes]) -> None:
    """A commit of `files`."""
    write(where, dict[str, bytes | None](files))
    run_git(where, "add", "--all")
    run_git(where, "commit", "--quiet", "--allow-empty", "--message", subject)


def manifests(number: str) -> dict[str, bytes]:
    """The three files that carry the version."""
    plugin = f'{{\n  "name": "lem",\n  "version": "{number}"\n}}\n'.encode()
    market = (
        '{\n  "plugins": [\n    {\n      "name": "lem",\n'
        f'      "version": "{number}",\n'
        '      "source": {"url": "https://github.com/pySilver/lem.git", '
        f'"ref": "v{number}"}}\n    }}\n  ]\n}}\n'
    ).encode()
    return {MANIFESTS[0]: plugin, MANIFESTS[1]: market, MANIFESTS[2]: plugin}


def made(folder: Path, subjects: tuple[str, ...]) -> World:
    """The release `v0.4.32` with `subjects` committed after it, its bare origin and its clone,
    the bare tap, the stubs and an untracked `amp`."""
    seed, origin, checkout = folder / "seed", folder / "origin.git", folder / "checkout"
    seed.mkdir()
    run_git(seed, "init", "--quiet", "--initial-branch", "main")
    script = SCRIPT.read_bytes() if SCRIPT.exists() else b""
    files = {
        **manifests(PREVIOUS),
        "README.md": b"Lem\n",
        "scripts/release.py": script,
        MOVED[0]: b'BEFORE = "0.4.31"\n',
        **dict.fromkeys(MOVED[1:], b"{}\n"),
    }
    commit(seed, f"chore(release): Lem {PREVIOUS}", files)
    run_git(seed, "tag", f"v{PREVIOUS}")
    for number, subject in enumerate(subjects):
        commit(seed, subject, {f"work/{number}.txt": subject.encode()})
    run_git(folder, "clone", "--quiet", "--bare", str(seed), str(origin))
    run_git(folder, "clone", "--quiet", str(origin), str(checkout))
    tap_seed, tap = folder / "tap-seed", folder / "tap.git"
    tap_seed.mkdir()
    run_git(tap_seed, "init", "--quiet", "--initial-branch", "main")
    commit(tap_seed, f"lem {PREVIOUS}", {"Formula/lem.rb": FORMULA.encode()})
    run_git(folder, "clone", "--quiet", "--bare", str(tap_seed), str(tap))
    stubs = folder / "stubs"
    for name, text in STUBS.items():
        executable(stubs / name, text)
    executable(checkout / ".venv/bin/python", PYTHON_STUB)
    (checkout / "amp").write_bytes(b"the owner's own file\n")
    temporary = folder / "tmp"
    temporary.mkdir()
    return World(checkout, seed, origin, tap, folder / "calls", temporary, stubs)


@dataclass(frozen=True)
class Edit:
    """The owner's edit of a tracked file, made while the stub of the call `at` runs."""

    at: str = ""
    path: str = ""
    text: bytes = b""


NO_EDIT = Edit()


def released(
    world: World, *args: str, red: str = "", runs: str = "main", edit: Edit = NO_EDIT
) -> subprocess.CompletedProcess[str]:
    """The script as the owner runs it, from the checkout's root."""
    env = {
        **git_env(),
        "PATH": f"{world.stubs}{os.pathsep}{os.environ['PATH']}",
        "TMPDIR": str(world.temporary),
        "STUB_CALLS": str(world.calls),
        "STUB_TAP": str(world.tap),
        "STUB_RED": red,
        "STUB_RUNS": runs,
        "STUB_EDIT_AT": edit.at,
        "STUB_EDIT": edit.path,
        "STUB_EDIT_TEXT": edit.text.decode(),
    }
    return subprocess.run(
        [sys.executable, "-I", "-B", "scripts/release.py", *args],
        cwd=world.checkout,
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=300,
    )


def calls(world: World) -> list[str]:
    """The stubs' calls, in their order."""
    if not world.calls.exists():
        return []
    return world.calls.read_text().splitlines()


def refs(repo: Path) -> dict[str, str]:
    """Each branch and tag of `repo`, with its commit."""
    listed = run_git(repo, "for-each-ref", "--format=%(refname) %(objectname)")
    return dict(line.split(" ") for line in listed.splitlines() if " " in line)


def tracked(world: World) -> dict[str, bytes]:
    """The bytes of each file the script may write, and of `amp`."""
    names = (*MANIFESTS, *MOVED, "amp")
    return {name: (world.checkout / name).read_bytes() for name in names}


def kept(world: World) -> tuple[object, ...]:
    """What a run that changes nothing leaves as it found: the branch, HEAD, the tags, the
    files, the changes git sees and origin's refs."""
    return (
        run_git(world.checkout, "symbolic-ref", "-q", "HEAD"),
        run_git(world.checkout, "rev-parse", "HEAD"),
        run_git(world.checkout, "tag", "--list"),
        tracked(world),
        run_git(world.checkout, "status", "--porcelain"),
        refs(world.origin),
    )


def synced(world: World) -> str:
    """The version the last `uv sync` installed into the checkout's `.venv`."""
    return (world.checkout / ".venv/synced").read_text()


SUBJECTS = ("feat(board): a column", "fix(land): a wait", "docs: a page")


def test_one_command_takes_the_steps_up_to_the_push_and_pushes_main_and_its_tag(
    tmp_path: Path,
) -> None:
    world = made(tmp_path, SUBJECTS)
    start = run_git(world.checkout, "rev-parse", "HEAD")
    ran = released(world)
    assert ran.returncode == 0, ran.stdout
    assert calls(world)[: len(BEFORE_PUSH)] == BEFORE_PUSH
    released_commit = run_git(world.checkout, "rev-parse", "HEAD")
    assert run_git(world.checkout, "log", "-1", "--format=%s %P") == (
        f"chore(release): Lem {NUMBER} {start}"
    )
    origin = refs(world.origin)
    assert (origin[MAIN], origin[f"refs/tags/{TAG}"]) == (
        released_commit,
        released_commit,
    )
    for name in MANIFESTS:
        text = run_git(world.origin, "show", f"{TAG}:{name}")
        assert f'"version": "{NUMBER}"' in text, name
    market = run_git(world.origin, "show", f"{TAG}:{MANIFESTS[1]}")
    assert f'"ref": "{TAG}"' in market
    assert run_git(world.origin, "show", f"{TAG}:{MOVED[0]}") == (
        f'BEFORE = "{PREVIOUS}"'
    )
    assert ran.stdout.strip().splitlines()[-1].startswith(f"Lem {NUMBER} is released")


@pytest.mark.parametrize(
    ("red", "red_at"),
    [("release", "the release level"), ("", "the push")],
    ids=["a red release level", "a push that origin refuses"],
)
def test_a_red_before_the_push_or_a_refused_push_puts_back_only_what_the_script_made(
    tmp_path: Path, red: str, red_at: str
) -> None:
    world = made(tmp_path, SUBJECTS)
    if not red:
        executable(world.origin / "hooks/pre-receive", REFUSE)
    start = run_git(world.checkout, "rev-parse", "HEAD")
    files = tracked(world)
    origin = refs(world.origin)
    ran = released(world, red=red)
    assert ran.returncode == 1, ran.stdout
    assert f"red at: {red_at}" in ran.stdout
    assert [call for call in calls(world) if call.startswith(("gh", "lem"))] == []
    assert run_git(world.checkout, "symbolic-ref", "-q", "HEAD") == MAIN
    assert run_git(world.checkout, "rev-parse", "HEAD") == start
    assert run_git(world.checkout, "tag", "--list") == f"v{PREVIOUS}"
    assert tracked(world) == files
    assert run_git(world.checkout, "status", "--porcelain") == "?? .venv/\n?? amp"
    assert f'"{PREVIOUS}"' in synced(world)
    assert refs(world.origin) == origin
    assert list(world.temporary.iterdir()) == []


OWNERS_PLUGIN = manifests(PREVIOUS)[MANIFESTS[0]].replace(
    b'"name": "lem",', b'"name": "lem",\n  "description": "the owner\'s edit",'
)


@pytest.mark.parametrize(
    ("edit", "red_at", "steps"),
    [
        (Edit(BEFORE_PUSH[0], MANIFESTS[0], OWNERS_PLUGIN), "the version", 1),
        (Edit(BEFORE_PUSH[0], MOVED[1], b'{"edited": true}\n'), "the version", 1),
        (Edit(BEFORE_PUSH[1], MOVED[0], b'BEFORE = "edited"\n'), "move_before", 2),
    ],
    ids=[
        "plugin.json edited during the full run",
        "a record edited during the full run",
        "before.py edited during uv sync",
    ],
)
def test_an_edit_nobody_committed_during_the_run_stops_it_and_goes_into_no_release(
    tmp_path: Path, edit: Edit, red_at: str, steps: int
) -> None:
    world = made(tmp_path, SUBJECTS)
    start = run_git(world.checkout, "rev-parse", "HEAD")
    files = tracked(world)
    origin = refs(world.origin)
    ran = released(world, edit=edit)
    assert ran.returncode == 1, ran.stdout
    assert f"red at: {red_at}" in ran.stdout
    assert any(edit.path in line for line in ran.stdout.splitlines()), ran.stdout
    assert calls(world)[:steps] == BEFORE_PUSH[:steps]
    assert BEFORE_PUSH[2] not in calls(world)
    assert run_git(world.checkout, "rev-parse", "HEAD") == start
    assert run_git(world.checkout, "tag", "--list") == f"v{PREVIOUS}"
    assert refs(world.origin) == origin
    assert tracked(world) == {**files, edit.path: edit.text}
    assert run_git(world.checkout, "status", "--porcelain") == (
        f" M {edit.path}\n?? .venv/\n?? amp"
    )
    if steps > 1:
        assert f'"{PREVIOUS}"' in synced(world)
    assert list(world.temporary.iterdir()) == []


@pytest.mark.parametrize(
    ("subjects", "code", "said", "steps"),
    [
        ((), 0, f"no release: no new commit since v{PREVIOUS}", []),
        (
            (f"chore(release): Lem {PREVIOUS} again",),
            0,
            f"no release: no new commit since v{PREVIOUS}",
            [],
        ),
        (
            ("docs: a page",),
            1,
            f"Lem {NUMBER}: the release after v{PREVIOUS}",
            BEFORE_PUSH[:1],
        ),
    ],
    ids=[
        "no commit since the tag",
        "only a chore(release) commit since the tag",
        "a docs commit since the tag counts",
    ],
)
def test_with_no_new_commit_since_the_last_tag_the_script_makes_no_release(
    tmp_path: Path, subjects: tuple[str, ...], code: int, said: str, steps: list[str]
) -> None:
    world = made(tmp_path, subjects)
    before = kept(world)
    # A release that starts stops at a red full run, which changes nothing.
    ran = released(world, red="full")
    assert ran.returncode == code, ran.stdout
    assert said in ran.stdout.splitlines()
    assert calls(world) == steps
    assert kept(world) == before


def on_feature(world: World) -> str:
    """The checkout on a branch of its own."""
    run_git(world.checkout, "switch", "--quiet", "-c", "feature")
    return "feature"


def edited(world: World) -> str:
    """`README.md` edited and not committed."""
    (world.checkout / "README.md").write_text("Lem, edited\n")
    return "README.md"


def staged(world: World) -> str:
    """`README.md` edited and staged."""
    edited(world)
    run_git(world.checkout, "add", "README.md")
    return "README.md"


def behind(world: World) -> str:
    """Origin's `main` moved after the checkout's last fetch."""
    commit(world.seed, "feat(board): another column", {"work/later.txt": b"later\n"})
    run_git(world.seed, "push", "--quiet", str(world.origin), "main")
    return "origin/main"


def ahead(world: World) -> str:
    """A commit on the checkout's `main` that origin does not hold."""
    commit(world.checkout, "fix(land): a local fix", {"work/local.txt": b"local\n"})
    return "origin/main"


def untracked(_world: World) -> str:
    """Only the untracked `amp`, which every checkout of these cases holds."""
    return ""


@pytest.mark.parametrize(
    "unfit",
    [on_feature, edited, staged, behind, ahead, untracked],
    ids=[
        "not on main",
        "an edit",
        "a staged edit",
        "behind origin",
        "ahead of origin",
        "an untracked file only",
    ],
)
def test_the_script_refuses_a_checkout_that_is_not_main_clean_at_origin_and_changes_nothing(
    tmp_path: Path, unfit: Callable[[World], str]
) -> None:
    world = made(tmp_path, SUBJECTS)
    named = unfit(world)
    before = kept(world)
    # A start that is not refused stops at a red full run, which changes nothing.
    ran = released(world, red="full")
    assert ran.returncode == 1, ran.stdout
    lines = ran.stdout.splitlines()
    refused = [line for line in lines if line.startswith("refused: ")]
    assert [named in line for line in refused] == ([True] if named else []), ran.stdout
    assert any(line.startswith("fix: ") for line in lines) == bool(named)
    assert calls(world) == ([] if named else BEFORE_PUSH[:1])
    assert kept(world) == before


def test_full_run_green_skips_the_full_run_only_for_head(tmp_path: Path) -> None:
    world = made(tmp_path, SUBJECTS)
    other = run_git(world.checkout, "rev-parse", "--short=8", "HEAD~1")
    before = kept(world)
    refused = released(world, "--full-run-green", other)
    assert refused.returncode == 1, refused.stdout
    assert f"refused: {other} is not HEAD" in refused.stdout
    assert calls(world) == []
    assert kept(world) == before
    head = run_git(world.checkout, "rev-parse", "--short=8", "HEAD")
    ran = released(world, "--full-run-green", head)
    assert ran.returncode == 0, ran.stdout
    assert calls(world)[: len(BEFORE_PUSH) - 1] == BEFORE_PUSH[1:]
    assert BEFORE_PUSH[0] not in calls(world)


def formula_on_main(world: World) -> str:
    """The tap's formula on the bare tap's `main`."""
    return run_git(world.tap, "show", "main:Formula/lem.rb")


@pytest.mark.parametrize("runs", ["main", "release"])
def test_after_the_push_the_script_publishes_the_release_in_its_order(
    tmp_path: Path, runs: str
) -> None:
    world = made(tmp_path, SUBJECTS)
    ran = released(world, runs=runs)
    assert ran.returncode == 0, ran.stdout
    released_commit = run_git(world.checkout, "rev-parse", "HEAD")
    after = [call.split(" ", 3)[:3] for call in calls(world)[len(BEFORE_PUSH) :]]
    lem_use = (
        [["lem", "use"], ["lem", "use", "main"]] if runs == "main" else [["lem", "use"]]
    )
    assert after == [
        *lem_use,
        ["gh", "repo", "clone"],
        ["curl", "-fsSL", "-o"],
        ["gh", "release", "create"],
        ["gh", "workflow", "run"],
    ]
    published = calls(world)[len(BEFORE_PUSH) + len(lem_use) :]
    assert "pySilver/homebrew-tap" in published[0].split()
    assert published[1].split()[-1] == ARCHIVE
    release = published[2].split()
    assert release[3] == TAG
    assert f"--title Lem {NUMBER}" in published[2]
    assert "--repo pySilver/lem" in published[2]
    site = published[3].split()
    assert (site[3], site[site.index("--ref") + 1]) == ("pages.yml", "main")
    sha256 = hashlib.sha256(f"archive of {ARCHIVE}\n".encode()).hexdigest()
    formula = formula_on_main(world)
    assert f'  url "{ARCHIVE}"' in formula
    assert f'  version "{NUMBER}"' in formula
    assert f'  sha256 "{sha256}"' in formula
    assert f'build-commit").write("{released_commit}\\n")' in formula
    assert f'assert_equal "{released_commit}", said.fetch("commit")' in formula
    assert run_git(world.tap, "log", "-1", "--format=%s", "main") == f"lem {NUMBER}"


def test_a_red_after_the_push_undoes_nothing_and_names_what_is_owed(
    tmp_path: Path,
) -> None:
    world = made(tmp_path, SUBJECTS)
    executable(world.tap / "hooks/pre-receive", REFUSE)
    tap_main = refs(world.tap)[MAIN]
    ran = released(world)
    assert ran.returncode == 1, ran.stdout
    released_commit = run_git(world.checkout, "rev-parse", "HEAD")
    assert run_git(world.checkout, "log", "-1", "--format=%s") == (
        f"chore(release): Lem {NUMBER}"
    )
    assert run_git(world.checkout, "rev-parse", f"refs/tags/{TAG}") == released_commit
    origin = refs(world.origin)
    assert (origin[MAIN], origin[f"refs/tags/{TAG}"]) == (
        released_commit,
        released_commit,
    )
    assert refs(world.tap)[MAIN] == tap_main
    lines = ran.stdout.splitlines()
    red = [line for line in lines if "red at: the tap's formula" in line]
    assert len(red) == 1, ran.stdout
    assert f"Lem {NUMBER} is pushed" in red[0]
    assert [call for call in calls(world) if call.startswith("gh release")] == []
    assert [call for call in calls(world) if call.startswith("gh workflow")] == []
    owed = lines[lines.index(red[0]) :]
    assert any(f"gh release create {TAG}" in line for line in owed)
    assert any("gh workflow run pages.yml" in line for line in owed)
    assert any(TAG in line and line.endswith(PREVIOUS) for line in owed)
    assert [
        place.name
        for place in world.temporary.iterdir()
        if place.is_dir() and place.name.startswith(f"lem-release-{TAG}-")
    ] == []
