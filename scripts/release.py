"""Make a release of Lem in one command: `.venv/bin/python -I -B scripts/release.py`.

It takes the steps of "A release" in AGENTS.md in their order, each one named entry of
`BEFORE_PUSH` or `AFTER_PUSH`: the full run on `main`, the version, `uv sync --locked`,
`move_before.py`, the release level, the commit, the tag and the push, then the steps that
publish the release. Each step's line is printed with a flush as it ends, as `tests/__main__.py`
flushes each level's line, so a caller that stops the script at its time limit has the lines of
the steps so far. The first red stops the run: it prints `red at: NAME` and the last lines of that
step's output, and exits 1.

The start changes nothing but origin's refs in the checkout (`git fetch origin main --tags`). It
refuses, with the reason and the fix, a checkout that is not on `main`, has a change in a tracked
file (staged or not; an untracked file does not count), or is not at `origin/main`, ahead or
behind; a `--full-run-green` commit that is not `HEAD`; and a local tag of the next number that
origin does not hold. The last release is origin's: the greatest `vX.Y.Z` that
`git ls-remote --tags origin` lists. With no commit since it but release commits, each one whose
whole subject is `chore(release): Lem NUMBER` (`RELEASE_SUBJECT`), the script says `no release:
no new commit since vPREVIOUS`, runs no step and exits 0. Any other subject counts as new work and
goes into the changelog, a `chore(release)` one with other words too.

The commit that passed the full run is the commit that is released: after the full run, before
the commit and before the push, `HEAD` must be the branch `main` at the commit the script started
on (then at the release commit on it), or the run is red at `main moved during the release`.
After the full run, before the version is written, and again before `move_before.py`, a change in
a tracked file the script did not write is red: an edit made during the run stays as it is, and
goes into no release commit. The push names the release commit, not the branch's tip. A push
that exits non-zero is read back with `git ls-remote`: origin holding both refs at the release
commit means the push went through; origin holding neither means it refused, and the restore
runs; anything else, or a read-back that fails too, restores nothing and says that origin's state
is unknown.

A red before the push, or a push that origin refused, moves back only what the script made: a
file it wrote goes back to its bytes before the script only while it still holds the bytes the
script wrote (one changed since is named and left); `main` goes back to the start commit only
while `HEAD` is `main` at the release commit (else the red names `HEAD`, resets nothing and keeps
the files the commit holds); the local tag goes only while it names the release commit; and
`uv sync --locked` runs again once a file is back, so the `.venv` says the old version. It never
pushes to undo and never touches an untracked file. One window stays: an edit of
`tests/unit/store/before.py` saved while `move_before.py` waits for its child is lost by
`move_before.py` itself, as in a release by hand.

The changelog, the body of the GitHub release, is written before the push, to
`lem-release-vNUMBER-notes.md` in the system's temporary folder: a red before the push removes
it, a red after the push keeps it, so the owed `gh release create` names a file that is there,
and a green release removes it.

After the push come the steps that publish the release: `lem use main` when `lem use` says that
this Mac runs `main`; the tap's formula, edited in a temporary clone of `pySilver/homebrew-tap`
to the tag's archive, its `sha256` as GitHub serves it and the release commit, committed and
pushed; the GitHub release; and the start of the site's build. A red there undoes nothing: the
release is out. It prints `Lem NUMBER is pushed; red at: NAME`, each step still owed with its
command, and the tag's version against the one the tap's formula still says, as the script read
it in its clone (`not read` before the clone, and `unknown` when the tap's push and its read-back
both fail). The last line of a green release names the release, the steps it took, the places
that say the new version, and the look at the published site that is still owed.

Each command runs in the checkout that holds this file, with its own `.venv/bin/python` and the
`git`, `uv`, `gh`, `lem`, `curl` and `shasum` of `PATH`, and with no variable that would aim git,
gh or uv at another repository or environment. It imports nothing of `lem`, and nothing outside
the standard library.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

ROOT = Path(__file__).resolve().parents[1]
PYTHON = str(ROOT / ".venv" / "bin" / "python")
# What would aim a call at another repository or environment than the checkout's: git's, as in
# `tests/unit/store/move_before.py:AIMED`, gh's (`GH_REPO`, as in
# `src/lem/adapters/forge_gh_shell.py`, and `GH_HOST`), and the two that would point `uv sync` at
# another virtual environment than the checkout's `.venv`.
CLEARED = frozenset(
    (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_COMMON_DIR",
        "GIT_INDEX_FILE",
        "GH_REPO",
        "GH_HOST",
        "VIRTUAL_ENV",
        "UV_PROJECT_ENVIRONMENT",
    ),
)
# The files that carry the version, each with how many `version` and `ref` fields it holds.
MANIFESTS = {
    ".claude-plugin/plugin.json": (1, 0),
    ".claude-plugin/marketplace.json": (1, 1),
    ".codex-plugin/plugin.json": (1, 0),
}
# The four files `move_before.py` writes, which the release commit takes with the version.
MOVED = (
    "tests/unit/store/before.py",
    "tests/unit/store/records/before-rich.json",
    "tests/unit/store/records/before-leaving.json",
    "tests/unit/store/records/before-shape.json",
)
VERSION = re.compile(r'("version"\s*:\s*")[^"\n]*(")')
REF = re.compile(r'("ref"\s*:\s*"v)[^"\n]*(")')
TAG = re.compile(r"refs/tags/v([0-9]+)\.([0-9]+)\.([0-9]+)")
PEELED = "^{}"
MAIN = "refs/heads/main"
# The whole subject of a release commit, NUMBER of three numbers; any other subject is new work.
RELEASE_SUBJECT = re.compile(r"chore\(release\): Lem [0-9]+\.[0-9]+\.[0-9]+")
# How many of a red step's last lines the red shows.
TAIL = 20
LEM_REPO = "pySilver/lem"
TAP_REPO = "pySilver/homebrew-tap"
FORMULA = "Formula/lem.rb"
ARCHIVE = "https://github.com/pySilver/lem/archive/refs/tags/{tag}.tar.gz"
# The changelog's groups in their order; each other type follows by name, then `other`.
GROUPS = ("feat", "fix", "perf", "refactor", "docs", "test", "chore")
OTHER = "other"
TYPED = re.compile(r"([A-Za-z][A-Za-z0-9-]*)(\([^)]*\))?!?: ")
# The fields of the tap's formula that a release changes, each held once: the archive's `url`,
# the `version`, the archive's `sha256` (two spaces in, so not the `uv` resource's), and the
# release commit in the `build-commit` line and in the test.
FORMULA_FIELDS = {
    "url": re.compile(
        r'^(  url "https://github\.com/pySilver/lem/archive/refs/tags/v)[^"\n]+(\.tar\.gz")$',
        re.MULTILINE,
    ),
    "version": re.compile(r'^(  version ")[^"\n]+(")$', re.MULTILINE),
    "sha256": re.compile(r'^(  sha256 ")[0-9a-f]{64}(")$', re.MULTILINE),
    "build-commit": re.compile(r'(build-commit"\)\.write\(")[0-9a-f]{40}(\\n"\))'),
    "the test's commit": re.compile(
        r'(assert_equal ")[0-9a-f]{40}(", said\.fetch\("commit"\))'
    ),
}
FORMULA_VERSION = re.compile(r'^  version "([^"\n]+)"$', re.MULTILINE)
SHA256 = re.compile(r"[0-9a-f]{64}")


class Refused(Exception):
    """The start refuses: what is wrong and what fixes it; nothing changed."""

    def __init__(self, why: str, fix: str) -> None:
        super().__init__(why)
        self.why = why
        self.fix = fix


class Red(Exception):
    """A step failed: the lines to show, the name of the red when it is not the step's, and
    whether the restore runs."""

    def __init__(
        self, lines: list[str], name: str = "", *, restore: bool = True
    ) -> None:
        super().__init__(name)
        self.lines = lines
        self.name = name
        self.restore = restore


@dataclass(frozen=True)
class Ran:
    """What a command ended with."""

    code: int
    out: str
    err: str

    @property
    def lines(self) -> list[str]:
        """The last lines of its output and its errors."""
        return f"{self.out}\n{self.err}".strip().splitlines()[-TAIL:]


@dataclass
class Release:
    """What the release is, and what the script made so far, which a red moves back."""

    start: str
    previous: str
    previous_commit: str
    number: str
    green_on: str
    # Each file the script wrote, with its bytes before the script and the bytes it wrote.
    written: dict[str, tuple[bytes, bytes]] = field(default_factory=dict)
    commit: str = ""
    tagged: bool = False
    noted: bool = False
    # After the push: the archive's `sha256` once computed, and what the tap's formula says.
    sha256: str = ""
    tap_says: str = "not read"

    @property
    def tag(self) -> str:
        """The release's tag."""
        return f"v{self.number}"

    @property
    def notes(self) -> Path:
        """The changelog's file, the body of the GitHub release."""
        return Path(tempfile.gettempdir()) / f"lem-release-{self.tag}-notes.md"

    @property
    def archive(self) -> str:
        """The URL of the tag's archive, which the tap's formula names."""
        return ARCHIVE.format(tag=self.tag)


