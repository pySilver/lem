"""Make a release of Lem in one command: `.venv/bin/python -I -B scripts/release.py`.

It takes the steps of "A release" in AGENTS.md in their order, each one named entry of
`BEFORE_MERGE` or `AFTER_MERGE`, and prints each step's line with a flush as it ends, so a caller
that stops the script at its time limit has the lines of the steps so far. The release reaches
`main` through a version pull request, never by a push of `main`: the script pushes only the
branch `release/vNUMBER` and, after GitHub's merge, the tag on the merge commit.

A red before the merge prints `red at: NAME`, moves back only what the script made (its files,
its pull request and its branch on origin, `HEAD` back on `main`) and exits 1. A red after the
merge undoes nothing and prints what is owed. A merge with no tag is taken up by the next run
(`resumed`), after the same proof of the merge commit.

Each command runs in the checkout that holds this file, with its own `.venv/bin/python` and the
tools of `PATH`, with no variable that would aim git, gh or uv elsewhere. It imports nothing of
`lem`, and nothing outside the standard library.
"""

import argparse
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote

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
# Each file a release commit may change: `version` writes the manifests and `move_before` the
# four files above, and `commit` takes only what those two wrote. A branch or a merge that
# changes any other file is no release of this script's.
RELEASED = frozenset((*MANIFESTS, *MOVED))
VERSION = re.compile(r'("version"\s*:\s*")[^"\n]*(")')
REF = re.compile(r'("ref"\s*:\s*"v)[^"\n]*(")')
TAG = re.compile(r"refs/tags/v([0-9]+)\.([0-9]+)\.([0-9]+)")
PEELED = "^{}"
MAIN = "refs/heads/main"
# The whole subject of a release commit, NUMBER of three numbers; any other subject is new work.
RELEASE_SUBJECT = re.compile(r"chore\(release\): Lem [0-9]+\.[0-9]+\.[0-9]+")
# The line of the pull request's body that names the commit of `main` the script tested.
TESTED_BASE = re.compile(r"^tested-base: ([0-9a-f]{40})$", re.MULTILINE)
# The jobs of GitHub Actions that must pass on the pull request's head before the merge, and
# on a merged one's head before its tag, by the `name` of their check runs: the `name:` value
# of each job in the workflows `CI` and `Full checks`, which holds the slash. A run counts only
# when its app is `ACTIONS` and its `head_sha` is the release commit; the newest such run of a
# name decides. Any conclusion but `success` is red.
JOBS = ("Lem / portable", "Lem / full")
ACTIONS = "github-actions"
# GitHub's `mergeStateStatus` of a pull request that the merge may take, and of one that the
# script waits for; any other (`BEHIND`, `DIRTY`, `DRAFT`) is red.
READY = frozenset(("CLEAN", "UNSTABLE", "HAS_HOOKS"))
WAITING = frozenset(("UNKNOWN", "BLOCKED"))
PULL_URL = re.compile(r"/pull/([0-9]+)\s*$")
# How long the script waits for `JOBS` to pass and GitHub to call the pull request mergeable: a
# guess at a run of the jobs on GitHub's macOS runner, kept under the 45 minutes in which the
# night's job lets the whole script run (its RELEASE_LIMIT, read 2026-12-20), so that the
# script's own red, which closes the pull request, comes before the job kills it. The script
# reads again every `--every` seconds; `--checks-limit` and `--every 0` are for the tests.
CHECKS_LIMIT = 30 * 60
EVERY = 30.0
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
# released commit in the `build-commit` line and in the test.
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


class Stopped(Red):
    """A stop signal (SIGINT, SIGTERM) during the steps: a red like any other, so that the
    restore runs before the merge, and the owed steps are named after it."""


STOPS = (signal.SIGINT, signal.SIGTERM)
# Each fault a step may meet that is not a red of its own: it becomes a red of the step, so the
# restore runs before the merge and the owed steps are named after it.
FAULTS = (
    ArithmeticError,
    AttributeError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    subprocess.SubprocessError,
)


