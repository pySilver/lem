"""The levels of Lem's tests (the design's part 8), and what each one runs.

A level is a folder of `tests/`, but `gates`, whose cases are `tests/gates.py`, `full`, gates
and every level whose folder exists, one after the other, each in a child of its own with the
workers it takes alone, and `landing`, the one command of a landing: the six fast levels as
`full` runs them, and a slow level only when the task's diff against `origin/BASE` reaches that
level's ground (`JOURNEYS`, and the browser level's three lists: of a diff that reaches only the
site or only the board, only that part's cases run). A landing stops at the first level that
fails, and its last line names each level that did not run; a full run runs every level. The
entry gives pytest only what this module chose, and adds up the levels of a full run or a landing
with what this module reads of each child's end.

A landing's last line also names, as a note that fails nothing, each text for agents that the
task changes and that is over its soft word limit in `tests/unit/texts/word_limits.toml`, and
the sum of the texts when it is over the table's `total` and the task changes a text for
agents; of a diff the landing cannot read, every text over its soft word limit and the sum over
`total` (`soft_named`, `soft_note`). The entry reads the counts through tests/words.py and
passes them here as data, so this module never imports that file.
"""

import fcntl
import json
import os
import subprocess
import sys
import tomllib
from contextlib import AbstractContextManager, contextmanager, nullcontext
from dataclasses import dataclass, replace
from fnmatch import fnmatchcase
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.git_cli_shell import own

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence

    from words import Band

