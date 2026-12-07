"""A plan to read (criterion 4 of `docs/plans/2026-12-05-one-question-one-place.md`): a lead that
stops after its plan runs `lem task plan-waits SLUG --summary FILE`, which holds the planned task
for the owner's read with the line "the owner reads the plan", in the Inbox's place. The board's
server then has the plan's row, whose Inbox question asks Build or Drop, each with what happens
next, and the command's `say` is the session's one line with the board's address of the task's
thread. His build, or his drop, ends the wait.

The lead's summary (criterion 8 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`)
is checked and copied as `plan-summary.md` of the task's folder before the hold: a summary that
is missing, over 300 words outside its closed folds or with a code fence left open refuses the
hold, and nothing is written."""

from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.records import MOMENT
from fakes.served import served
from lem.addons.inbox import body, source
from lem.model.owner import held
from lem.model.owner.looks import Look, Session
from lem.records.holds import BreakerHold, OwnerHold
from lem.records.work import Plan
from lem.store import places
from unit.task.spaces import made, read, refusal, result, said, workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "price-rounding"
PLAN = Plan(path="docs/plans/2026-12-05-price-rounding.md", tasks=3)
SUMMARY = """The plan rounds each price to two places in 3 tasks, and gets the full review.

```mermaid
flowchart TD
  A["A price"] --> B{"Half a cent?"}
  B -->|"yes"| C["Up"]
```
"""


def waits_of(where: places.Workspace, text: str = SUMMARY) -> tuple[str, ...]:
    """The words of `lem task plan-waits SLUG --summary FILE`, with the summary `text` in a
    file of the lead's, outside the task's folder."""
    path = where.checkout / "summary.md"
    path.write_text(text, encoding="utf-8")
    return ("task", "plan-waits", SLUG, "--summary", str(path))


def copied(where: places.Workspace) -> Path:
    """The summary's copy in the task's folder."""
    return places.task_folder(where.state, SLUG) / "plan-summary.md"


def planned(tmp_path: Path) -> places.Workspace:
    """A workspace whose task `SLUG` is planned, with its plan on record."""
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="planned", plan=PLAN)
    return where


def look_of(where: places.Workspace) -> Look:
    """The server's look at the task, while its session lives and works."""
    session = Session(live=True, working=True, since=MOMENT)
    return Look(record=read(where, SLUG), session=session)


def test_criterion_4_the_plan_waits_in_the_inbox_with_the_sessions_one_line(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    board = served(where.checkout)
    ran = lem(*waits_of(where), cwd=where.checkout)
    assert ran.code == 0, ran
    task = read(where, SLUG).task
    hold = task.hold
    assert isinstance(hold, OwnerHold)
    assert (task.status, hold.on, hold.line, hold.place) == (
        "planned",
        "plan",
        "the owner reads the plan",
        "inbox",
    )
    assert said(ran) == (
        f"The plan of {SLUG} waits for the owner's read: build it, or drop it. Answer in "
        f"the Inbox ({board}/inbox/{SLUG}), or type your answer here."
    )
    assert result(ran)["plan"] == PLAN.path
    look = look_of(where)
    (row,) = held.hold_rows(look)
    assert (row.kind, row.key, row.task) == ("plan", f"plan:{SLUG}", SLUG)
    found = source.RowFacts(row=row, look=look, claude="first", now=MOMENT)
    asked = body.question(found)
    assert asked == (
        f":::question\nBuild the plan of {SLUG}, or drop it?\n\n"
        "- [ ] Build — builders start on the task's branch\n"
        "- [ ] Drop — the task ends, and nothing is built or merged\n:::"
    )
    assert copied(where).read_text(encoding="utf-8") == SUMMARY


def test_a_second_run_keeps_the_wait_and_its_moment(tmp_path: Path) -> None:
    where = planned(tmp_path)
    once = lem(*waits_of(where), cwd=where.checkout)
    assert once.code == 0, once
    first = read(where, SLUG)
    again = lem(*waits_of(where), cwd=where.checkout)
    assert again.code == 0, again
    assert read(where, SLUG) == first
    assert said(again) == said(once)


def test_the_owners_build_ends_the_wait(tmp_path: Path) -> None:
    where = planned(tmp_path)
    assert lem(*waits_of(where), cwd=where.checkout).code == 0
    built = lem("task", "build", SLUG, cwd=where.checkout)
    assert built.code == 0, built
    task = read(where, SLUG).task
    assert (task.status, task.hold) == ("building", None)
    assert held.hold_rows(look_of(where)) == ()


def test_the_owners_drop_ends_the_wait(tmp_path: Path) -> None:
    where = planned(tmp_path)
    assert lem(*waits_of(where), cwd=where.checkout).code == 0
    dropped = lem(
        *("task", "move", SLUG, "dropped", "--line", "the owner dropped the plan"),
        cwd=where.checkout,
    )
    assert dropped.code == 0, dropped
    task = read(where, SLUG).task
    assert (task.status, task.hold) == ("dropped", None)
    assert held.hold_rows(look_of(where)) == ()


def test_only_a_planned_task_with_no_other_hold_waits_for_the_read(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "shop")
    made(where, SLUG, status="building")
    building = refusal(lem(*waits_of(where), cwd=where.checkout))
    assert building["code"] == "not-planned"
    assert read(where, SLUG).task.hold is None
    other = "gift-note"
    breaker = BreakerHold(number=1, since=MOMENT)
    made(where, other, status="planned", plan=PLAN, hold=breaker)
    words = (*waits_of(where)[:2], other, *waits_of(where)[3:])
    kept = refusal(lem(*words, cwd=where.checkout))
    assert kept["code"] == "held"
    assert read(where, other).task.hold == breaker


LONG = " ".join(["word"] * 301)
FOLDED = f"{SUMMARY}\n<details>\n<summary>The tasks</summary>\n\n{LONG}\n\n</details>\n"


@pytest.mark.parametrize(
    ("text", "code", "named"),
    (
        (
            LONG,
            "summary-words",
            "the summary has 301 words outside its closed folds, 300 at",
        ),
        ("", "plan-summary", "is empty"),
        ("The plan.\n\n```\nan open fence\n", "open-fence", "never closes"),
    ),
    ids=("over 300 words", "empty", "an open fence"),
)
def test_criterion_8_a_summary_too_long_empty_or_open_refuses_the_hold(
    tmp_path: Path, text: str, code: str, named: str
) -> None:
    where = planned(tmp_path)
    before = read(where, SLUG)
    refused = refusal(lem(*waits_of(where, text), cwd=where.checkout))
    assert refused["code"] == code
    assert named in str(refused["why"])
    assert read(where, SLUG) == before
    assert not copied(where).exists()


def test_criterion_8_a_summary_counts_no_word_of_its_closed_folds(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    ran = lem(*waits_of(where, FOLDED), cwd=where.checkout)
    assert ran.code == 0, ran
    assert copied(where).read_text(encoding="utf-8") == FOLDED


def test_criterion_8_no_summary_is_a_wrong_call_and_holds_nothing(
    tmp_path: Path,
) -> None:
    where = planned(tmp_path)
    ran = lem("task", "plan-waits", SLUG, cwd=where.checkout)
    assert ran.code == 2
    assert "--summary" in ran.stderr
    assert read(where, SLUG).task.hold is None