def stopping(number: int, _frame: object) -> None:
    """Raise `Stopped` at the first stop signal; a later one is ignored, so that the restore
    or the lines of what is owed come to their end. `subprocess.run` kills its child."""
    for each in STOPS:
        signal.signal(each, signal.SIG_IGN)
    name = signal.Signals(number).name
    raise Stopped([f"the script got {name}"], f"stopped by {name}")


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
    noted: bool = False
    # The branch on origin, the pull request and GitHub's merge commit, once each exists.
    pushed: bool = False
    pull: str = ""
    merge: str = ""
    # The branch the pull request merged into, as GitHub names it; empty when gh gave none.
    base: str = ""
    # After the merge: the archive's `sha256` once computed, and what the tap's formula says.
    sha256: str = ""
    tap_says: str = "not read"
    # How many seconds the script waits between two reads of the pull request's state, and
    # how long it waits in all.
    every: float = EVERY
    limit: float = CHECKS_LIMIT

    @property
    def tag(self) -> str:
        """The release's tag."""
        return f"v{self.number}"

    @property
    def branch(self) -> str:
        """The branch of the version pull request."""
        return f"release/{self.tag}"

    @property
    def subject(self) -> str:
        """The subject of the release commit, of the pull request and of its merge."""
        return f"chore(release): Lem {self.number}"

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
    merge, also what the owner does in its place when it did not run."""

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


def on_origin(ref: str) -> Ran:
    """`git ls-remote origin REF`; its output is the ref's commit, or empty when origin has
    no such ref."""
    read = git("ls-remote", "origin", ref)
    if read.code:
        return read
    return Ran(0, read.out.split("\t", 1)[0].strip(), "")


def gh_json(*args: str) -> tuple[Ran, object]:
    """`gh ARGS` with `--json`, and what its output decodes to; None when it failed or its
    output is no JSON."""
    ran = apart("gh", *args)
    if ran.code:
        return ran, None
    try:
        return ran, json.loads(ran.out)
    except ValueError:
        return ran, None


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


def own_pulls(release: Release, state: str) -> list[dict[str, object]] | None:
    """The pull requests of `release/vNUMBER` in STATE whose branch is Lem's own, not a fork's
    of the same name; None when gh gives no list."""
    _, pulls = gh_json(
        *("pr", "list", "--repo", LEM_REPO, "--head", release.branch, "--state", state),
        *(
            "--json",
            "number,state,mergeCommit,headRefOid,baseRefName,body,isCrossRepository",
        ),
    )
    if not isinstance(pulls, list):
        return None
    return [
        pull
        for pull in pulls
        if isinstance(pull, dict) and pull.get("isCrossRepository") is False
    ]


def resumed(release: Release) -> bool:
    """Whether GitHub merged the release's pull request, which the next steps then take up;
    `Refused` at two merges, or at one still open from an earlier run."""
    pulls = own_pulls(release, "all")
    if pulls is None:
        raise Refused(
            f"gh pr list --head {release.branch} gave no list",
            "put right what gh names (gh auth status), then run the script again",
        )
    by_state: dict[str, list[dict[str, object]]] = {}
    for pull in pulls:
        by_state.setdefault(str(pull.get("state")), []).append(pull)
    merged, opened = by_state.get("MERGED", []), by_state.get("OPEN", [])
    if len(merged) > 1:
        raise Refused(
            f"{len(merged)} merged pull requests for {release.branch}",
            "tag the right merge by hand (git push origin COMMIT:refs/tags/"
            f"{release.tag}), then run the script again",
        )
    if merged:
        from_pull(release, merged[0])
        return True
    if opened:
        number = opened[0].get("number")
        raise Refused(
            f"#{number} for {release.branch} is open, from an earlier run",
            f"gh pr close {number} --repo {LEM_REPO} --delete-branch, then run the "
            "script again",
        )
    return False


def swept(release: Release) -> str:
    """A `release/vNUMBER` on origin with no pull request open or merged: deleted, with a lease
    on its commit, when it is a release commit of this script's (`foreign` finds none);
    `Refused`, naming it, when it is not. What was done, or nothing."""
    ref = f"refs/heads/{release.branch}"
    held = on_origin(ref)
    if held.code:
        raise Refused(
            f"git ls-remote origin {ref} failed: " + " ".join(held.lines),
            "put right what git names, then run the script again",
        )
    if not held.out:
        return ""
    why = foreign(release, ref, held.out)
    if why:
        raise Refused(
            f"origin holds {release.branch} at {held.out}, with no pull request open or "
            f"merged, and it is no release commit of the script: {why}",
            f"look at {release.branch}, then delete it (git push origin --delete "
            f"{release.branch}) or give it another name, and run the script again",
        )
    gone = git("push", f"--force-with-lease={ref}:{held.out}", "origin", f":{ref}")
    if gone.code:
        raise Refused(
            f"{release.branch} at {held.out} on origin, and its delete failed: "
            + " ".join(gone.lines),
            f"git push origin --delete {release.branch}, then run the script again",
        )
    return (
        f"deleted {release.branch} at {held.out[:12]} on origin: an earlier run left it"
    )


def foreign(release: Release, ref: str, sha: str) -> str:
    """Why the commit SHA of REF is no release commit of the script, or nothing: its subject
    is the release's, it changes only `RELEASED`, and its parent is on origin's `main`."""
    if (
        git("fetch", "--quiet", "origin", ref).code
        or said("rev-parse", "FETCH_HEAD") != sha
    ):
        return "its commit could not be fetched"
    subject = said("log", "-1", "--format=%s", sha)
    if subject != release.subject:
        return f"its subject is {subject!r}"
    beyond = outside_release(f"{sha}^1", sha)
    if beyond:
        return "it changes " + ", ".join(beyond[:5])
    if git("merge-base", "--is-ancestor", f"{sha}^1", "origin/main").code:
        return "its parent is not on origin's main"
    return ""


def outside_release(base: str, commit: str) -> list[str]:
    """Each file that COMMIT changes against BASE and a release does not write; a line that
    says so when git cannot tell."""
    diff = git("diff", "--name-only", "--no-renames", base, commit)
    if diff.code:
        return [f"(git diff {base} {commit} failed)"]
    return sorted(set(diff.out.split()) - RELEASED)


def from_pull(release: Release, pull: dict[str, object]) -> None:
    """The release as its merged pull request left it: the number, the head, the merge
    commit and the base the script tested, which the proof then checks."""
    merge = pull.get("mergeCommit")
    body = str(pull.get("body") or "")
    tested = TESTED_BASE.search(body)
    release.pull = str(pull.get("number"))
    release.commit = str(pull.get("headRefOid") or "")
    release.merge = str(merge.get("oid") or "") if isinstance(merge, dict) else ""
    release.start = tested[1] if tested else ""
    release.base = str(pull.get("baseRefName") or "")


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


# ---- The steps up to the merge, each undone by `restored` at a red. ----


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
    them, on a detached `HEAD`: `main` stays at the start until GitHub merges the release."""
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
    passed(git("switch", "--quiet", "--detach"))
    passed(git("commit", "-m", release.subject, "--", *release.written))
    release.commit = said("rev-parse", "HEAD")
    return release.commit[:12]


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
    """The changelog of the commits since the last release, written before the merge, so an
    owed `gh release create` after a red names a file that is there."""
    log = git(
        "log",
        "--format=%s",
        f"{release.previous_commit}..{release.merge or release.commit}",
    )
    passed(log)
    release.notes.write_text(changelog(log.out.splitlines()))
    release.noted = True
    return str(release.notes)


