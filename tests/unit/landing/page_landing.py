"""A task in its landing for the cases of a page that stands through a clean rebase
(`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`): its workspace and its folder,
what the step `explainer` reads there, a picture as a builder takes one, and the body of its
proposal. It imports no unit the change adds, so that on the base each case file fails on the
import of a unit of its own criterion."""

import io
from typing import TYPE_CHECKING

from PIL import Image

from fakes.records import MOMENT
from lem.app.landing import explainer_round, pr_text
from lem.kernel.errors import Refusal
from lem.model.landing import propose, propose_careful, propose_notes
from lem.model.landing.propose_facts import Facts
from lem.records.landing.checks import Outcome
from lem.store import places, tasks
from unit.landing.proposals import FULL_NOTES, checked, full
from unit.landing.worlds import PREPARED, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.landing.explainer import Page
    from lem.records.record import Record

# The tip proposed before a clean rebase, and the one between it and `TIP` after two of them.
OLD = "a" * 40
MIDDLE = "d" * 40
HTML = "<!DOCTYPE html>\n<html><body><main>The change{0}</main></body></html>\n"
OUTCOMES = (
    Outcome(
        command="ruff check",
        exit=0,
        last="All checks passed!",
        output="1.txt",
        passed=True,
    ),
    Outcome(command="pytest -q", exit=0, last="12 passed", output="2.txt", passed=True),
)


def png() -> bytes:
    """A small PNG picture, as `take-screenshot` writes one."""
    kept = io.BytesIO()
    Image.new("RGB", (8, 4), "white").save(kept, "PNG")
    return kept.getvalue()


def opened(tmp_path: Path) -> places.Workspace:
    """The workspace of a task in its landing, prepared for its proposal."""
    space = workspace(tmp_path / "shop")
    tasks.create(space.state, task("landing", **PREPARED))
    return space


def folder_of(space: places.Workspace) -> Path:
    """The task's folder."""
    return places.task_folder(space.state, "fix-the-login")


def seen_at(space: places.Workspace, record: Record, tip: str) -> explainer_round.Seen:
    """What `lem land explainer` reads for `record` with the worktree at `tip`."""
    return explainer_round.Seen(
        record=record,
        state=space.state,
        folder=folder_of(space),
        worktree=space.checkout / ".lem" / "worktrees" / "fix-the-login",
        tip=tip,
        skill=True,
        now=MOMENT,
    )


def body_of(merge_page: Page | None) -> list[str]:
    """The lines of the body of a proposal of a task on the standard track whose two check
    commands passed on `TIP`, with `merge_page` the page record of the proposed tip."""
    record = checked(full(), outcomes=OUTCOMES)
    facts = Facts(notes=FULL_NOTES, merge_page=merge_page)
    careful = propose_careful.why(record, facts)
    notes = propose_notes.parsed(facts.notes)
    assert not isinstance(notes, Refusal)
    proposal = propose.Proposal(
        push=False,
        proposed=propose.made(record, world(), careful),
        careful=careful,
        notes=notes,
    )
    return pr_text.body(record, proposal, facts).splitlines()