# The levels with a folder of their own, in the order a full run takes them.
FOLDERS = ("unit", "model", "histories", "contract", "journeys", "hooks", "browser")
# A level's other folders: the ledger's check is a unit case of its own folder.
BESIDE = (("unit", ("ledger",)),)
LEVELS = ("gates", *FOLDERS, "full", "landing")
# A landing runs the fast levels, in this order, and then each slow level its diff reaches, up to
# the first level that fails.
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
# The ground of the journeys level: the paths whose change adds it to a landing.
JOURNEYS = ("tests/journeys/",)
# The ground of the browser level, in two parts and what both read; a path that ends in `/` is a
# folder, any other a file. The site's pages of `docs/` are the site's ground too, but those
# `exclude_docs` of zensical.toml keeps off the site (`Site`). The records, the store and the use
# cases a browser case imports for its data are no page, script or style, and a change of the app
# reaches journeys and browser in the full run before a release
# (docs/plans/2026-11-29-landing-check-in-two-tiers.md). A new folder a browser case opens, and a
# new link of the site into the board's folders, join these lists by hand: a unit case of
# tests/unit/core/test_landing_level.py fails until the link does.
BROWSER = "tests/browser/"
# The case files of the browser level's two parts, by their names in its folder: a site case is
# `test_site_*.py`, a board case any other `test_*.py`. Every other file of the folder but the
# site's server (conftest.py, chromium.py, board_ui.py, server.py, a case file pytest collects by
# another name, a file below a folder of it) is read by both, or may be: its change runs the whole
# level.
SITE_CASES = "test_site_*.py"
BOARD_CASES = "test_*.py"
SITE_GROUND = (
    # The site's server for the tests, and its build, which the workflow's step "Build the
    # site" gives.
    "tests/browser/site_server.py",
    "tests/unit/guides/built.py",
    # The site but its pages of docs/.
    "landing/",
    "overrides/",
    "zensical.toml",
    "assets/",
    ".github/workflows/pages.yml",
)
BOARD_GROUND = (
    # The files the board's cases read from elsewhere: the board kit's page script
    # (test_board_kit.py), the harness's steps of a screenshot (test_board_acts_screenshot.py)
    # and the stand-in agterm (test_remote_jump.py).
    "tests/unit/board/pages/browser.js",
    "skills/lem/harness/claude-code/take-screenshot.md",
    "tests/contract/agterm_standin.py",
    # The board's pages, scripts and styles, the hand-over page beside them (test_type.py,
    # test_room.py), and the joined computers' routes and rows (test_joined_switcher.py,
    # test_remote_jump.py).
    "skills/lem/assets/",
    "tools/board-kit/",
    "src/lem/board/",
    "src/lem/addons/peers/",
)
BOTH_GROUND = (
    # A file of the board's folders that the site links from docs/assets/ joins this list: the
    # unit case of tests/unit/core/test_landing_level.py fails until it does. The site links none.
    # The Python dependencies: Playwright runs the cases, Zensical builds the site.
    "uv.lock",
    "pyproject.toml",
)
# The parts of the browser level a path brings in. A landing whose diff brings in one part only
# runs that part's cases; one that brings in both, or a file of `BOTH_GROUND`, runs the whole level.
SITE = "site"
BOARD = "board"
BOTH = "both"
OTHER = {SITE: BOARD, BOARD: SITE}
# How many of the files that brought in a slow level its last line names before "and N more".
NAMED = 3
# The folders of the texts for agents, as `FOLDERS` of tests/words.py names them: a `.md` file
# below one of them is a text whose words the soft word limit counts. The entry imports words.py
# only for the note of the soft word limit, so this module names them again, and a unit case of
# tests/unit/core/test_landing_level.py fails when the two differ.
AGENT_TEXTS = ("skills/lem", "agents")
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
# The key of the counts' file that lists the name of each failed case, as conftest's `Lines`
# prints it (`unit.core.test_store.test_x`), so that a landing's last line names each one.
FAILED_CASES = "failed_cases"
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
    when it has a result, why it has none, whether it left a trip of the fence that no case
    took, and the name of each case that failed."""

    name: str
    code: int
    counts: dict[str, int] | None = None
    why: str = ""
    untaken: bool = False
    cases: tuple[str, ...] = ()

    @property
    def failed(self) -> bool:
        """Whether the level fails the full run or the landing."""
        if self.counts is None or self.code or self.untaken:
            return True
        return any(self.counts[key] for key in ("failed", "uncollected", "problems"))


def ended_of(name: str, root: Path, returncode: int) -> Ended:
    """The end of a level's child in `root`. It has a result only when the child exited, left
    the completed mark and left counts that read, the list of its failed cases among them; a
    case that calls `os._exit`, a child a signal killed and a file that is missing or does not
    read leave a level with no result."""
    if returncode < 0:
        return Ended(name, 128 - returncode, why=f"ended by signal {-returncode}")
    if not (root / COMPLETED).is_file():
        return Ended(name, returncode, why=NO_MARK)
    try:
        read = json.loads((root / COUNTS).read_text())
        counts = {key: int(read[key]) for key in COUNTED}
        cases = names_of(read[FAILED_CASES])
    except OSError, ValueError, KeyError, TypeError:
        return Ended(name, returncode, why="no counts")
    return Ended(name, returncode, counts, cases=cases)


def names_of(listed: object) -> tuple[str, ...]:
    """The failed cases' names of a counts' file: a list of strings, or TypeError."""
    if not isinstance(listed, list) or not all(isinstance(one, str) for one in listed):
        raise TypeError(f"{FAILED_CASES} is no list of names: {listed!r}")
    return tuple(listed)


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
    """The levels a landing chooses to run, up to the first that fails: the fast ones, then each
    slow level with the files that brought it in; or every level, with why. `part` is the one
    part of the browser level that runs, `SITE` or `BOARD`, when the diff brought in only that
    one; empty when the whole level runs or none of it."""

    base: str
    reached: tuple[tuple[str, tuple[str, ...]], ...] = ()
    every: str = ""
    part: str = ""

    @property
    def names(self) -> tuple[str, ...]:
        """The levels that run, in their order."""
        return (*FAST, *(name for name, _ in self.reached))

    @property
    def left(self) -> tuple[str, ...]:
        """The slow levels the diff did not reach, then the part of the browser level it did not
        reach when only one part runs."""
        ran = {name for name, _ in self.reached}
        missed = tuple(name for name in SLOW if name not in ran)
        if self.part:
            return (*missed, part_name(OTHER[self.part]))
        return missed


def part_name(part: str) -> str:
    """How the last line of a landing names one part of the browser level."""
    return f"browser {part} cases"


def chosen(diff: Diff, site: Site) -> Choice:
    """The levels a landing runs for `diff`: every level when it could not read the diff or the
    diff changes the test entry, else each slow level whose ground it touches, and of the browser
    level the one part it brings in, or the whole level when it brings in both parts or a file
    that both read."""
    if diff.paths is None:
        return Choice(diff.base, tuple((name, ()) for name in SLOW), diff.why)
    entry = touching(diff.paths, ENTRY)
    if entry:
        why = f"the diff changes the test entry ({files_text(entry)})"
        return Choice(diff.base, tuple((name, ()) for name in SLOW), why)
    parts = {path: part_of(path, site) for path in diff.paths}
    browser = tuple(sorted(path for path, part in parts.items() if part))
    grounds = (("journeys", touching(diff.paths, JOURNEYS)), ("browser", browser))
    brought = {part for part in parts.values() if part}
    one = brought.pop() if len(brought) == 1 else BOTH
    return Choice(
        diff.base,
        tuple((name, by) for name, by in grounds if by),
        part="" if one == BOTH else one,
    )


def part_of(path: str, site: Site) -> str | None:
    """The part of the browser level that a change of `path` brings in: `BOTH` for a file both
    parts read, `SITE` for a page of the site or the site's ground, `BOARD` for the board's
    ground, a file of the browser level's folder by its name (`folder_part`), and None for a path
    no browser case opens."""
    if touching((path,), BOTH_GROUND):
        return BOTH
    if on_site(path, site) or touching((path,), SITE_GROUND):
        return SITE
    if touching((path,), BOARD_GROUND):
        return BOARD
    if path.startswith(BROWSER):
        return folder_part(path.removeprefix(BROWSER))
    return None


def folder_part(name: str) -> str:
    """The part a file of the browser level's folder brings in, by its path in that folder: a
    site case file the site, any other case file the board, and every other file both, a helper
    the site's cases read too and a file below a folder of it."""
    if "/" in name:
        return BOTH
    if fnmatchcase(name, SITE_CASES):
        return SITE
    if fnmatchcase(name, BOARD_CASES):
        return BOARD
    return BOTH