def branch(release: Release) -> str:
    """The release commit pushed as `release/vNUMBER`, the one ref the script pushes before
    the merge; a push that exits non-zero is read back from origin."""
    ref = f"refs/heads/{release.branch}"
    ran = git("push", "origin", f"{release.commit}:{ref}")
    if ran.code:
        held = on_origin(ref)
        if held.code or held.out != release.commit:
            raise Red([f"exit {ran.code}", *ran.lines, *held.lines])
    release.pushed = True
    return f"{release.branch} at {release.commit[:12]} on origin"


def pull_request(release: Release) -> str:
    """The version pull request into `main`, its body naming the base the script tested; an
    answer that is lost is read back from GitHub."""
    body = (
        f"The release Lem {release.number}, made by scripts/release.py.\n\n"
        f"tested-base: {release.start}\n"
    )
    ran = apart(
        *("gh", "pr", "create", "--repo", LEM_REPO, "--base", "main"),
        *("--head", release.branch, "--title", release.subject, "--body", body),
    )
    made = PULL_URL.search(ran.out) if not ran.code else None
    if made:
        release.pull = made[1]
        return f"#{release.pull}"
    pulls = own_pulls(release, "open")
    if pulls is not None and len(pulls) == 1:
        release.pull = str(pulls[0].get("number"))
        return f"#{release.pull}; gh's answer was lost"
    raise Red([f"exit {ran.code}", *ran.lines])


