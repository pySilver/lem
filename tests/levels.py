"""The levels of Lem's tests (the design's part 8), and what each one runs.

A level is a folder of `tests/`, but `gates`, whose cases are `tests/gates.py`, `full`, gates
and every level of `FOLDERS` whose folder exists, one after the other, each in a child of its
own with the workers it takes alone, and `landing`, the one command of a landing: the six fast
levels as `full` runs them, then the task's own case files of journeys and browser, those its
diff against `origin/BASE` changes or adds (`chosen`), and no whole slow level: journeys and
browser run whole in the full level, each night on `main` and before a release. A landing stops
at the first level that fails, and its last line names each level that did not run and says
that journeys and browser run at night; a full run runs every level of `FOLDERS`. `release` has
a folder and is no level of either: step 2 of "A release" in AGENTS.md runs it after the version
changes. With no paths it runs its own checks first, then the six fast levels as a landing runs
them, up to the first level that fails or has no result (`RELEASE_RUN`), and its last line
names what ran, each failed case and each level that did not run (`release_line`); with paths it
runs only those files of its folder. The entry gives pytest only what this module chose, and adds
up the levels of a full run, a landing or a release with what this module reads of each child's
end.

A landing's last line also names, as a note that fails nothing, each sentence over 25 words of
a guide or `README.md` that the task changes, and of a diff the landing cannot read every such
sentence (`sentences_named`, `sentence_note`): the owner's ruling of 25 words in a description,
which fails no run. The entry finds them through tests/sentences.py and passes them here as data.

Last, as a note too, it names each text for agents that the task changes and that is over its
soft word limit in `tests/unit/texts/word_limits.toml`, and the sum of the texts when it is over
the table's `total` and the task changes a text for agents; then each guide page that the task
changes and that is over its soft line in the table's `[guides]`, and the guides' sum, as
`all guides W of T, ceiling C`, when it is over their `total` and the task changes a guide page.
Of a diff the landing cannot read, it names every text and page over its line and each sum over
its total (`soft_named`, `soft_note`). The entry reads the counts through tests/words.py and
passes them here as data, as it passes the sentences, so this module never imports that file.

Each level's line gives the seconds its child took against the level's budget in `BUDGETS`, and
says `over its budget` when it took longer; the last line of a full run, a landing or a release
names each level over its budget. A level over its budget is a warning: it changes no exit
status and no `failed`. A landing's slow levels run only the task's case files, against the same
budget.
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
    from collections.abc import Collection, Generator, Mapping, Sequence

    from sentences import Long
    from words import Band

# The levels with a folder of their own that a full run takes, in its order.
FOLDERS = ("unit", "model", "histories", "contract", "journeys", "hooks", "browser")
# A level's other folders: the ledger's check is a unit case of its own folder.
BESIDE = (("unit", ("ledger",)),)
# The level of the checks that hold only after a release's version changed and `uv sync --locked`
# installed it, and of the build of the release's two archives, which step 2 of "A release" in
# AGENTS.md runs. With no paths it runs those checks, then the six fast levels of `FAST`, so that
# a case the version edit breaks fails before the release's commit, tag and push
# (`RELEASE_RUN`). It has a folder, but `FOLDERS` does not name it, so neither a full run nor a
# landing runs it: on a task's branch, and on `main` before the release's commit, the installed
# package may still say the release before.
RELEASE = "release"
LEVELS = ("gates", *FOLDERS, RELEASE, "full", "landing")
# A landing runs the fast levels, in this order, then the task's own case files of each slow
# level, up to the first level that fails. A whole slow level runs only in the full level, each
# night on `main` and before a release (the owner's answer of 2026-12-08). Of 236 check runs of
# Lem's tasks since 2026-12-01, 78% ran browser and 37% journeys, with medians of 6.7 minutes for
# the fast levels alone, 11.3 with browser and 26.1 with both (counted 2026-12-08).
FAST = ("gates", "unit", "model", "histories", "contract", "hooks")
SLOW = ("journeys", "browser")
# What the release level runs with no paths, in this order, up to the first level that fails: its
# own checks first, since a red one means the version edit itself is wrong, then the fast levels.
RELEASE_RUN = (RELEASE, *FAST)
# The budget in seconds of each level a full run takes (`gates` and the levels of `FOLDERS`): the
# level's time in one timed full run of this suite times 1.5, rounded up to the next 10 s. The run
# was at commit 9829549cb on 2026-12-11, with a one-minute load of 15.2 at its start. The factor
# 1.5 is a guess. A level this table does not name, the release level among them, says `no budget`.
BUDGETS: tuple[tuple[str, int], ...] = (
    ("gates", 50),
    ("unit", 150),
    ("model", 40),
    ("histories", 10),
    ("contract", 40),
    ("journeys", 420),
    ("hooks", 20),
    ("browser", 120),
)
# A case file of a slow level, as `python_files` of pyproject.toml gives pytest it: a file of the
# level's folder, or below a folder of it, whose name matches. A unit case of
# tests/unit/core/test_landing_own_cases.py fails when the two differ.
CASE_FILES = "test*.py"
# What a landing's last line always says of the slow levels.
AT_NIGHT = "journeys and browser run each night and before a release"
# The folders of the texts for agents, as `FOLDERS` of tests/words.py names them: a `.md` file
# below one of them is a text whose words the soft word limit counts. The entry imports words.py
# only for the note of the soft word limit, so this module names them again.
AGENT_TEXTS = ("skills/lem", "agents")
# A landing's wait for the browser lock shorter than this is no wait to name.
WAIT_SECONDS = 1
# Use four pytest-xdist workers for unit, model and journeys. On the owner's Mac (2026-11-25),
# 72 core unit cases took 19.1 s in one process and 9.5 s on four (load average 6 to 8).
# The journeys builder measured 1,155 s in one process (load average 9 to 20). The trial in
# the fast-journeys brief passed all 277 cases in 368 s on four. Use the tested count.
# On 2026-12-10, all 59 model cases passed in 58.432, 57.316 and 61.368 s in one process
# (one-minute loads 11.06, 11.51 and 11.51). On four workers they passed in 16.072, 17.402,
# 15.736, 15.964 and 17.556 s (loads 9.87, 9.54, 19.99, 17.31 and 15.39).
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
    """xdist's workers for unit, model and journeys. Inline-snapshot writes in one process."""
    if level not in {"unit", "model", "journeys"} or snapshots:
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
    """How the child of one level of a full run, a landing or a release ended: its exit status,
    its counts when it has a result, why it has none, whether it left a trip of the fence that no
    case took, the name of each case that failed, and the seconds the child took."""

    name: str
    code: int
    counts: dict[str, int] | None = None
    why: str = ""
    untaken: bool = False
    cases: tuple[str, ...] = ()
    seconds: float = 0.0

    @property
    def failed(self) -> bool:
        """Whether the level fails the full run, the landing or the release. Its time never
        does."""
        if self.counts is None or self.code or self.untaken:
            return True
        return any(self.counts[key] for key in ("failed", "uncollected", "problems"))

    @property
    def budget(self) -> int | None:
        """The level's budget in seconds (`BUDGETS`), or None when the table names none."""
        return dict(BUDGETS).get(self.name)

    @property
    def over(self) -> bool:
        """Whether the level took longer than its budget: a warning, which fails nothing."""
        return self.budget is not None and self.seconds > self.budget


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


