"""`checks`: the project's commands on a tip, the criteria's check and the size (`landing.md` A,
`Checked`). The keys of the bar that the checks of Lem 0.4.17 read stay for the record of that
release; this release writes none of them, since the review finds each lowered bar
(`model/landing/bar.py`)."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, TaskPath


class Outcome(Frozen, frozen=True, kw_only=True):
    """One command's run: its exit, its last line, its whole output, whether it passed, and
    whether it ran under the serial lock."""

    command: str
    exit: int
    last: str
    output: TaskPath
    passed: bool
    serial: bool = False


class CriterionCheck(Frozen, frozen=True, kw_only=True):
    """One criterion's tests: red on the base and green on the tip, or taken from the run on
    record at `taken_at`, of the same inputs."""

    criterion: int
    red_on_base: bool
    green_on_tip: bool
    taken_at: Sha | None = None


class Lowered(Frozen, frozen=True, kw_only=True):
    """A file whose bar the change lowered, as the checks of Lem 0.4.17 found it: how, the
    marked line, the builder's reason, the reviewer's sentence on it, and whether the review
    holds the reason. This release writes none and reads none: a record of that release keeps
    it for its round trip, and the release after this one may drop it."""

    path: str
    how: str
    line: str | None = None
    reason: str | None = None
    reviewer: str | None = None
    holds: bool | None = None


class ChangeSize(Frozen, frozen=True, kw_only=True):
    """The change's size: files and lines; and whether it came in parts, which Lem 0.4.17 wrote
    and no reader of this release reads (the review's brief has its own rule), so that the
    release after this one may drop it."""

    files: int
    lines: int
    in_parts: bool = False


class Removed(Frozen, frozen=True, kw_only=True):
    """What `checks` removed from the worktree before it ran: untracked files and bytecode."""

    untracked: tuple[str, ...] = ()
    bytecode: tuple[str, ...] = ()


type EditedKind = Literal["snapshot", "test configuration", "test"]


class Edited(Frozen, frozen=True, kw_only=True):
    """An existing file of the tests that the change edits, and its kind, as the checks of Lem
    0.4.17 found it; no reader of this release, and the release after it may drop it."""

    path: str
    kind: EditedKind


class Checked(Frozen, frozen=True, kw_only=True):
    """`checks` on a tip: its tree, its base and the base's tree, one digest of the inputs that
    make a passed run hold no more (the commands and the serial ones, `land.same_checks` on
    `main`), the criteria's contract mark it ran under, each command's outcome, the criteria,
    the size, whether the change brought its own checks, what was removed, and the backlog items
    `file` committed after, and the landing's round the run was of (`round`, None in a run of
    Lem 0.4.18 or before, which reads past it), by which a passed run answers a read of its tip
    that asked another round (`read_round.answered`), and the run id of the checks' step lock
    the run held (`run`, `store/steps.py:Holder.run`, None in a run of Lem 0.4.31 or before,
    which reads past it), by which the briefs after the checks take only the early work of
    that run (`model/landing/early_taken.py`). `lowered`, `bar_base`, `edited` and
    `not_covered` are the bar of the checks of Lem 0.4.17: this release writes them empty and
    reads none of them, which a record of that release keeps for its round trip, and the
    release after this one may drop all four."""

    tip: Sha
    tree: Sha
    base: Sha
    base_tree: Sha | None = None
    inputs: str
    contract: str | None = None
    outcome: Literal["passed", "red", "refused", "stopped"]
    outcomes: tuple[Outcome, ...] = ()
    criteria: tuple[CriterionCheck, ...] = ()
    lowered: tuple[Lowered, ...] = ()
    bar_base: Sha | None = None
    edited: tuple[Edited, ...] = ()
    not_covered: tuple[str, ...] = ()
    size: ChangeSize | None = None
    own_checks: bool = False
    removed: Removed | None = None
    items_after: tuple[str, ...] = ()
    criteria_digest: str | None = None
    round: int | None = None
    run: str | None = None
    at: Moment