def checks(release: Release) -> str:
    """Wait, up to `release.limit`, until each job of `JOBS` passed on the release commit and
    GitHub calls the pull request mergeable, read every `release.every` seconds. A job that
    ends in any other way than success is red at once, and so are a `main` that moved, a
    conflict and a draft; a read that fails waits, and its error shows at the limit."""
    deadline = time.monotonic() + release.limit
    while True:
        said = {name: job(release, name) for name in JOBS}
        ended = [
            f"{name}: {word}" for name, word in said.items() if word.startswith("red")
        ]
        if ended:
            raise Red([f"a job of #{release.pull} on {release.commit[:12]}:", *ended])
        state, merge_said = merge_state(release)
        if all(word == "success" for word in said.values()) and state in READY:
            return f"{', '.join(JOBS)} passed; GitHub says {merge_said}"
        if time.monotonic() >= deadline:
            raise Red(
                [
                    f"#{release.pull} is not ready after {release.limit:.0f} s:",
                    *(f"{name}: {word}" for name, word in said.items()),
                    merge_said,
                ],
            )
        time.sleep(release.every)


def job(release: Release, name: str) -> str:
    """What the newest run of the job NAME of GitHub Actions on the release commit says:
    `success`, `red: CONCLUSION`, `waiting: STATUS`, or `unread: ERROR`."""
    path = f"repos/{LEM_REPO}/commits/{release.commit}/check-runs"
    ran, body = gh_json(
        "api", f"{path}?check_name={quote(name, safe='')}&filter=latest&per_page=100"
    )
    if not isinstance(body, dict) or not isinstance(body.get("check_runs"), list):
        return "unread: " + (" ".join(ran.lines) or "no list of check runs")
    runs = [
        run
        for run in body["check_runs"]
        if isinstance(run, dict)
        and run.get("name") == name
        and run.get("head_sha") == release.commit
        and isinstance(run.get("app"), dict)
        and run["app"].get("slug") == ACTIONS
    ]
    if not runs:
        return "waiting: not reported"
    newest = max(runs, key=lambda run: int(run.get("id") or 0))
    if newest.get("status") != "completed":
        return f"waiting: {newest.get('status')}"
    conclusion = newest.get("conclusion")
    return "success" if conclusion == "success" else f"red: {conclusion}"


def jobs_passed(release: Release) -> str:
    """Each job of `JOBS` passed on the head of the merged pull request, read once: red, with
    no tag, when one ended in another way, and when one is absent or still runs."""
    said = {name: job(release, name) for name in JOBS}
    lines = [f"{name}: {word}" for name, word in said.items()]
    if any(word.startswith("red") for word in said.values()):
        raise Red([f"a job of #{release.pull} on {release.commit[:12]}:", *lines])
    if not all(word == "success" for word in said.values()):
        raise Red(
            [*lines, f"run the script again after the checks of #{release.pull} pass"]
        )
    return f"{', '.join(JOBS)} passed on {release.commit[:12]}"


