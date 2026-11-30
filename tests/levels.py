"""The levels of Lem's tests (the design's part 8), and what each one runs.

A level is a folder of `tests/`, but `gates`, whose cases are `tests/gates.py`, `full`, gates
and every level whose folder exists, one after the other, each in a child of its own with the
workers it takes alone, and `landing`, the one command of a landing: the six fast levels as
`full` runs them, and a slow level only when the task's diff against `origin/BASE` reaches that
level's ground (`GROUND`). The entry gives pytest only what this module chose, and adds up the
levels of a full run or a landing with what this module reads of each child's end.
"""

import fcntl
import json
import os
import subprocess
import sys
import tomllib
from contextlib import AbstractContextManager, contextmanager, nullcontext
from dataclasses import dataclass
from fnmatch import fnmatchcase
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.git_cli_shell import own

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence

# The levels with a folder of their own, in the order a full run takes them.
FOLDERS = ("unit", "model", "histories", "contract", "journeys", "hooks", "browser")
# A level's other folders: the ledger's check is a unit case of its own folder.
BESIDE = (("unit", ("ledger",)),)
LEVELS = ("gates", *FOLDERS, "full", "landing")
# A landing runs the fast levels always, in this order, and then each slow level its diff reaches.
FAST = ("gates", "unit", "model", "histories", "contract", "hooks")
SLOW = ("journeys", "browser")
# What every level's cases take: the entry, its conftest, the fakes and the fixtures. A diff that
# changes one of them runs every level. A path that ends in `/` is a folder, any other a file.
ENTRY = (
    "tests/__main__.py",
    "tests/levels.py",
    "tests/conftest.py",
    "tests/fakes/",
    "tests/fixtures/",
)
# The ground of each slow level: the paths whose change adds it to a landing. The site's pages of
# `docs/` are browser ground too, but those `exclude_docs` of zensical.toml keeps off the site
# (`Site`). The records, the store and the use cases a browser case imports for its data are no
# page, script or style, and a change of the app reaches journeys and browser in the full run
# before a release (docs/plans/2026-11-29-landing-check-in-two-tiers.md). A new folder a browser
# case opens joins this list by hand.
GROUND = (
    ("journeys", ("tests/journeys/",)),
    (
        "browser",
        (
            # The cases, and the files they read from elsewhere: the board kit's page script
            # (test_board_kit.py), the site's build (site_server.py), the harness's steps
            # of a screenshot (test_board_acts_screenshot.py) and the stand-in agterm
            # (test_remote_jump.py).
            "tests/browser/",
            "tests/unit/board/pages/browser.js",
            "tests/unit/guides/built.py",
            "skills/lem/harness/claude-code/take-screenshot.md",
            "tests/contract/agterm_standin.py",
            # The board's pages, scripts and styles, and the pages that render outside it: the
            # question page, its code and its own script, style and templates (test_type.py,
            # test_cards.py, test_room.py), and the joined computers' routes and rows
            # (test_joined_switcher.py, test_remote_jump.py).
            "skills/lem/assets/",
            "tools/board-kit/",
            "src/lem/board/",
            "src/lem/cli/ask/",
            "skills/lem-ask/runtime/",
            "skills/lem-ask/templates/",
            "src/lem/addons/peers/",
            # The site but its pages of docs/, and the workflow whose step "Build the site"
            # built.py runs.
            "landing/",
            "overrides/",
            "zensical.toml",
            "assets/",
            ".github/workflows/pages.yml",
            # The Python dependencies: Playwright runs the cases, Zensical builds the site.
            "uv.lock",
            "pyproject.toml",
        ),
    ),
)
# How many of the files that brought in a slow level its last line names before "and N more".
NAMED = 3
# A landing's wait for the browser lock shorter than this is no wait to name.
WAIT_SECONDS = 1
# Use four pytest-xdist workers for unit and journeys. On the owner's Mac (2026-11-25),
# 72 core unit cases took 19.1 s in one process and 9.5 s on four (load average 6 to 8).
# The journeys builder measured 1,155 s in one process (load average 9 to 20). The trial in
# the fast-journeys brief passed all 277 cases in 368 s on four. Use the tested count.
WORKERS = 4
# One full run at a time on a machine: two at once took the load average over 400 and slowed
# every time-bound check (the design's part 8). A fixed path, read before the entry sets TMPDIR.
FULL_LOCK = Path("/tmp/lem-full-run.lock")
# What a level's child leaves in its temporary root: the mark that pytest returned, which the
# entry's `run_pytest` writes, and the counts of its cases, which conftest's `Lines` writes.
COMPLETED = "completed"
COUNTS = "counts.json"
COUNTED = ("collected", "passed", "skipped", "failed", "uncollected", "problems")
# Why a level whose child exited has no result when pytest never returned.
NO_MARK = "no completed mark"
# The parts of a variable's name that say it holds a secret. A case that fails may print its
# whole environment into a check's output (a server journey's `env` fixture did, 2026-11-30), so
# no such variable of the caller's shell reaches a test. The tokens, keys and passwords of the
# tools in common use carry one in their names (GH_TOKEN, ANTHROPIC_API_KEY,
# AWS_SECRET_ACCESS_KEY); a secret under a name with none of them still passes.
SECRET_PARTS = frozenset(
    (
        "TOKEN",
        "TOKENS",
        "SECRET",
        "SECRETS",
        "KEY",
        "KEYS",
        "PASSWORD",
        "PASSWD",
        "CREDENTIAL",
        "CREDENTIALS",
        "AUTH",
    )
)