@dataclass(frozen=True)
class Step:
    """One named step: what it does, returning a note for its line, or raising `Red`; after the
    push, also what the owner runs in its place when it did not run."""

    name: str
    act: Callable[[Release], str]
    owed: Callable[[Release], str] | None = None


def cleaned() -> dict[str, str]:
    """The environment of every command, without what would aim it elsewhere."""
    return {name: word for name, word in os.environ.items() if name not in CLEARED}


def command(*words: str) -> Ran:
    """A step's command, in the checkout, its output and its errors kept in their order."""
    done = subprocess.run(
        words,
        cwd=ROOT,
        env=cleaned(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
        check=False,
    )
    return Ran(done.returncode, done.stdout or "", "")


def git(*args: str) -> Ran:
    """`git -C ROOT ARGS`."""
    return git_in(ROOT, *args)


def git_in(where: Path, *args: str) -> Ran:
    """`git -C WHERE ARGS`: the checkout, or the clone of the tap."""
    return apart("git", "-C", str(where), *args)


def apart(*words: str) -> Ran:
    """A command in the checkout, its output and its errors kept apart, for a caller that
    reads its output."""
    done = subprocess.run(
        words,
        cwd=ROOT,
        env=cleaned(),
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
    )
    return Ran(done.returncode, done.stdout, done.stderr)


def said(*args: str) -> str:
    """What git prints, stripped, or nothing when it fails."""
    ran = git(*args)
    return "" if ran.code else ran.out.strip()


def passed(ran: Ran) -> None:
    """Red when the command failed."""
    if ran.code:
        raise Red([f"exit {ran.code}", *ran.lines])


def on_main(commit: str) -> None:
    """Red when `HEAD` is not the branch `main` at `commit`."""
    branch = said("symbolic-ref", "-q", "HEAD")
    head = said("rev-parse", "HEAD")
    if branch != MAIN or head != commit:
        where = branch.removeprefix("refs/heads/") or "a detached HEAD"
        raise Red(
            [f"HEAD is {where} at {head}; the release took main at {commit}"],
            "main moved during the release",
        )


# ---- The start: it refuses, or says there is no release, or gives the release. ----


def started(green: str) -> Release:
    """The release to make, once the checkout is fit for one; `Refused` when it is not."""
    branch = said("symbolic-ref", "-q", "HEAD")
    if branch != MAIN:
        where = branch.removeprefix("refs/heads/") or "a detached HEAD"
        raise Refused(
            f"the checkout is on {where}, not main",
            "git switch main, then run the script again",
        )
    clean()
    head = said("rev-parse", "HEAD")
    if (
        green
        and said("rev-parse", "--verify", "--quiet", f"{green}^{{commit}}") != head
    ):
        raise Refused(
            f"{green} is not HEAD ({head[:12]})",
            "run the full level on HEAD and name it, or run the script without "
            "--full-run-green",
        )
    fetched = git("fetch", "origin", "main", "--tags")
    if fetched.code:
        raise Refused(
            "git fetch origin main --tags failed: " + " ".join(fetched.lines[-2:]),
            "put right what git names, then run the script again",
        )
    at_origin()
    previous, previous_commit = last_release()
    major, minor, patch = previous.split(".")
    number = f"{major}.{minor}.{int(patch) + 1}"
    if said("rev-parse", "--verify", "--quiet", f"refs/tags/v{number}"):
        raise Refused(
            f"a local tag v{number} that origin does not hold",
            f"git tag -d v{number}, then run the script again",
        )
    return Release(head, previous, previous_commit, number, green)


def clean() -> None:
    """Refused when a tracked file has a change, staged or not."""
    status = git("status", "--porcelain", "--untracked-files=no")
    if status.code:
        raise Refused(
            "git status failed: " + " ".join(status.lines[-2:]),
            "put right what git names",
        )
    changed = [line[3:] for line in status.out.splitlines()]
    if changed:
        raise Refused(
            "an uncommitted change in a tracked file: " + ", ".join(changed[:5]),
            "commit the change or take it out, then run the script again",
        )


def at_origin() -> None:
    """Refused when `main` is not at `origin/main`, ahead or behind."""
    counts = said("rev-list", "--left-right", "--count", "origin/main...HEAD").split()
    if len(counts) != len(("behind", "ahead")):
        raise Refused(
            "the checkout has no origin/main after git fetch origin main",
            "give the checkout the remote origin of Lem, then run the script again",
        )
    behind, ahead = (int(count) for count in counts)
    if behind or ahead:
        raise Refused(
            f"main is {ahead} commits ahead of origin/main and {behind} behind it",
            "make main the commit of origin/main (git merge --ff-only origin/main, or push "
            "or drop the commits origin does not hold), then run the script again",
        )


def last_release() -> tuple[str, str]:
    """The greatest `vX.Y.Z` origin holds, as its number and its commit."""
    listed = git("ls-remote", "--tags", "origin")
    if listed.code:
        raise Refused(
            "git ls-remote --tags origin failed: " + " ".join(listed.lines[-2:]),
            "put right what git names, then run the script again",
        )
    found: dict[tuple[int, int, int], str] = {}
    for line in listed.out.splitlines():
        sha, _, ref = line.partition("\t")
        matched = TAG.fullmatch(ref.removesuffix(PEELED))
        if matched:
            key = (int(matched[1]), int(matched[2]), int(matched[3]))
            if ref.endswith(PEELED) or key not in found:
                found[key] = sha
    if not found:
        raise Refused(
            "origin holds no tag vX.Y.Z",
            'make the first release by hand, as AGENTS.md, "A release", says',
        )
    greatest = max(found)
    return ".".join(str(part) for part in greatest), found[greatest]


def new_commits(release: Release) -> int:
    """How many commits since the last release are not a release commit."""
    log = git("log", "--format=%s", f"{release.previous_commit}..HEAD")
    if log.code:
        raise Refused(
            f"git log v{release.previous}..HEAD failed: " + " ".join(log.lines[-2:]),
            "git fetch origin --tags, then run the script again",
        )
    return sum(
        1 for subject in log.out.splitlines() if not RELEASE_SUBJECT.fullmatch(subject)
    )


# ---- The steps up to the push, each undone by `restored` at a red. ----


def full_run(release: Release) -> str:
    """The full level on `main`, or its skip when the night's job ran it on `HEAD`."""
    if release.green_on:
        return f"skipped, green on {release.green_on} by --full-run-green"
    passed(command(PYTHON, "-I", "-B", "tests", "--level", "full"))
    return ""


def unchanged(release: Release) -> None:
    """Red when a tracked file the script did not write has a change, staged or not: an edit
    made during the run, which the release commit would take or `move_before.py` write over."""
    status = git("status", "--porcelain", "--untracked-files=no")
    passed(status)
    changed = [
        line[3:] for line in status.out.splitlines() if line[3:] not in release.written
    ]
    if changed:
        raise Red(
            [
                "a change in a tracked file, made during the release: "
                + ", ".join(changed[:5]),
                (
                    "it stays as it is, in no commit: commit it or take it out, then run "
                    "the script again"
                ),
            ],
        )


def version(release: Release) -> str:
    """The new number in the three manifests and the marketplace's `ref`; no file is written
    when a tracked file changed during the full run, or when a manifest does not hold the
    fields it should."""
    on_main(release.start)
    unchanged(release)
    texts: dict[str, tuple[bytes, bytes]] = {}
    for name, (versions, refs) in MANIFESTS.items():
        before = (ROOT / name).read_bytes()
        text, found = VERSION.subn(rf"\g<1>{release.number}\g<2>", before.decode())
        text, found_refs = REF.subn(rf"\g<1>{release.number}\g<2>", text)
        if (found, found_refs) != (versions, refs):
            raise Red(
                [
                    (
                        f"{name} holds {found} version and {found_refs} ref fields, "
                        f"not {versions} and {refs}; no file changed"
                    ),
                ],
            )
        texts[name] = (before, text.encode())
    for name, (before, after) in texts.items():
        release.written[name] = (before, after)
        (ROOT / name).write_bytes(after)
    return f"{release.number} in " + ", ".join(MANIFESTS)


def sync(_release: Release) -> str:
    """`uv sync --locked`, so the `.venv`'s Lem says the new number."""
    passed(command("uv", "sync", "--locked"))
    return ""


def move_before(release: Release) -> str:
    """`move_before.py PREVIOUS`, once no tracked file but the manifests the script wrote has a
    change; each file it changed is kept as written by the script, green or red, so a red
    puts it back."""
    unchanged(release)
    found = {name: (ROOT / name).read_bytes() for name in MOVED}
    try:
        ran = command(
            PYTHON,
            "-I",
            "-B",
            "tests/unit/store/move_before.py",
            release.previous,
        )
    finally:
        for name, before in found.items():
            now = (ROOT / name).read_bytes()
            if now != before:
                release.written[name] = (before, now)
    passed(ran)
    return f"BEFORE is {release.previous}"


def release_level(_release: Release) -> str:
    """The release level, which runs the six fast levels after its own checks."""
    passed(command(PYTHON, "-I", "-B", "tests", "--level", "release"))
    return ""


def commit(release: Release) -> str:
    """`chore(release): Lem NUMBER` of the files the script wrote, as the release level read
    them."""
    on_main(release.start)
    changed = [
        name
        for name, (_, after) in release.written.items()
        if (ROOT / name).read_bytes() != after
    ]
    if changed:
        raise Red(
            [
                f"{name} changed during the release, after the release level read it"
                for name in changed
            ],
        )
    ran = git(
        "commit",
        "-m",
        f"chore(release): Lem {release.number}",
        "--",
        *release.written,
    )
    passed(ran)
    release.commit = said("rev-parse", "HEAD")
    return release.commit[:12]


def tag(release: Release) -> str:
    """The tag `vNUMBER` on the release commit."""
    on_main(release.commit)
    passed(git("tag", release.tag, release.commit))
    release.tagged = True
    return release.tag


def changelog(subjects: list[str]) -> str:
    """The short changelog of these commit subjects: each once, as git prints it, under a
    heading for its type, in the order of `GROUPS`, then each other type by name, then
    `other` for a subject with no type; no release commit's subject, and no empty group."""
    grouped: dict[str, list[str]] = {}
    for subject in dict.fromkeys(subjects):
        if not subject or RELEASE_SUBJECT.fullmatch(subject):
            continue
        typed = TYPED.match(subject)
        grouped.setdefault(typed[1] if typed else OTHER, []).append(subject)
    others = sorted(name for name in grouped if name not in GROUPS and name != OTHER)
    order = [*GROUPS, *others, OTHER]
    parts = [
        "\n".join((f"## {name}", "", *(f"- {subject}" for subject in grouped[name])))
        for name in order
        if name in grouped
    ]
    return "\n\n".join(parts) + "\n"


def notes(release: Release) -> str:
    """The changelog of the commits since the last release, written before the push, so an
    owed `gh release create` after a red names a file that is there."""
    log = git("log", "--format=%s", f"{release.previous_commit}..{release.commit}")
    passed(log)
    release.notes.write_text(changelog(log.out.splitlines()))
    release.noted = True
    return str(release.notes)


def push(release: Release) -> str:
    """`git push --atomic origin main vNUMBER`, with `main` named by the release commit; a
    push that exits non-zero is read back from origin."""
    on_main(release.commit)
    ran = git(
        "push",
        "--atomic",
        "origin",
        f"{release.commit}:{MAIN}",
        f"refs/tags/{release.tag}",
    )
    if not ran.code:
        return f"main and {release.tag} at {release.commit[:12]} on origin"
    look = f"git ls-remote origin {MAIN} refs/tags/{release.tag}"
    read = git("ls-remote", "origin", MAIN, f"refs/tags/{release.tag}")
    unknown = "the push; origin's state is unknown"
    if read.code:
        raise Red(
            [*ran.lines, *read.lines, f"look at origin's two refs: {look}"],
            unknown,
            restore=False,
        )
    refs = {
        ref: sha
        for sha, _, ref in (line.partition("\t") for line in read.out.splitlines())
    }
    held = [
        refs.get(ref) == release.commit for ref in (MAIN, f"refs/tags/{release.tag}")
    ]
    if all(held):
        return f"origin's answer was lost; {look} names {release.commit[:12]} twice"
    if any(held):
        raise Red(
            [
                *ran.lines,
                f"origin holds one of the two refs at the release commit: {look}",
            ],
            unknown,
            restore=False,
        )
    raise Red(
        [*ran.lines, "origin holds neither main nor the tag at the release commit"]
    )


BEFORE_PUSH = (
    Step("the full run", full_run),
    Step("the version", version),
    Step("uv sync", sync),
    Step("move_before", move_before),
    Step("the release level", release_level),
    Step("the commit", commit),
    Step("the tag", tag),
    Step("the changelog", notes),
    Step("the push", push),
)


# ---- The steps after the push. A red here undoes nothing: the release is out. ----


def lem_use(_release: Release) -> str:
    """`lem use main` when `lem use` says that this Mac runs `main`; skipped when it says
    `release`."""
    asked = apart("lem", "use")
    passed(asked)
    try:
        runs = json.loads(asked.out)["result"]["runs"]
    except (ValueError, KeyError, TypeError) as error:
        raise Red([f"lem use gave no result.runs: {error}", *asked.lines]) from error
    if runs == "release":
        return "skipped, this Mac runs the release"
    if runs != "main":
        raise Red([f"lem use says that this Mac runs {runs!r}, not main or release"])
    passed(command("lem", "use", "main"))
    return "this Mac runs main, and its build moved to the release"


def formula_version(text: str) -> str:
    """The version the tap's formula says; `ValueError` when it says none, or more than one."""
    found = FORMULA_VERSION.findall(text)
    if len(found) != 1:
        raise ValueError(f"{FORMULA} holds {len(found)} version lines, not 1")
    return found[0]


def formula_edited(text: str, number: str, sha256: str, commit: str) -> str:
    """The tap's formula taking the release: the tag's archive in `url`, `version`, the
    archive's `sha256`, and the release commit in the `build-commit` line and in the test;
    `ValueError`, naming each field, when a field is not held exactly once."""
    values = {
        "url": number,
        "version": number,
        "sha256": sha256,
        "build-commit": commit,
        "the test's commit": commit,
    }
    wrong: list[str] = []
    for name, pattern in FORMULA_FIELDS.items():
        text, found = pattern.subn(
            lambda matched, value=values[name]: f"{matched[1]}{value}{matched[2]}", text
        )
        if found != 1:
            wrong.append(f"{name} {found} times")
    if wrong:
        raise ValueError(f"{FORMULA} holds " + ", ".join(wrong) + ", not once each")
    return text


def archive_sha256(release: Release, into: Path) -> str:
    """The `sha256` of the tag's archive as GitHub serves it after the push."""
    passed(command("curl", "-fsSL", "-o", str(into), release.archive))
    summed = command("shasum", "-a", "256", str(into))
    passed(summed)
    digest = summed.out.split(" ", 1)[0].strip()
    if not SHA256.fullmatch(digest):
        raise Red([f"shasum gave no sha256: {summed.out.strip()}"])
    return digest


def tap(release: Release) -> str:
    """The tap's formula, edited in a temporary clone of the tap, committed as `lem NUMBER`
    and pushed to the tap's `main`; the clone goes at the step's end, green or red. A push
    that exits non-zero is read back from the tap."""
    with tempfile.TemporaryDirectory(prefix=f"lem-release-{release.tag}-") as place:
        clone = Path(place) / "homebrew-tap"
        passed(command("gh", "repo", "clone", TAP_REPO, str(clone)))
        formula = clone / FORMULA
        text = formula.read_text()
        try:
            release.tap_says = formula_version(text)
            release.sha256 = archive_sha256(release, Path(place) / "archive.tar.gz")
            edited = formula_edited(
                text, release.number, release.sha256, release.commit
            )
        except ValueError as error:
            raise Red([str(error)]) from error
        formula.write_text(edited)
        passed(
            git_in(clone, "commit", "-q", "-m", f"lem {release.number}", "--", FORMULA)
        )
        mine = git_in(clone, "rev-parse", "HEAD").out.strip()
        pushed = git_in(clone, "push", "origin", f"HEAD:{MAIN}")
        if pushed.code:
            tap_read_back(release, clone, mine, pushed)
            release.tap_says = release.number
            return f"the tap's answer was lost; its main is {mine[:12]}"
    release.tap_says = release.number
    return f"{FORMULA} says {release.number}, sha256 {release.sha256[:12]}"


def tap_read_back(release: Release, clone: Path, mine: str, pushed: Ran) -> None:
    """After a tap push that exits non-zero: nothing when the tap's `main` is the script's
    commit; else red, with the version read in the clone, or the tap's state unknown."""
    origin = git_in(clone, "remote", "get-url", "origin").out.strip()
    look = f"git ls-remote {origin} {MAIN}"
    read = git_in(clone, "ls-remote", "origin", MAIN)
    if read.code:
        release.tap_says = f"unknown; read it with {look}"
        raise Red([*pushed.lines, *read.lines, f"the tap's state is unknown: {look}"])
    held = read.out.split("\t", 1)[0].strip()
    if held != mine:
        raise Red(
            [*pushed.lines, f"the tap's main is {held or 'not there'}, not {mine}"]
        )


def tap_owed(release: Release) -> str:
    """What the owner does in place of the tap's step."""
    digest = release.sha256 or (
        f"(curl -fsSL -o /tmp/lem-{release.tag}.tar.gz {release.archive} "
        f"&& shasum -a 256 /tmp/lem-{release.tag}.tar.gz)"
    )
    return (
        f"edit {FORMULA} of {TAP_REPO}: url {release.archive}, version "
        f'"{release.number}", sha256 {digest}, the commit {release.commit} in the '
        f"build-commit line and in the test; commit lem {release.number} and push the "
        "tap's main"
    )


def github_release(release: Release) -> str:
    """The GitHub release of the tag, titled `Lem NUMBER`, its body the changelog."""
    passed(command(*release_command(release)))
    release.notes.unlink(missing_ok=True)
    release.noted = False
    return f"{release.tag} on {LEM_REPO}"


def release_command(release: Release) -> tuple[str, ...]:
    """`gh release create` of the tag, which must be on GitHub already."""
    return (
        "gh",
        "release",
        "create",
        release.tag,
        "--repo",
        LEM_REPO,
        "--verify-tag",
        "--title",
        f"Lem {release.number}",
        "--notes-file",
        str(release.notes),
    )


SITE = ("gh", "workflow", "run", "pages.yml", "--repo", LEM_REPO, "--ref", "main")


def site(_release: Release) -> str:
    """The start of the site's build."""
    passed(command(*SITE))
    return "pages.yml started"


def shell_line(words: tuple[str, ...]) -> str:
    """A command as the owner types it."""
    return " ".join(f'"{word}"' if " " in word else word for word in words)


# The look at a page the release changed on the published site, which no script can take.
LOOK = "the look at a page the release changed on the published site"
AFTER_PUSH = (
    Step(
        "lem use main",
        lem_use,
        lambda _: "lem use, then lem use main when it says main",
    ),
    Step("the tap's formula", tap, tap_owed),
    Step(
        "the GitHub release",
        github_release,
        lambda release: shell_line(release_command(release)),
    ),
    Step("the site", site, lambda _: shell_line(SITE)),
)


# ---- The run, its red and its restore. ----


def ran_steps(steps: tuple[Step, ...], release: Release, taken: list[str]) -> None:
    """Each step in order, its line printed as it ends, and its name added to `taken`, with
    `(skipped)` when its note says it was skipped."""
    for step in steps:
        began = time.monotonic()
        try:
            note = step.act(release)
        except Red as red:
            red.name = red.name or step.name
            raise
        except OSError as error:
            raise Red([str(error)], step.name) from error
        seconds = round(time.monotonic() - began)
        print(
            f"{step.name}: green in {seconds} s{f'; {note}' if note else ''}",
            flush=True,
        )
        taken.append(
            f"{step.name} (skipped)" if note.startswith("skipped") else step.name
        )


def shown(red: Red, head: str = "") -> None:
    """The red's line and the last lines of its step."""
    print(f"{head}red at: {red.name}", flush=True)
    for line in red.lines:
        print(f"  {line}", flush=True)


def restored(release: Release) -> list[str]:
    """Move back what the script made before the push, and only that; what it did."""
    lines: list[str] = []
    files = True
    if release.commit:
        files = reset_main(release, lines)
    if release.tagged:
        drop_tag(release, lines)
    if files and put_back(release, lines):
        synced = command("uv", "sync", "--locked")
        if synced.code:
            lines.extend(
                [
                    f"uv sync --locked failed again, exit {synced.code}:",
                    *(f"  {line}" for line in synced.lines),
                    "the .venv may still say the new number: run uv sync --locked",
                ],
            )
        else:
            lines.append(f"uv sync --locked: the .venv says {release.previous} again")
    if release.noted:
        release.notes.unlink(missing_ok=True)
        lines.append(f"removed: {release.notes}")
    if not lines:
        lines.append("nothing to put back: the script had changed nothing")
    return lines


def reset_main(release: Release, lines: list[str]) -> bool:
    """`main` back at the start commit, only while `HEAD` is `main` at the release commit;
    whether the files may go back too."""
    if (
        said("symbolic-ref", "-q", "HEAD") != MAIN
        or said("rev-parse", "HEAD") != release.commit
    ):
        head = said("rev-parse", "HEAD")
        lines.append(
            f"main not reset: HEAD is {head}, not main at the release commit "
            f"{release.commit}; the files keep what that commit holds",
        )
        return False
    moved = git("update-ref", MAIN, release.start, release.commit)
    if moved.code:
        lines.append(f"main not reset: {' '.join(moved.lines)}")
        return False
    git("reset", "-q", "--", *release.written)
    lines.append(f"main back at {release.start}")
    return True


def drop_tag(release: Release, lines: list[str]) -> None:
    """The local tag removed, only while it names the release commit."""
    named = said(
        "rev-parse", "--verify", "--quiet", f"refs/tags/{release.tag}^{{commit}}"
    )
    if named != release.commit:
        lines.append(f"tag {release.tag} left: it names {named or 'nothing'}")
        return
    dropped = git("tag", "-d", release.tag)
    lines.append(
        f"tag {release.tag} removed"
        if not dropped.code
        else f"tag {release.tag} not removed: {' '.join(dropped.lines)}",
    )


def put_back(release: Release, lines: list[str]) -> bool:
    """Each file back at its bytes before the script, only while it holds the bytes the script
    wrote; whether one went back."""
    back = False
    for name, (before, after) in release.written.items():
        now = (ROOT / name).read_bytes()
        if now == after:
            (ROOT / name).write_bytes(before)
            lines.append(f"put back: {name}")
            back = True
        elif now != before:
            lines.append(f"left as it is, changed during the release: {name}")
    return back


def parsed(argv: list[str] | None) -> argparse.Namespace:
    """The options."""
    parser = argparse.ArgumentParser(
        prog=".venv/bin/python -I -B scripts/release.py",
        description='Make a release of Lem: the steps of "A release" in AGENTS.md, in their '
        "order, stopped at the first red step.",
    )
    parser.add_argument(
        "--full-run-green",
        metavar="COMMIT",
        default="",
        help="for the night's job, which ran the full level green on COMMIT: skip the "
        "script's own full run; COMMIT, short or full, must name HEAD",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Make the release; 0 when it is made or there is none to make, 1 at a refusal or a red."""
    options = parsed(argv)
    try:
        release = started(options.full_run_green)
        if not new_commits(release):
            print(f"no release: no new commit since v{release.previous}", flush=True)
            return 0
    except Refused as refused:
        print(f"refused: {refused.why}\nfix: {refused.fix}", flush=True)
        return 1
    print(f"Lem {release.number}: the release after v{release.previous}", flush=True)
    taken: list[str] = []
    try:
        ran_steps(BEFORE_PUSH, release, taken)
    except Red as red:
        shown(red)
        if red.restore:
            for line in restored(release):
                print(line, flush=True)
        return 1
    pushed = len(taken)
    try:
        ran_steps(AFTER_PUSH, release, taken)
    except Red as red:
        shown(red, f"Lem {release.number} is pushed; ")
        for line in owed(release, AFTER_PUSH[len(taken) - pushed :]):
            print(line, flush=True)
        return 1
    print(
        f"Lem {release.number} is released: {', '.join(taken)}; {release.number} is in "
        "the plugin's three manifests and the marketplace's ref on the tag "
        f"{release.tag}, in the tap's formula and in the GitHub release {release.tag}; "
        f"still owed: {LOOK}",
        flush=True,
    )
    return 0


def owed(release: Release, left: tuple[Step, ...]) -> list[str]:
    """After a red after the push: each step that did not run with what the owner runs, and
    the tag's version against the one the tap's formula says."""
    lines = [
        "the release is out; the owner finishes it by hand, with each step that did not run:",
        *(f"  {step.name}: {step.owed(release)}" for step in left if step.owed),
        f"  {LOOK}",
        (
            f"the tag {release.tag} says {release.number}; the tap's formula says "
            f"{release.tap_says}"
        ),
    ]
    if release.noted:
        lines.append(f"the changelog stays in {release.notes}")
    return lines


if __name__ == "__main__":
    sys.exit(main())