def merge_state(release: Release) -> tuple[str | None, str]:
    """GitHub's `mergeStateStatus` of the pull request and a line for it; None when unread.
    `BEHIND` and `DIRTY` are red at `main moved during the release`, and any state but those
    and the ones of `READY` and `WAITING` is red."""
    read, pull = gh_json(
        *("pr", "view", release.pull, "--repo", LEM_REPO),
        *("--json", "mergeStateStatus,mergeable"),
    )
    if not isinstance(pull, dict):
        return None, "mergeStateStatus unread: " + " ".join(read.lines)
    state = pull.get("mergeStateStatus")
    said = f"mergeStateStatus {state}, mergeable {pull.get('mergeable')}"
    if state in {"BEHIND", "DIRTY"}:
        raise Red([f"#{release.pull}: {said}"], "main moved during the release")
    if state not in READY | WAITING:
        raise Red([f"#{release.pull}: {said}"])
    return state, said


def squash(release: Release) -> str:
    """GitHub's squash merge of the pull request at the head the checks read, once origin's
    `main` is still the tested base; the outcome is read back from GitHub, whatever
    `gh pr merge` says."""
    main = on_origin(MAIN)
    if main.code or main.out != release.start:
        raise Red(
            [
                *(main.lines if main.code else []),
                f"origin's main is {main.out or 'unread'}, not {release.start}",
            ],
            "main moved during the release",
        )
    ran = command(
        *("gh", "pr", "merge", release.pull, "--repo", LEM_REPO, "--squash"),
        *("--match-head-commit", release.commit, "--subject", release.subject),
        *("--body", "", "--delete-branch"),
    )
    read, pull = gh_json(
        *("pr", "view", release.pull, "--repo", LEM_REPO),
        *("--json", "state,mergeCommit,baseRefName"),
    )
    if not isinstance(pull, dict):
        look = f"gh pr view {release.pull} --repo {LEM_REPO}"
        raise Red(
            [
                *ran.lines,
                *read.lines,
                (
                    f"look at #{release.pull} ({look}): when it is merged, the next run takes "
                    "the release up; when it is open, close it and delete its branch"
                ),
            ],
            "the merge; GitHub's state is unknown",
            restore=False,
        )
    if pull.get("state") != "MERGED":
        raise Red([f"#{release.pull} is {pull.get('state')}", *ran.lines])
    merge = pull.get("mergeCommit")
    release.merge = str(merge.get("oid") or "") if isinstance(merge, dict) else ""
    release.base = str(pull.get("baseRefName") or "")
    if not release.merge:
        raise Red(
            [f"#{release.pull} is merged with no merge commit read"], restore=False
        )
    lost = "; gh's answer was lost" if ran.code else ""
    return f"#{release.pull} merged as {release.merge[:12]}{lost}"


BEFORE_MERGE = (
    Step("the full run", full_run),
    Step("the version", version),
    Step("uv sync", sync),
    Step("move_before", move_before),
    Step("the release level", release_level),
    Step("the commit", commit),
    Step("the changelog", notes),
    Step("the branch", branch),
    Step("the pull request", pull_request),
    Step("the checks", checks),
    Step("the merge", squash),
)


# ---- The steps after the merge. A red here undoes nothing: the release is on main. ----