class WrongCall(Exception):
    """A selection the entry refuses, with the line that says why and what to run instead."""


def selection(tests: Path, level: str, paths: list[str]) -> list[str]:
    """What pytest collects for `level`: PATHS when the level takes them, each a file or folder
    inside the level's folder (a file may name a case after `::`), else the level's folder."""
    gates = str(tests / "gates.py")
    if level in {"gates", "full", "landing"}:
        if paths:
            raise WrongCall(
                f"--level {level} takes no paths: run it alone, or name a level "
                "with a folder (--level unit tests/unit/core)"
            )
        folders = [str(found) for name in FOLDERS for found in folders_of(tests, name)]
        return [gates] if level == "gates" else [gates, *folders]
    folders = folders_of(tests, level)
    if not folders:
        raise WrongCall(
            f"{tests / level} does not exist: the level {level} has no case yet"
        )
    return [inside(folders, path) for path in paths] or [
        str(found) for found in folders
    ]


def folders_of(tests: Path, level: str) -> list[Path]:
    """The folders of `level` that exist: its own, and those `BESIDE` gives it."""
    beside = next((names for name, names in BESIDE if name == level), ())
    named = (tests / name for name in (level, *beside))
    return [folder for folder in named if folder.is_dir()]


def inside(folders: list[Path], path: str) -> str:
    """`path` made absolute, when its file or folder is in one of `folders`."""
    where, *case = path.split("::")
    resolved = Path(where).resolve()
    shown = ", ".join(map(str, folders))
    if not resolved.exists():
        raise WrongCall(f"{resolved} does not exist: name a file or folder of {shown}")
    if not any(resolved.is_relative_to(folder) for folder in folders):
        raise WrongCall(
            f"{resolved} is not in {shown}: run it with the level of its folder"
        )
    return "::".join((str(resolved), *case))


@contextmanager
def full_run_lock(path: Path) -> Generator[None]:
    """Hold the machine's lock of a full run; wait, and say so, while another run holds it."""
    with path.open("a") as held:
        try:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(
                f"waits for the full run that holds {path}", file=sys.stderr, flush=True
            )
            fcntl.flock(held, fcntl.LOCK_EX)
        yield


def parallel(level: str, *, snapshots: bool) -> list[str]:
    """xdist's workers for unit and journeys. Inline-snapshot writes in one process."""
    if level not in {"unit", "journeys"} or snapshots:
        return []
    return ["-p", "xdist", "--numprocesses", str(WORKERS)]