def timed(ended: Ended) -> str:
    """The level's time against its budget, as `in 41 s, budget 60 s`, with `over its budget`
    after it when the time is over, or `in 41 s, no budget`."""
    took = f"in {round(ended.seconds)} s"
    if ended.budget is None:
        return f"{took}, no budget"
    over = ", over its budget" if ended.over else ""
    return f"{took}, budget {ended.budget} s{over}"


def level_line(ended: Ended) -> str:
    """The line a full run, a landing or a release prints after a level, which ends with its
    time."""
    if ended.counts is None:
        line = f"level {ended.name}: no result (exit {ended.code}), {ended.why}"
        return f"{line}, {timed(ended)}"
    line = f"level {ended.name}: {counted(ended.counts)}"
    uncollected = ended.counts["uncollected"]
    if uncollected:
        line = f"{line}, not collected {uncollected}"
    return f"{line}, {timed(ended)}"


def time_line(ended: Ended) -> str:
    """The line a run of one level prints after its child's `total:` line."""
    return f"level {ended.name}: {timed(ended)}"


def results(ended: Sequence[Ended]) -> list[tuple[Ended, dict[str, int]]]:
    """The levels that have a result, each with its counts."""
    return [(one, one.counts) for one in ended if one.counts is not None]


def total_line(ended: Sequence[Ended]) -> str:
    """A full run's last line: the counts of the levels with a result added up, each level
    with a failed case or a file that did not collect named after its count, then the levels
    that failed for another problem, those with no result, and those over their budget, each
    with its time and its budget."""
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
    over = [
        f"{one.name} {round(one.seconds)} s of {one.budget} s"
        for one in ended
        if one.over
    ]
    if over:
        parts.append(f"over budget {len(over)} ({', '.join(over)})")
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
class Choice:
    """What a landing runs, up to the first level that fails: the fast levels, then each slow
    level with the task's own case files of it, against the ref `base`; or, when it could not read
    the diff, the fast levels only, with why (`unread`)."""

    base: str
    files: tuple[tuple[str, tuple[str, ...]], ...] = ()
    unread: str = ""

    @property
    def names(self) -> tuple[str, ...]:
        """The selected levels, in the order a landing starts them."""
        return (*FAST, *(name for name, _ in self.files))


