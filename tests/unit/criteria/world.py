"""A workspace for the cases of a task's criteria and decisions: a checkout with Lem set up, a
task in it, its `criteria.md`, its worktree and its plan, all in the case's own folder."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import record
from fakes.repo import run_git
from lem.kernel.errors import Refusal
from lem.records.decisions import Breaker, Taken
from lem.records.holds import OwnerHold
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record

SLUG = "gift-note"
# What `outcome` gives for a call that was not refused.
TAKEN = "taken"
# A moment before any the clock gives a case, so that what a case writes now comes after it.
EARLY = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)
WAITS = OwnerHold(on="criteria", line="the criteria wait for the owner", since=EARLY)
INTERVIEW = OwnerHold(
    on="interview", line="the interview waits for the owner", since=EARLY
)

FULL = """## Acceptance criteria

Size: full, because the export gets a new column and two readers of it.

1. A CSV export holds the gift note of an order: order 1042 with the note "for Ania" has
   that text in its row.
2. An order with no gift note has an empty cell, not the word "None".
"""
SMALL = """## Acceptance criteria

Size: small, because it is one word of the README.

1. The README says receive, not recieve.
"""
LOAD = """
## The load

40,000 orders a month, 2,000 more each month; an export of one month still ends in under a
minute.
"""
TESTED = """   - test: `python3 -m unittest tests.test_export.GiftNote` in `tests/test_export.py`
"""


def workspace(folder: Path) -> Path:
    """A main checkout in `folder` with Lem set up: an empty repository on `main`, which git
    opens when the reader of the team's file asks it."""
    if not (folder / ".git").exists():
        folder.mkdir(parents=True, exist_ok=True)
        run_git(folder, "init", "--quiet", "--initial-branch=main")
    (folder / ".lem").mkdir(exist_ok=True)
    places.state_of(folder)
    return folder


def task(checkout: Path, slug: str = SLUG, **fields: object) -> Record:
    """A task of the workspace, shaping unless `fields` say otherwise."""
    made = record(slug, **{"status": "shaping", **fields})
    return tasks.create(checkout / places.STATE, made)


def read(checkout: Path, slug: str = SLUG) -> Record:
    """The task's record now."""
    return tasks.read(checkout / places.STATE, slug)


def outcome(call: Callable[[], object]) -> str:
    """The code of the refusal of `call`, or `TAKEN` when it was not refused."""
    try:
        call()
    except Refusal as refusal:
        return refusal.code
    return TAKEN


def sheet_path(checkout: Path, slug: str = SLUG) -> Path:
    """The path of the task's `criteria.md`."""
    return places.task_folder(checkout / places.STATE, slug) / "criteria.md"


def sheet(checkout: Path, text: str, slug: str = SLUG) -> Path:
    """The task's `criteria.md`, written."""
    path = sheet_path(checkout, slug)
    path.write_text(text, encoding="utf-8")
    return path


def worktree(checkout: Path, slug: str = SLUG) -> Path:
    """The task's worktree, as far as the criteria look: a folder with `.git`."""
    folder = checkout / ".lem" / "worktrees" / slug
    (folder / ".git").mkdir(parents=True, exist_ok=True)
    return folder


def plan(checkout: Path, text: str, slug: str = SLUG, day: str = "2026-11-25") -> Path:
    """The task's plan in its worktree, of the day `day`."""
    folders = worktree(checkout, slug) / "docs" / "plans"
    folders.mkdir(parents=True, exist_ok=True)
    path = folders / f"{day}-{slug}.md"
    path.write_text(text, encoding="utf-8")
    return path


# The owner's help on breaker 1, which makes a change of a criterion his.
HELP = 2


def helped(before: Record) -> Record:
    """The record with breaker 1, on the criteria, and the owner's help on it, decision 2."""
    stopped = Breaker(
        id=1,
        at=EARLY,
        cause="criteria",
        what="The empty cell",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    help_of_his = Taken(
        id=HELP,
        at=EARLY,
        what="The empty cell",
        chose="change the criteria",
        why="his words",
        by="owner",
        breaker=1,
    )
    decided = (*before.task.decisions, stopped, help_of_his)
    return replace(before, task=replace(before.task, decisions=decided))