def lock_of(level: str) -> AbstractContextManager[None]:
    """The full run's lock for `--level full`, and none for any other level."""
    return full_run_lock(FULL_LOCK) if level == "full" else nullcontext()


def secret_name(name: str) -> bool:
    """Whether a variable's name says it holds a secret: one of its parts between underscores,
    in any case, is one of `SECRET_PARTS`. `KEYBOARD_LAYOUT` has the part `KEYBOARD`, not
    `KEY`, and says none. The entry starts pytest's child without such a variable, and conftest's
    `isolate` removes one again for a run of pytest that no entry started."""
    return not SECRET_PARTS.isdisjoint(name.upper().split("_"))


def full_levels(tests: Path) -> list[tuple[str, list[str] | None]]:
    """The levels of a full run in their order, each with what pytest collects for it, or None
    for a level of `FOLDERS` with no folder, which a full run names and does not run."""
    return [
        ("gates", selection(tests, "gates", [])),
        *(
            (name, selection(tests, name, []) if folders_of(tests, name) else None)
            for name in FOLDERS
        ),
    ]


@dataclass(frozen=True)
class Ended:
    """How the child of one level of a full run or a landing ended: its exit status, its counts
    when it has a result, why it has none, and whether it left a trip of the fence that no case
    took."""

    name: str
    code: int
    counts: dict[str, int] | None = None
    why: str = ""
    untaken: bool = False

    @property
    def failed(self) -> bool:
        """Whether the level fails the full run or the landing."""
        if self.counts is None or self.code or self.untaken:
            return True
        return any(self.counts[key] for key in ("failed", "uncollected", "problems"))


def ended_of(name: str, root: Path, returncode: int) -> Ended:
    """The end of a level's child in `root`. It has a result only when the child exited, left
    the completed mark and left counts that read; a case that calls `os._exit`, a child a
    signal killed and a file that is missing or does not read leave a level with no result."""
    if returncode < 0:
        return Ended(name, 128 - returncode, why=f"ended by signal {-returncode}")
    if not (root / COMPLETED).is_file():
        return Ended(name, returncode, why=NO_MARK)
    try:
        read = json.loads((root / COUNTS).read_text())
        counts = {key: int(read[key]) for key in COUNTED}
    except OSError, ValueError, KeyError, TypeError:
        return Ended(name, returncode, why="no counts")
    return Ended(name, returncode, counts)


def counted(counts: Mapping[str, int]) -> str:
    """The four counts every level's line and the total give."""
    return (
        f"collected {counts['collected']}, passed {counts['passed']}, "
        f"skipped {counts['skipped']}, failed {counts['failed']}"
    )


def level_line(ended: Ended) -> str:
    """The line a full run or a landing prints after a level."""
    if ended.counts is None:
        return f"level {ended.name}: no result (exit {ended.code}), {ended.why}"
    line = f"level {ended.name}: {counted(ended.counts)}"
    uncollected = ended.counts["uncollected"]
    return f"{line}, not collected {uncollected}" if uncollected else line


def results(ended: Sequence[Ended]) -> list[tuple[Ended, dict[str, int]]]:
    """The levels that have a result, each with its counts."""
    return [(one, one.counts) for one in ended if one.counts is not None]


def total_line(ended: Sequence[Ended]) -> str:
    """A full run's last line: the counts of the levels with a result added up, each level
    with a failed case or a file that did not collect named after its count, then the levels
    that failed for another problem, and those with no result."""
    counts = results(ended)

    def named(key: str) -> str:
        return ", ".join(f"{one.name} {own[key]}" for one, own in counts if own[key])

    sums = {key: sum(own[key] for _, own in counts) for key in COUNTED}
    parts = [f"total: {counted(sums)}"]
    if sums["failed"]:
        parts[0] = f"{parts[0]} ({named('failed')})"
    if sums["uncollected"]:
        parts.append(f"not collected {sums['uncollected']} ({named('uncollected')})")
    troubled = [
        one.name
        for one, own in counts
        if one.failed and not (own["failed"] or own["uncollected"])
    ]
    if troubled:
        parts.append(f"problems in {', '.join(troubled)}")
    missing = [one.name for one in ended if one.counts is None]
    if missing:
        parts.append(f"no result {len(missing)} ({', '.join(missing)})")
    return ", ".join(parts)


