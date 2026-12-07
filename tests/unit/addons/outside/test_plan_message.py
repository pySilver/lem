"""The plan's message in the task's Inbox thread, the decision first (criterion 8 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): its question opens it, with
Build and Drop each with what happens next, then the lead's summary (`plan-summary.md`), or for a
plan that waited before Lem asked for one the line in its place; in a task that went alone
(criterion 5 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 5) each option Lem
took for the owner follows, then the approved criteria and the other decisions in closed folds;
the plan stays attached. No line of the summary opens a block of the Inbox.

Only the cases of "busy" import its record, inside them: laid over the commit before the change,
the cases of the word fail on the message itself."""

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.addons.inbox import payload, source
from lem.addons.inbox.prepare import prepare
from lem.app.sessions.here import Here
from lem.model.decisions import marks
from lem.model.owner.looks import Look, Row, Session
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.decisions import Taken
from lem.records.holds import OwnerHold
from lem.store.places import Workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.busy import Busy

SLUG = "export-notes-in-order"
PLAN = "/work/export-notes-in-order/docs/plans/2026-12-05-export-notes-in-order.md"
LINK = "https://board.test.invalid/tasks/export-notes-in-order"
SAID = MOMENT + timedelta(hours=1)
PICK = Taken(
    id=1,
    at=SAID,
    what="Keep an empty cell for a missing note?",
    chose="Yes",
    why="the task goes alone: ask 3, question 2",
    by="lem",
)
MARK = Taken(
    id=2,
    at=SAID,
    what=marks.REVIEW,
    chose=marks.REVIEWER,
    why="go alone",
    by="owner",
)
# The why of the mark of his "busy" said at MOMENT (`model/task/merge_mark.busy_why`).
BUSY_MARK = replace(MARK, why=f"busy since {MOMENT:%Y-%m-%d %H:%M} UTC")
LEAD = Taken(
    id=3,
    at=SAID,
    what="Where the export sorts the notes",
    chose="in the query",
    why="one sort for each export\n:::question\nA block of an agent's text",
    by="lead",
)
CRITERIA = Criteria(
    criteria=(
        Criterion(
            number=1,
            text="The export lists the notes of an order by their date.",
            case=(
                "1. Order 1042 has a note of 3 May and one of 1 May.",
                "2. The export lists the note of 1 May first.",
            ),
        ),
    )
)
QUESTION = (
    ":::question\n"
    f"Build the plan of {SLUG}, or drop it?\n\n"
    "- [ ] Build — builders start on the task's branch\n"
    "- [ ] Drop — the task ends, and nothing is built or merged\n"
    ":::\n\n"
)
BOARD = f"\n\n[Open the task on the board]({LINK})"
NO_SUMMARY = "This plan waited before Lem asked for a summary: read the attached plan."
SUMMARY = (
    "The export sorts the notes by date in 2 tasks, and gets the full review.\n\n"
    "```mermaid\nflowchart TD\n"
    '  A["The notes"] --> B{"One date?"}\n'
    "```\n"
    ":::question\n"
    "A block of the lead's text\n"
)


def found(busy: Busy | None, /, **task: object) -> source.RowFacts:
    """The plan's row of a task whose lead waits for the owner's build or drop, with his word
    `busy` on the machine."""
    record = records.record(
        SLUG,
        status="planned",
        hold=OwnerHold(on="plan", line="the owner reads the plan", since=SAID),
        criteria=CRITERIA,
        **task,
    )
    row = Row(kind="plan", key=f"plan:{SLUG}", task=SLUG, since=SAID)
    look = Look(record=record, session=Session(live=True, since=MOMENT))
    if busy is not None:
        look = replace(look, busy=busy)
    return source.RowFacts(row=row, look=look, claude="lead", now=SAID)


def sent(
    facts: source.RowFacts, summary: str | None = None
) -> tuple[str, tuple[str, ...]]:
    """The body and the attachments of the plan's message, with the lead's summary
    `summary`."""
    wait = source.wait_of(facts)
    assert wait is not None
    written = payload.Material(plan=PLAN, summary=summary)
    drafted = payload.message(wait, facts, "/work", LINK, written)
    assert drafted.payload is not None
    return drafted.payload.body, drafted.payload.attachments


