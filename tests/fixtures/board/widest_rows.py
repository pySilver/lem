"""Three tasks whose Progress rows are the widest of their count of steps, beside the afternoon and
the task of `eight_steps`: six steps (the fast track after an investigation), seven (the standard
track) and eight (the standard track after an investigation), each proposed and not green.

Each note is the widest its step can show (`phase_lines.py`): "Not reproduced", "task 10 of 10",
"10 green", "not reviewed" and "not green". The widths at which the container rules of "the
phases" in `skills/lem/assets/board.css` give the row its room were measured with these notes, so
a case that walks the panel's widths over these tasks fails when a width no longer leaves the row
room in the suite's Chromium.
"""

from typing import TYPE_CHECKING

from fixtures.board import eight_steps
from fixtures.board.make import RULES, journal, marks, moved, passed, ran, record
from fixtures.board.moments import ago, pull, sha
from lem.model.landing import checks
from lem.records.landing.checks import Checked
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing, Pull
from lem.records.landing.review import Reviewed
from lem.records.landing.start import Started
from lem.records.task import Shape, Task
from lem.records.work import Investigation, Plan
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

SIX, SEVEN, EIGHT = (
    "csv-import-skips-a-row",
    "orders-get-a-label",
    "refunds-lose-a-cent",
)
SPANS = (
    ran("task", 90.5, 31, job="task 10 of 10"),
    ran("checks", 30, 25),
    ran("review", 24.5, 20),
)


def proposed(slug: str, *, small: bool, investigated: bool) -> Record:
    """A task proposed not green, with ten tasks of its plan built, ten commands of the checks
    green and its review not answered; on the fast track when `small`, after an investigation that
    did not reproduce its bug when `investigated`."""
    tip = sha(slug)
    return record(
        Task(
            slug=slug,
            ask=f"The widest row of the progress: {slug}",
            opened=ago(96.5),
            status="open",
            since=ago(19),
            branch=f"fix/{slug}",
            shape=Shape(
                type="fix",
                why="the ask names a defect",
                track="small" if small else "full",
                then="investigation" if investigated else "fast" if small else "lead",
            ),
            lead="small" if small else "builder",
            investigation=Investigation(
                kind="fix", found="unreproduced", call="not-reproduced"
            )
            if investigated
            else None,
            plan=None
            if small
            else Plan(path=f"docs/plans/2026-11-25-{slug}.md", tasks=10),
            spans=SPANS,
        ),
        Landing(
            pull=Pull(number=77, url=pull(77), title=f"fix: {slug}"),
            pushed=tip,
            started=Started(round=1, branch=f"fix/{slug}", base_ref="main", at=ago(30)),
            checked=Checked(
                tip=tip,
                tree=sha(f"{slug}'s tree"),
                base=sha("main"),
                inputs=checks.inputs(RULES),
                outcome="passed",
                outcomes=tuple(
                    passed(f"make check-{number}", "ok", number)
                    for number in range(1, 11)
                ),
                at=ago(25),
            ),
            reviews=(
                Reviewed(
                    attempt=1,
                    tip=tip,
                    of="change",
                    scope="whole",
                    floor="read",
                    kind="read",
                    at=ago(20),
                ),
            ),
            proposed=Proposed(
                tip=tip,
                base=sha("main"),
                green=False,
                reasons=("nobody reviewed it",),
                who_acts="owner",
                at=ago(19),
            ),
        ),
        journal(
            moved(96, "building", "a builder starts"),
            *marks(SPANS),
            moved(30, "landing", "the checks start"),
            moved(19, "open", "proposed, not green"),
        ),
    )


ROWS = (
    proposed(SIX, small=True, investigated=True),
    proposed(SEVEN, small=False, investigated=False),
    proposed(EIGHT, small=False, investigated=True),
)


def lay(folder: Path) -> Path:
    """The afternoon, the task of `eight_steps` and the three widest rows. Gives the checkout."""
    checkout = eight_steps.lay(folder)
    for row in ROWS:
        tasks.create(places.state_of(checkout), row)
    return checkout