def browser_part(tests: Path, part: str) -> list[str] | None:
    """What pytest collects of the browser level in a landing: the site's case files for `SITE`;
    for `BOARD` the level's folder with each of them left out by pytest's own `--ignore`, so that
    pytest collects every other file its `python_files` takes; the folder for the whole level.
    None when the folder is gone, or when the site's part has no case file: pytest given nothing
    would collect every level."""
    folder = tests / "browser"
    if not folder.is_dir():
        return None
    cases = sorted(str(found) for found in folder.glob(SITE_CASES))
    if part == SITE:
        return cases or None
    if part == BOARD:
        return [str(folder), *(f"--ignore={case}" for case in cases)]
    return [str(folder)]


def unselected(tests: Path, name: str) -> str:
    """Why a level a landing chose has nothing for pytest to collect."""
    return "no case file of its part" if folders_of(tests, name) else "no folder"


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


def soft_named(band: Band, diff: Diff) -> Band:
    """What a landing's last line names of the soft band `band` (tests/words.py, `soft`): each
    text of it whose path is in the diff, and the sum when the diff holds a text for agents.
    When the landing could not read the diff, every text of the band and its sum: the line then
    says more, never less."""
    if diff.paths is None:
        return band
    changed = set(diff.paths)
    texts = {path: over for path, over in band.texts.items() if path in changed}
    touched = any(agent_text(path) for path in diff.paths)
    return replace(band, texts=texts, total=band.total if touched else None)