def proof(release: Release) -> str:
    """Red, naming each difference, unless the merge commit is the release the script tested:
    on origin's `main`, the tested base as its first parent and as the one parent of the head,
    the tree of the checked head, the release's subject and NUMBER in each manifest."""
    passed(git("fetch", "--quiet", "origin", "main"))
    main = said("rev-parse", "FETCH_HEAD")
    passed(git("fetch", "--quiet", "origin", f"refs/pull/{release.pull}/head"))
    fetched = said("rev-parse", "FETCH_HEAD")
    merge = release.merge
    differs = [
        f"{what} is {found or 'unread'}, not {wanted or 'named'}"
        for what, found, wanted in (
            ("the pull request's head", fetched, release.commit),
            ("the parent of that head", parents_of(fetched), release.start),
            ("its first parent", said("rev-parse", f"{merge}^1"), release.start),
            (
                "its tree",
                said("rev-parse", f"{merge}^{{tree}}"),
                tree_of(release.commit),
            ),
            ("its subject", said("log", "-1", "--format=%s", merge), release.subject),
        )
        if not found or found != wanted
    ]
    differs.extend(off_main(release, main))
    differs.extend(unversioned(release))
    beyond = outside_release(f"{merge}^1", merge) if merge else []
    if beyond:
        differs.append("its changes reach " + ", ".join(beyond[:5]))
    if differs:
        raise Red(
            [f"the merge commit {merge or '(none)'} of #{release.pull}:", *differs]
        )
    return f"{merge[:12]} is the release that the script tested on {release.start[:12]}"


def parents_of(commit: str) -> str:
    """The parents of COMMIT, one space between two, or nothing when there is no such
    commit."""
    line = said("rev-list", "--parents", "-n", "1", commit) if commit else ""
    return " ".join(line.split()[1:])


def off_main(release: Release, main: str) -> list[str]:
    """Why the merge commit is not on origin's `main` at MAIN, which a later merge may have
    moved: a pull request whose base GitHub names another branch, or a merge that `main`
    does not hold."""
    wrong = (
        [f"its base is {release.base}, not main"]
        if release.base not in {"", "main"}
        else []
    )
    held = (
        main
        and release.merge
        and not git("merge-base", "--is-ancestor", release.merge, main).code
    )
    if not held:
        wrong.append(f"origin's main {main[:12] or '(unread)'} does not hold it")
    return wrong


def tree_of(commit: str) -> str:
    """The tree of COMMIT, or nothing when there is no such commit."""
    return said("rev-parse", f"{commit}^{{tree}}") if commit else ""


def unversioned(release: Release) -> list[str]:
    """Each manifest of the merge commit that does not say NUMBER in each of its fields."""
    wrong: list[str] = []
    for name, (versions, refs) in MANIFESTS.items():
        text = said("show", f"{release.merge}:{name}")
        held = (
            sum(
                found[0].endswith(f'"{release.number}"')
                for found in VERSION.finditer(text)
            ),
            sum(
                found[0].endswith(f'v{release.number}"') for found in REF.finditer(text)
            ),
        )
        if held != (versions, refs) or not text:
            wrong.append(f"{name} does not say {release.number} in each field")
    return wrong


def tag(release: Release) -> str:
    """The tag `vNUMBER` on the merge commit, pushed by its commit, so no local tag is left
    at a red; a push that exits non-zero is read back, and a tag on another commit is red."""
    ref = f"refs/tags/{release.tag}"
    ran = git("push", "origin", f"{release.merge}:{ref}")
    note = f"{release.tag} at {release.merge[:12]} on origin"
    if ran.code:
        held = on_origin(ref)
        if held.code or held.out != release.merge:
            where = held.out or "nothing" if not held.code else "unread"
            raise Red(
                [
                    *ran.lines,
                    *(held.lines if held.code else []),
                    f"origin's {release.tag} names {where}",
                ]
            )
        note += "; origin's answer was lost"
    return note