def chosen(diff: Diff, root: Path) -> Choice:
    """What a landing runs for `diff`: the fast levels, and of each slow level the case files the
    diff changes or adds that are there in `root`, the checkout at the task's HEAD; no slow case
    file when it could not read the diff, whose why names what repairs that."""
    if diff.paths is None:
        return Choice(diff.base, unread=diff.why)
    found = ((name, case_files(diff.paths, name, root)) for name in SLOW)
    return Choice(diff.base, tuple((name, files) for name, files in found if files))


def case_files(paths: Sequence[str], level: str, root: Path) -> tuple[str, ...]:
    """The paths that are a case file of `level` (`CASE_FILES`, in its folder of `tests/` or
    below a folder of it) and a file in `root`: a case file the task removed is none."""
    folder = f"tests/{level}/"
    return tuple(
        sorted(
            path
            for path in paths
            if path.startswith(folder)
            and fnmatchcase(path.rpartition("/")[2], CASE_FILES)
            and (root / path).is_file()
        )
    )


def soft_named(band: Band, diff: Diff, pages: Collection[str] | None = None) -> Band:
    """What a landing's last line names of the soft band `band` (tests/words.py, `soft`): each
    text of it whose path is in the diff, and the sum when the diff holds a text of its kind: one
    of `pages`, the guide pages, or with no `pages` a text for agents (`agent_text`). When the
    landing could not read the diff, every text of the band and its sum: the line then says more,
    never less."""
    if diff.paths is None:
        return band
    changed = set(diff.paths)
    texts = {path: over for path, over in band.texts.items() if path in changed}
    if pages is None:
        touched = any(agent_text(path) for path in changed)
    else:
        touched = not changed.isdisjoint(pages)
    return replace(band, texts=texts, total=band.total if touched else None)


def agent_text(path: str) -> bool:
    """Whether `path` is a text for agents: a `.md` file below one of `AGENT_TEXTS`."""
    return path.endswith(".md") and any(
        path.startswith(f"{folder}/") for folder in AGENT_TEXTS
    )


def soft_note(over: Sequence[Band]) -> str:
    """The part of a landing's last line that names, band by band in the order of `over` (the
    texts for agents, then the guides), each text with its words, its soft limit and its ceiling,
    then the band's sum by its name with the total and its ceiling; empty when no band names
    anything. It asks for no act: the unit level's word-count test fails a text only past its
    ceiling."""
    named = []
    for band in over:
        named.extend(
            f"{path} {one.words:,} of {one.limit:,}, ceiling {one.ceiling:,}"
            for path, one in band.texts.items()
        )
        if band.total is not None:
            total = band.total
            named.append(
                f"{band.name} {total.words:,} of {total.limit:,}, ceiling {total.ceiling:,}"
            )
    return f"over the soft word limit: {'; '.join(named)}" if named else ""


def sentences_named(found: Sequence[Long], diff: Diff) -> tuple[Long, ...]:
    """What a landing's last line names of the long sentences `found` (tests/sentences.py,
    `long_sentences`): each one of a file whose path is in the diff; every one when the landing
    could not read the diff, so that the line then says more, never less."""
    if diff.paths is None:
        return tuple(found)
    changed = set(diff.paths)
    return tuple(one for one in found if one.path in changed)