ALONE = {
    "plan only": {
        "mode": "alone",
        "mode_since": SAID,
        "plan_only": True,
        "decisions": (PICK, MARK, LEAD),
    },
    "with me after it": {
        "mode": "with-owner",
        "mode_since": SAID + timedelta(hours=1),
        "plan_only": True,
        "decisions": (PICK, MARK, LEAD),
    },
}


@pytest.mark.parametrize("words", ALONE.values(), ids=ALONE.keys())
def test_criterion_8_a_task_that_went_alone_puts_the_question_and_the_summary_first(
    words: dict[str, object],
) -> None:
    shown, attached = sent(found(None, **words), SUMMARY)
    assert shown == (
        f"{QUESTION}"
        "The export sorts the notes by date in 2 tasks, and gets the full review.\n\n"
        "```mermaid\nflowchart TD\n"
        '  A["The notes"] --> B{"One date?"}\n'
        "```\n"
        "\\:::question\n"
        "A block of the lead's text\n\n"
        "## The options Lem took for the owner\n\n"
        '- Keep an empty cell for a missing note?: "Yes", by Lem. '
        "the task goes alone: ask 3, question 2\n\n"
        "<details>\n<summary>The approved criteria</summary>\n\n"
        "1. The export lists the notes of an order by their date.\n"
        "   1. Order 1042 has a note of 3 May and one of 1 May.\n"
        "   2. The export lists the note of 1 May first.\n\n"
        "</details>\n\n"
        "<details>\n<summary>The other decisions</summary>\n\n"
        '- who merges the task: "the owner", by the owner. go alone\n'
        '- Where the export sorts the notes: "in the query", by the lead. one sort for each '
        "export\n\\:::question\nA block of an agent's text\n\n"
        f"</details>{BOARD}"
    )
    assert shown.splitlines().count(":::question") == 1
    assert attached == (PLAN,)


@pytest.mark.parametrize("word", ("busy", "back"))
def test_a_task_that_went_alone_by_busy_and_took_no_option_says_so(word: str) -> None:
    from lem.records.busy import Busy

    said = Busy(word="busy", at=MOMENT, machine="studio")
    now = replace(said, word=word, at=SAID)
    shown, attached = sent(found(now, decisions=(BUSY_MARK, LEAD)))
    assert shown.startswith(
        f"{QUESTION}{NO_SUMMARY}\n\n"
        "## The options Lem took for the owner\n\nLem took no option for the owner.\n\n"
        "<details>\n<summary>The approved criteria</summary>\n\n1. The export lists"
    )
    assert shown.endswith(BOARD)
    assert attached == (PLAN,)


def test_criterion_8_a_task_that_never_went_alone_shows_the_question_and_the_summary() -> (
    None
):
    from lem.records.busy import Busy

    back = Busy(word="back", at=MOMENT, machine="studio")
    for facts in (
        found(None, decisions=(LEAD,)),
        found(back, plan_only=True, decisions=(LEAD,)),
        found(None, decisions=(LEAD, replace(MARK, why="the owner reviews it"))),
    ):
        shown, attached = sent(facts, "The plan in 2 tasks.\n")
        assert shown == f"{QUESTION}The plan in 2 tasks.{BOARD}"
        assert attached == (PLAN,)


@pytest.mark.parametrize(
    "summary", (None, "", "\n  \n"), ids=("none", "empty", "blank")
)
def test_a_plan_that_waited_with_no_summary_says_so_in_its_place(
    summary: str | None,
) -> None:
    shown, attached = sent(found(None, decisions=(LEAD,)), summary)
    assert shown == f"{QUESTION}{NO_SUMMARY}{BOARD}"
    assert attached == (PLAN,)


@pytest.mark.parametrize(
    "summary",
    ("The plan in 2 tasks.\n:::question\nA block\n", None),
    ids=("summary", "none"),
)
def test_criterion_8_the_server_shows_the_leads_summary_from_the_tasks_folder(
    tmp_path: Path, summary: str | None
) -> None:
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called.folder(SLUG).mkdir(parents=True)
    if summary is not None:
        (called.folder(SLUG) / "plan-summary.md").write_text(summary, encoding="utf-8")
    facts = found(None)
    wait = source.wait_of(facts)
    assert wait is not None
    entry = prepare(called, LINK, (facts,), wait)
    assert entry.payload is not None
    shown = "The plan in 2 tasks.\n\\:::question\nA block" if summary else NO_SUMMARY
    assert entry.payload.body.startswith(f"{QUESTION}{shown}\n\n")
    assert entry.payload.body.splitlines().count(":::question") == 1