class Unread(Exception):
    """Why the landing cannot read the task's diff, with what repairs that."""


@dataclass(frozen=True)
class Diff:
    """The task's diff as a landing reads it: the ref it diffed against, and the paths it
    changed, or None with why it could not read them."""

    base: str = ""
    paths: tuple[str, ...] | None = None
    why: str = ""


@dataclass(frozen=True)
class Site:
    """The site's pages of the docs: the docs' folder, and the patterns of `exclude_docs` that
    keep a file of it off the site."""

    docs: str = "docs"
    off: tuple[str, ...] = ()


@dataclass(frozen=True)
class Choice:
    """The levels a landing runs: the fast ones, then each slow level with the files that brought
    it in; or every level, with why."""

    base: str
    reached: tuple[tuple[str, tuple[str, ...]], ...] = ()
    every: str = ""

    @property
    def names(self) -> tuple[str, ...]:
        """The levels that run, in their order."""
        return (*FAST, *(name for name, _ in self.reached))

    @property
    def left(self) -> tuple[str, ...]:
        """The slow levels the diff did not reach."""
        ran = {name for name, _ in self.reached}
        return tuple(name for name in SLOW if name not in ran)


def chosen(diff: Diff, site: Site) -> Choice:
    """The levels a landing runs for `diff`: every level when it could not read the diff or the
    diff changes the test entry, else each slow level whose ground it touches."""
    if diff.paths is None:
        return Choice(diff.base, tuple((name, ()) for name in SLOW), diff.why)
    entry = touching(diff.paths, ENTRY)
    if entry:
        why = f"the diff changes the test entry ({files_text(entry)})"
        return Choice(diff.base, tuple((name, ()) for name in SLOW), why)
    pages = tuple(path for path in diff.paths if on_site(path, site))
    grounds = (
        (
            name,
            tuple(sorted({*touching(diff.paths, ground), *pages}))
            if name == "browser"
            else touching(diff.paths, ground),
        )
        for name, ground in GROUND
    )
    return Choice(diff.base, tuple((name, by) for name, by in grounds if by))


def touching(paths: Sequence[str], ground: Sequence[str]) -> tuple[str, ...]:
    """The paths that are one of `ground`'s files or inside one of its folders."""
    return tuple(
        path
        for path in paths
        if any(
            path.startswith(place) if place.endswith("/") else path == place
            for place in ground
        )
    )


def on_site(path: str, site: Site) -> bool:
    """Whether `path` is a page of the docs that the site builds: in the docs' folder, and kept
    off by none of `exclude_docs`, read as git reads an ignore file: a pattern that starts with
    or holds a `/` matches from the docs' folder, another at any depth, and one that ends in `/`
    matches a folder only."""
    inside = path.removeprefix(f"{site.docs}/")
    if inside == path:
        return False
    parts = inside.split("/")
    return not any(kept_off(parts, pattern) for pattern in site.off)


def kept_off(parts: list[str], pattern: str) -> bool:
    """Whether the pattern of an ignore file keeps the file of `parts` off: its parts match, one
    glob for each part, the folders that lead to the file, or the file itself when the pattern
    names no folder (`**` is not read)."""
    folder = pattern.endswith("/")
    globs = pattern.strip("/").split("/")
    anchored = pattern.startswith("/") or len(globs) > 1
    last = len(parts) - int(folder)
    starts = (0,) if anchored else range(last)
    return any(
        start + len(globs) <= last
        and all(map(fnmatchcase, parts[start : start + len(globs)], globs, strict=True))
        for start in starts
    )


def files_text(paths: Sequence[str]) -> str:
    """Up to `NAMED` of `paths`, then how many more."""
    shown = ", ".join(paths[:NAMED])
    more = len(paths) - NAMED
    return f"{shown} and {more} more" if more > 0 else shown