def sentence_note(found: Sequence[Long]) -> str:
    """The part of a landing's last line that names each sentence of `found` apart, as `FILE: N
    words, "FIRST FIVE WORDS ..."`; empty when `found` names none. It asks for no act and fails
    nothing: the owner's ruling of 25 words in a description is a note of the landing."""
    named = [f'{one.path}: {one.words} words, "{one.first} ..."' for one in found]
    return f"over the 25-word rule: {'; '.join(named)}" if named else ""


def landing_line(
    ended: Sequence[Ended],
    choice: Choice,
    waited: float,
    over: Sequence[Band] = (),
    long: Sequence[Long] = (),
) -> str:
    """A landing's last line, each part only when it names something but `AT_NIGHT`: the total
    of the levels that ran, with each level over its budget (`total_line`); the levels that ran, each with its own counts and a slow one with the
    task's case files of it; each failed case by its name; each level with no result and why; each
    chosen level after the one that stopped the run, which did not run, a slow one with its case
    files (`ended` holds the levels in the order of `choice.names`, up to the first that failed);
    that journeys and browser run each night and before a release; why no slow case file ran when
    the diff did not read, or else the ref of the diff; the wait for the browser lock when there
    was one; each sentence of `long` (`sentences_named`) over 25 words; and last the bands of
    `over` (`soft_named`), the texts for agents over their soft word limit with their sum over the
    total, then the guide pages over their line with `all guides` over the guides' total."""
    started = {one.name for one in ended}
    files = dict(choice.files)
    unrun = [
        f"{name} ({', '.join(files[name])})" if name in files else name
        for name in choice.names
        if name not in started
    ]
    parts = [total_line(ended), *level_parts(ended, choice)]
    if unrun:
        parts.append(f"did not run: {', '.join(unrun)}")
    parts.append(AT_NIGHT)
    if choice.unread:
        parts.append(
            f"no journey or browser case file of the task ran: {choice.unread}"
        )
    elif choice.base:
        parts.append(f"against {choice.base}")
    if waited >= WAIT_SECONDS:
        parts.append(f"waited {round(waited)} s for the browser lock")
    parts.extend(note for note in (sentence_note(long), soft_note(over)) if note)
    return "; ".join(parts)


def release_line(ended: Sequence[Ended]) -> str:
    """The last line of the release level run with no paths, each part only when it names
    something: the total of the levels that ran, with each level over its budget (`total_line`);
    the levels that ran, each with its counts; each failed case by its name; each level with no
    result and why; and each level of `RELEASE_RUN` after the one that stopped the run, which did
    not run (`ended` holds the levels in that order, up to the first that failed). It leaves out
    what only a landing says: the release runs right after the full run of step 1, which ran
    journeys and browser whole, and it reads no diff."""
    started = {one.name for one in ended}
    parts = [total_line(ended), *level_parts(ended, Choice(""))]
    unrun = [name for name in RELEASE_RUN if name not in started]
    if unrun:
        parts.append(f"did not run: {', '.join(unrun)}")
    return "; ".join(parts)


def level_parts(ended: Sequence[Ended], choice: Choice) -> list[str]:
    """The parts of a landing's or a release's last line that name the levels it processed:
    "ran" with each level that has a result, a slow one with the task's case files of it, and
    its counts; "failed" with each failed case, by the name its result line gives, which starts
    with its level's folder, and with the level after it when that folder is another
    (`BESIDE`); "no result" with each level that has none and why."""
    files = dict(choice.files)
    ran = []
    for one, counts in results(ended):
        own = f"{', '.join(files[one.name])}: " if one.name in files else ""
        ran.append(f"{one.name} ({own}{counted(counts)})")
    failed = [
        case if case.startswith(f"{one.name}.") else f"{case} ({one.name})"
        for one in ended
        for case in one.cases
    ]
    missing = [f"{one.name} ({one.why})" for one in ended if one.counts is None]
    named = (("ran ", ran), ("failed: ", failed), ("no result: ", missing))
    return [f"{label}{', '.join(items)}" for label, items in named if items]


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
    own base to its own name would diff against itself and run none of its journey or browser
    case files."""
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