def local_main(release: Release) -> str:
    """`main` of the checkout at the merge: from the detached release commit, a switch to
    `main` and a fast-forward; a `main` that holds the merge already stays."""
    branch = said("symbolic-ref", "-q", "HEAD")
    head = said("rev-parse", "HEAD")
    if (
        branch == MAIN
        and not git("merge-base", "--is-ancestor", release.merge, head).code
    ):
        return "main holds the merge already"
    if branch or head != release.commit:
        where = branch.removeprefix("refs/heads/") or "a detached HEAD"
        raise Red(
            [f"HEAD is {where} at {head}, not the release commit {release.commit}"]
        )
    passed(git("switch", "--quiet", "main"))
    passed(git("merge", "--quiet", "--ff-only", release.merge))
    return f"main at {release.merge[:12]}"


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
    archive's `sha256`, and the released commit in the `build-commit` line and in the test;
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
    """The `sha256` of the tag's archive as GitHub serves it after the tag's push."""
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
            edited = formula_edited(text, release.number, release.sha256, release.merge)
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
        f'"{release.number}", sha256 {digest}, the commit {release.merge} in the '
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
PROOF = Step(
    "the proof",
    proof,
    lambda release: (
        f"nothing is tagged, and each run stops at this proof until the owner looks at "
        f"#{release.pull} and puts right what differs"
    ),
)
AFTER_MERGE = (
    PROOF,
    Step("the tag", tag),
    Step(
        "main",
        local_main,
        lambda release: f"git switch main, then git merge --ff-only {release.merge}",
    ),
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
# A merge with no tag, taken up by the next run: the proof, the jobs on the merged head (a
# person may have merged before they ended), the changelog that the run which merged may have
# left in no file, then the steps from the tag on.
RESUMED = (
    PROOF,
    Step(
        "the jobs",
        jobs_passed,
        lambda release: (
            f"nothing is tagged; a next run tags the merge of #{release.pull} only once "
            f"{' and '.join(JOBS)} passed on its head {release.commit[:12]}"
        ),
    ),
    Step("the changelog", notes),
    *AFTER_MERGE[1:],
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
        except FAULTS as error:
            raise Red([f"{type(error).__name__}: {error}"], step.name) from error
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
    """Move back what the script made before the merge, and only that; what it did. It never
    touches `main` on origin."""
    lines: list[str] = []
    if release.pull:
        closed = command("gh", "pr", "close", release.pull, "--repo", LEM_REPO)
        lines.append(
            f"#{release.pull} closed"
            if not closed.code
            else f"#{release.pull} not closed: {' '.join(closed.lines)}"
        )
    if release.pushed:
        lines.append(branch_deleted(release))
    files, switched = back_on_main(release, lines)
    if files and (put_back(release, lines) or switched):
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


def branch_deleted(release: Release) -> str:
    """The branch on origin deleted, only while it names the release commit."""
    ref = f"refs/heads/{release.branch}"
    gone = git(
        "push", f"--force-with-lease={ref}:{release.commit}", "origin", f":{ref}"
    )
    if gone.code:
        return f"{release.branch} left on origin: {' '.join(gone.lines)}"
    return f"{release.branch} deleted on origin"


def back_on_main(release: Release, lines: list[str]) -> tuple[bool, bool]:
    """`HEAD` back on `main` from the release commit, or from the start when the commit
    failed; whether the files may go back, and whether the switch put them back."""
    branch = said("symbolic-ref", "-q", "HEAD")
    head = said("rev-parse", "HEAD")
    if branch or head not in {release.start, release.commit} - {""}:
        if release.commit and (branch, head) != (MAIN, release.start):
            where = branch.removeprefix("refs/heads/") or "a detached HEAD"
            lines.append(
                f"HEAD left as it is: {where} at {head}, not the release commit "
                f"{release.commit}; the files keep what that commit holds"
            )
            return False, False
        return True, False
    switched = git("switch", "--quiet", "main")
    if switched.code:
        lines.append(f"HEAD not back on main: {' '.join(switched.lines)}")
        return False, False
    lines.append(f"HEAD back on main at {release.start}")
    return True, head == release.commit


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


def seconds(text: str) -> float:
    """A count of seconds: a finite number, 0 or more."""
    try:
        value = float(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from error
    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError(f"{text!r} is not a finite number, 0 or more")
    return value


def parsed(argv: list[str] | None) -> argparse.Namespace:
    """The options."""
    parser = argparse.ArgumentParser(
        prog=".venv/bin/python -I -B scripts/release.py",
        description='Make a release of Lem: the steps of "A release" in AGENTS.md, in their '
        "order, stopped at the first red step.",
    )
    parser.add_argument(
        "--every",
        metavar="SECONDS",
        type=seconds,
        default=EVERY,
        help="how many seconds to wait between two reads of the pull request's state "
        "(0 is for the tests)",
    )
    parser.add_argument(
        "--checks-limit",
        metavar="SECONDS",
        type=seconds,
        default=CHECKS_LIMIT,
        help="how many seconds to wait in all for the jobs and the merge state (a short "
        "one is for the tests)",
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
        release.every = options.every
        release.limit = options.checks_limit
        again = resumed(release)
        if not again and not new_commits(release):
            print(f"no release: no new commit since v{release.previous}", flush=True)
            return 0
        left = "" if again else swept(release)
    except Refused as refused:
        print(f"refused: {refused.why}\nfix: {refused.fix}", flush=True)
        return 1
    if left:
        print(left, flush=True)
    for each in STOPS:
        signal.signal(each, stopping)
    taken: list[str] = []
    if again:
        print(
            f"Lem {release.number}: #{release.pull} merged it with no tag {release.tag}; "
            "the run takes it up there",
            flush=True,
        )
        return published(release, RESUMED, taken)
    print(f"Lem {release.number}: the release after v{release.previous}", flush=True)
    try:
        ran_steps(BEFORE_MERGE, release, taken)
    except Red as red:
        stopped_before_merge(release, red)
        return 1
    return published(release, AFTER_MERGE, taken)


def stopped_before_merge(release: Release, red: Red) -> None:
    """A red before the merge: its lines and the restore; a stop that came after GitHub
    merged takes the lines of a red after the merge instead. A stop signal is ignored from
    here on, so that a second one cannot cut the restore short."""
    for each in STOPS:
        signal.signal(each, signal.SIG_IGN)
    if isinstance(red, Stopped) and merged_on_github(release):
        shown(red, f"Lem {release.number} is merged in #{release.pull}; ")
        print(f"  {said_owed(AFTER_MERGE[1], release)}", flush=True)
        return
    shown(red)
    if red.restore:
        for line in restored(release):
            print(line, flush=True)


def merged_on_github(release: Release) -> bool:
    """Whether GitHub merged the pull request, for a stop that came during the merge."""
    if not release.pull:
        return False
    _, pull = gh_json("pr", "view", release.pull, "--repo", LEM_REPO, "--json", "state")
    return isinstance(pull, dict) and pull.get("state") == "MERGED"


def published(release: Release, steps: tuple[Step, ...], taken: list[str]) -> int:
    """The steps after the merge; at a red, what is owed, and 1."""
    before = len(taken)
    try:
        ran_steps(steps, release, taken)
    except Red as red:
        for each in STOPS:
            signal.signal(each, signal.SIG_IGN)
        shown(red, f"Lem {release.number} is merged in #{release.pull}; ")
        for line in owed(release, steps[len(taken) - before :]):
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
    """After a red after the merge: each step that did not run with what the owner does, and
    the tag's version against the one the tap's formula says. Before the tag is on origin,
    one line: the proof's, or the next run that takes the release up."""
    if left[0] is PROOF or any(step.name == "the tag" for step in left):
        return [f"  {said_owed(left[0], release)}"]
    lines = [
        "the release is on main; the owner finishes it, with each step that did not run:",
        *(f"  {step.name}: {said_owed(step, release)}" for step in left),
        f"  {LOOK}",
        (
            f"the tag {release.tag} says {release.number}; the tap's formula says "
            f"{release.tap_says}"
        ),
    ]
    if release.noted:
        lines.append(f"the changelog stays in {release.notes}")
    return lines


def said_owed(step: Step, release: Release) -> str:
    """What the owner does in place of STEP, or the next run when the step is before the tag."""
    if step.owed:
        return step.owed(release)
    return (
        "git switch main, git pull --ff-only origin main, then run the script again: it "
        f"finds #{release.pull} merged with no tag {release.tag} and takes the release up "
        "from there"
    )


if __name__ == "__main__":
    sys.exit(main())