def landing_line(ended: Sequence[Ended], choice: Choice, waited: float) -> str:
    """A landing's last line: the total of the levels that ran, the levels that ran with the
    files that brought in each slow one, the slow levels it did not reach, why every level ran
    when it did, the ref of the diff, and the wait for the browser lock when there was one."""
    ran = [
        *FAST,
        *(
            f"{name} (reached by {files_text(by)})" if by else name
            for name, by in choice.reached
        ),
    ]
    parts = [total_line(ended), f"ran {', '.join(ran)}"]
    if choice.left:
        parts.append(f"not reached: {', '.join(choice.left)}")
    if choice.every:
        parts.append(f"every level ran: {choice.every}")
    elif choice.base:
        parts.append(f"against {choice.base}")
    if waited >= WAIT_SECONDS:
        parts.append(f"waited {round(waited)} s for the browser lock")
    return "; ".join(parts)


def git_line(root: Path, *args: str) -> str:
    """What `git -C root ARGS` prints, stripped; Unread with git's own line when it fails. Git
    runs without the variables that would aim it at another repository than `root`, as the
    app's own git calls do."""
    try:
        ran = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
            env=own(os.environ),
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unread(f"git {args[0]}: {error}") from error
    if ran.returncode:
        said = (ran.stderr.strip().splitlines() or [f"exit {ran.returncode}"])[-1]
        raise Unread(f"git {args[0]}: {said}")
    return ran.stdout.strip()


def main_checkout(root: Path) -> Path | None:
    """The main checkout of the repository `root` is in, from a worktree of it too: the folder
    above git's common folder; None when git names none."""
    try:
        common = git_line(
            root, "rev-parse", "--path-format=absolute", "--git-common-dir"
        )
    except Unread:
        return None
    return Path(common).parent


def base_of(checkout: Path) -> str:
    """`branch.base` of the main checkout's settings, never a worktree's: a branch that set its
    own base to its own name would diff against itself and run no slow level."""
    settings = checkout / ".lem" / "settings.toml"
    try:
        base = tomllib.loads(settings.read_text(encoding="utf-8"))["branch"]["base"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Unread(
            f"it could not read branch.base of {settings} ({type(error).__name__}: "
            f"{error}), and a [branch] base in that file repairs that"
        ) from error
    if not isinstance(base, str) or not base:
        raise Unread(
            f"branch.base of {settings} names no branch, and a [branch] base in that file "
            "repairs that"
        )
    return base


def diff_of(root: Path) -> Diff:
    """The files the task's commits change, as `git diff --name-only --no-renames` gives them
    between the fork from `origin/BASE` and HEAD: a moved file counts at both of its paths."""
    checkout = main_checkout(root)
    if checkout is None:
        return Diff(
            why=f"it could not read the base, since git finds no repository at {root}"
        )
    try:
        ref = f"origin/{base_of(checkout)}"
    except Unread as unread:
        return Diff(why=str(unread))
    try:
        fork = git_line(root, "merge-base", ref, "HEAD")
        names = git_line(
            root, "diff", "--name-only", "--no-renames", "-z", fork, "HEAD"
        )
    except Unread as unread:
        why = f"it could not read the base {ref} ({unread}), and git fetch origin repairs that"
        return Diff(ref, None, why)
    # `-z` gives each path as it is, with no quotes around a name git would quote.
    return Diff(ref, tuple(name for name in names.split("\0") if name))


def site_of(root: Path) -> Site:
    """The docs' folder and `exclude_docs` of the checkout's zensical.toml. With no file that
    reads, every file of `docs/` is a page: the safe side runs browser more often."""
    try:
        project = tomllib.loads((root / "zensical.toml").read_text(encoding="utf-8"))[
            "project"
        ]
        docs = str(project.get("docs_dir", "docs")).strip("/")
        lines = str(project.get("exclude_docs", "")).splitlines()
    except OSError, ValueError, KeyError, AttributeError:
        return Site()
    patterns = tuple(
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    )
    # A pattern that puts a file back on the site is not read here: keep every page.
    if any(pattern.startswith("!") for pattern in patterns):
        return Site(docs)
    return Site(docs, patterns)