def agent_text(path: str) -> bool:
    """Whether `path` is a text for agents: a `.md` file below one of `AGENT_TEXTS`."""
    return path.endswith(".md") and any(
        path.startswith(f"{folder}/") for folder in AGENT_TEXTS
    )


def soft_note(over: Band | None) -> str:
    """The part of a landing's last line that names each text of `over` with its words, its
    soft limit and its ceiling, then the sum of all texts for agents with the total and its
    ceiling; empty when `over` names nothing or is None. It asks for no act: the unit level's
    word-count test fails a text only past its ceiling."""
    if over is None:
        return ""
    named = [
        f"{path} {one.words:,} of {one.limit:,}, ceiling {one.ceiling:,}"
        for path, one in over.texts.items()
    ]
    if over.total is not None:
        total = over.total
        named.append(
            f"all texts for agents {total.words:,} of {total.limit:,}, "
            f"ceiling {total.ceiling:,}"
        )
    return f"over the soft word limit: {'; '.join(named)}" if named else ""


def landing_line(
    ended: Sequence[Ended], choice: Choice, waited: float, over: Band | None = None
) -> str:
    """A landing's last line, each part only when it names something: the total of the levels
    that ran; the levels that ran, each with its own counts, the files that brought in each slow
    one and the part of the browser level when only one ran; each failed case by its name; each
    level with no result and why; each chosen level after the one that stopped the run, which did
    not run, a slow one with the files that brought it in (`ended` holds the levels in the order
    of `choice.names`, up to the first that failed); the slow levels and the part the diff did not reach; why every level was chosen,
    and whether it ran or the run stopped, or else the ref of the diff; the wait for the browser
    lock when there was one; and last the texts for agents of `over` (`soft_named`) over their
    soft word limit, with the sum over the total."""
    started = {one.name for one in ended}
    reached = dict(choice.reached)
    unrun = [
        f"{slow_name(name, choice.part)} ({files_text(reached[name])})"
        if reached.get(name)
        else slow_name(name, choice.part)
        for name in choice.names
        if name not in started
    ]
    parts = [total_line(ended), *level_parts(ended, choice)]
    if unrun:
        parts.append(f"did not run: {', '.join(unrun)}")
    if choice.left:
        parts.append(f"not reached: {', '.join(choice.left)}")
    if choice.every:
        parts.append(f"every level {'chosen' if unrun else 'ran'}: {choice.every}")
    elif choice.base:
        parts.append(f"against {choice.base}")
    if waited >= WAIT_SECONDS:
        parts.append(f"waited {round(waited)} s for the browser lock")
    note = soft_note(over)
    if note:
        parts.append(note)
    return "; ".join(parts)


def level_parts(ended: Sequence[Ended], choice: Choice) -> list[str]:
    """The parts of a landing's last line that name the levels that started: "ran" with each
    level that has a result, its counts and the files that brought it in; "failed" with each
    failed case, by the name its result line gives, which starts with its level's folder, and
    with the level after it when that folder is another (`BESIDE`); "no result" with each level
    that has none and why."""
    reached = dict(choice.reached)
    ran = []
    for one, counts in results(ended):
        by = reached.get(one.name)
        brought = f", reached by {files_text(by)}" if by else ""
        ran.append(f"{slow_name(one.name, choice.part)} ({counted(counts)}{brought})")
    failed = [
        case if case.startswith(f"{one.name}.") else f"{case} ({one.name})"
        for one in ended
        for case in one.cases
    ]
    missing = [
        f"{slow_name(one.name, choice.part)} ({one.why})"
        for one in ended
        if one.counts is None
    ]
    named = (("ran ", ran), ("failed: ", failed), ("no result: ", missing))
    return [f"{label}{', '.join(items)}" for label, items in named if items]


def slow_name(name: str, part: str) -> str:
    """How the last line names a slow level that ran: the browser level by its part when only
    one ran."""
    return part_name(part) if name == "browser" and part else name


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
