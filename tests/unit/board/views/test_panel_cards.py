"""The cards of a task's Overview that the refund line does not show (`main`'s
`board_task.breaker_card`, `parked_card`, `answered_card` and `cards_card`): a breaker that waits,
a park, the owner's answer on record, and the cards of the task's session."""

import dataclasses
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.command import lem
from fakes.records import record as task_record
from fixtures.board.moments import ago
from lem.board.inputs.layout import Viewer
from lem.board.inputs.ways import Typed
from lem.board.views import owed
from lem.board.views.panel.building import building
from lem.board.views.panel.important import important
from lem.board.views.panel.panel import panel
from lem.board.views.panel.phases import phases
from lem.board.views.panel.told import outcome
from lem.records.decisions import Breaker, Taken
from lem.records.questions import Answer
from unit.board.views.afternoon import world
from unit.task.spaces import read, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.task.now import Now
    from lem.board.inputs.task.overview import Overview
    from lem.board.views.world import World
    from lem.records.record import Record

GIFT = "gift-note-in-export"
FEE = "fee-notice-to-merchants"


def overview_of(afternoon: World, slug: str) -> Overview:
    """The Overview of task `slug` of `afternoon`."""
    found = panel(afternoon, slug, "overview").overview
    assert found is not None
    return found


def test_the_large_card_shows_the_first_line_until_a_later_state(
    tmp_path: Path,
) -> None:
    base = world(tmp_path)
    seen = owed.seen(base, GIFT)
    where = workspace(tmp_path / "new-shop")

    def task(*words: str) -> None:
        ran = lem("task", *words, cwd=where.checkout)
        assert ran.code == 0, ran.stdout

    def shown(record: Record) -> str | None:
        given = msgspec.structs.replace(seen, record=record)
        return overview_of(dataclasses.replace(base, tasks=(given,)), GIFT).now.opening

    task("open", GIFT, "--ask", "the footer says Terms and conditions")
    task(
        "read",
        GIFT,
        "--type",
        "fix",
        "--why",
        "one typo",
        "--track",
        "small",
        "--then",
        "fast",
    )
    line = shown(read(where, GIFT))
    assert line is not None and "the footer says Terms and conditions" in line
    task("move", GIFT, "building", "--line", "one builder")
    task("span", GIFT, "small", "start")
    assert shown(read(where, GIFT)) == line
    task("move", GIFT, "ready", "--line", "the report is written")
    assert shown(read(where, GIFT)) is None
    assert shown(task_record(GIFT, status="building")) is None


@pytest.mark.parametrize("then", ["fast", "interview"])
def test_the_large_card_uses_the_state_that_replaced_the_read(
    tmp_path: Path, then: str
) -> None:
    base = world(tmp_path)
    seen = owed.seen(base, GIFT)
    where = workspace(tmp_path / "shop")

    def task(*words: str) -> None:
        ran = lem("task", *words, cwd=where.checkout)
        assert ran.code == 0, ran.stdout

    def now() -> Now:
        given = msgspec.structs.replace(seen, record=read(where, "invoice"))
        return overview_of(dataclasses.replace(base, tasks=(given,)), "invoice").now

    task("open", "first", "--ask", "fix the export")
    task("open", "invoice", "--ask", "fix the invoice")
    task(
        "read",
        "invoice",
        "--type",
        "fix",
        "--why",
        "a typo",
        "--track",
        "small",
        "--then",
        then,
        "--after",
        "first",
    )
    assert "It waits for first" in (now().opening or "")
    task("start", "invoice", "--words", "start invoice now")
    assert read(where, "invoice").task.after == ()
    assert now().opening is None
    assert "start invoice now" in (now().shown or "")
    if then == "interview":
        task(
            "read",
            "invoice",
            "--type",
            "fix",
            "--why",
            "a typo",
            "--track",
            "small",
            "--then",
            then,
            "--wait",
            "request",
            "--question",
            "I read this as a typo fix. Fast track? (y/n)",
        )
        # the read's one question waits for his answer: no first line before it
        assert now().opening is None
        assert "I read this as a typo fix. Fast track? (y/n)" in (now().shown or "")
        task("park", "invoice", "--why", "after lunch")
        assert now().opening is None
        assert now().shown == "it starts after “Lunch” ends"


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("## Request\nFix the sheet.\n", ""),
        ("## Outcome\n\n## Done when\n- The total appears.\n", ""),
        ("## Outcome\nOne line\nand its end.\n", "One line and its end."),
        (
            (
                "## Outcome\nThe total stays\nin the export.\n\n"
                "### Example\n\nThe total is 12.\n\n## Done when\nIgnore this."
            ),
            "The total stays in the export.\n\n### Example\n\nThe total is 12.",
        ),
    ],
    ids=["missing", "empty", "last", "subheading"],
)
def test_the_overview_reads_only_the_outcome_section(text: str, shown: str) -> None:
    assert outcome(text) == shown


def test_a_task_without_a_worktree_can_show_its_outcome_without_filed_items(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, GIFT)
    text = "The totals stay with the export."
    no_tree = msgspec.structs.replace(
        seen, filed=None, prose=(("task.md", f"## Outcome\n{text}"),)
    )
    card = building(found, no_tree)
    assert card and card.outcome and card.outcome.text == text
    assert card.filed is None and card.on_branch == ()


def test_phase_progress_follows_the_work_even_with_a_decision_past_the_personas(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, "refund-line-on-receipt")
    record = seen.record
    assert record.landing and record.landing.reviews
    decision = Taken(
        id=100,
        at=ago(5),
        what="Where to put the note?",
        chose="the export",
        why="Its readers use the export",
        by="dialectic",
    )
    change = msgspec.structs.replace(
        record.task, status="landing", decisions=(decision,)
    )
    shown = phases(msgspec.structs.replace(record, task=change))
    assert [phase.name for phase in shown if phase.past] == [
        "Criteria",
        "Plan",
        "Build",
        "Checks",
    ]
    assert [phase.name for phase in shown if phase.current] == ["Review"]


def test_the_board_marks_the_important_decisions_but_not_the_breaker(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    record = owed.seen(found, "refund-line-on-receipt").record
    landing = record.landing
    assert landing and landing.proposed
    base = Taken(
        id=1, at=ago(5), what="Where?", chose="the export", why="the rule", by="lead"
    )
    change = msgspec.structs.replace
    decisions = (
        change(base, id=1, by="dialectic"),
        change(base, id=2, unsettled=True),
        change(base, id=3, by="owner", breaker=6),
        change(base, id=4),
        change(base, id=5),
        Breaker(
            id=6,
            at=ago(10),
            cause="criteria",
            what="no option keeps the criterion",
            document="breaker-6.md",
            handoff="handoff.md",
        ),
    )
    proposed = change(landing.proposed, reasons=("decision 4 needs a look",))
    given = change(
        record,
        task=change(record.task, decisions=decisions),
        landing=change(landing, proposed=proposed),
    )
    assert [one.id for one in important(given)] == [1, 2, 3, 4]


def test_an_ended_tasks_outcome_omits_an_empty_list_of_filed_items(
    tmp_path: Path,
) -> None:
    found = world(tmp_path)
    seen = owed.seen(found, GIFT)
    card_input = msgspec.structs.replace(seen, filed=())
    active = building(found, card_input)
    assert active and active.filed and "no backlog item filed" in active.filed
    ended = msgspec.structs.replace(seen.record.task, status="landed")
    closed = msgspec.structs.replace(
        card_input, record=msgspec.structs.replace(seen.record, task=ended)
    )
    card = building(found, closed)
    assert card is not None and card.filed is None and card.on_branch == ()


def test_a_breaker_that_waits_is_the_first_card_with_its_document_and_where_he_answers(
    tmp_path: Path,
) -> None:
    afternoon = world(tmp_path)
    inboxed = overview_of(afternoon, GIFT).breaker
    assert inboxed is not None
    assert inboxed.where is None
    assert [one.said for one in inboxed.ways if one.kind == "inbox"] == [
        "Answer in the task’s session on the Mac, or in the Inbox."
    ]
    found = overview_of(dataclasses.replace(afternoon, inbox=None), GIFT).breaker
    assert found is not None
    assert (found.waits, found.head) == (True, "The build stopped · breaker 1")
    assert found.why == "No option keeps the criteria you approved"
    assert found.at.shown == "20m"
    assert found.document is not None
    assert found.document.text.startswith("# The gift note has no place")
    assert found.missing is None
    assert found.artifact.href.endswith("/artifacts/breaker-1.md/")
    assert found.handoff is not None
    assert found.handoff.label == "the handoff"
    assert found.where == "help in the task’s session."
    typed = found.ways[-1].typed
    assert typed == (
        Typed(command=f"/lem park {GIFT}", does="puts the task aside"),
        Typed(command=f"/lem drop {GIFT}", does="ends it"),
    )


def test_the_large_card_of_a_breaker_sends_the_owner_to_its_document(
    tmp_path: Path,
) -> None:
    found = overview_of(world(tmp_path), GIFT).now
    assert found.head == "The build stopped: its breaker waits for you"
    assert found.breaker == (
        "Its document is the first card above: read it, then help, park or drop the task."
    )
    assert (found.ways, found.where, found.shown) == ((), None, None)


def test_a_parked_task_says_since_when_why_and_how_it_comes_back(
    tmp_path: Path,
) -> None:
    found = overview_of(world(tmp_path), FEE)
    assert found.parked is not None
    assert found.parked.since == "12:50"
    assert found.parked.why == (
        "The owner parked it: wait for the merchants' association to confirm the fee date"
    )
    assert found.breaker is not None
    assert not found.breaker.waits
    assert found.breaker.where == (
        "The task is parked: this breaker waits for nobody until you bring it back."
    )
    assert found.breaker.ways == ()
    typed = [line.command for way in found.now.ways for line in way.typed]
    assert typed == [f"/lem resume {FEE}", f"/lem drop {FEE}"]
    assert (found.now.who, found.now.head) == (
        "Nobody acts",
        "Parked: nobody works on it until you bring it back",
    )
    assert found.now.ways[-1].typed[0].command == f"/lem resume {FEE}"


def test_the_owners_answer_on_record_shows_until_the_session_takes_it(
    tmp_path: Path,
) -> None:
    afternoon = world(tmp_path)
    seen = owed.seen(afternoon, GIFT)
    task = seen.record.task
    asked = task.questions[0]
    picked = Answer(
        option="drop",
        label="Drop",
        note="the export changes next week",
        source="board",
        device="phone",
        at=ago(5),
    )
    questions = (msgspec.structs.replace(asked, answer=picked),)
    record = msgspec.structs.replace(
        seen.record, task=msgspec.structs.replace(task, questions=questions)
    )
    changed = msgspec.structs.replace(seen, record=record)
    tasks = tuple(changed if one is seen else one for one in afternoon.tasks)
    found = overview_of(dataclasses.replace(afternoon, tasks=tasks), GIFT)
    assert found.answered is not None
    assert (
        found.answered.took == "You picked Drop for breaker 1 at 15:55, from the phone."
    )
    assert found.answered.note == "the export changes next week"
    assert found.now.head == "Helped: its lead has not started yet"


def test_each_card_of_the_tasks_session_waits_with_its_way_to_answer(
    tmp_path: Path,
) -> None:
    found = overview_of(world(tmp_path), "refund-rounding")
    assert found.cards_said == "1 card waits for your answer"
    (card,) = found.cards
    assert card.prompt == "Round each line of a refund, or only its total?"
    assert card.link is not None
    assert card.link.href.endswith(
        "/tasks/refund-rounding/card/4F9A1C2E-7B3D-4E8F-A1B2-C3D4E5F60718"
    )
    assert card.since.shown == "50m"


def test_a_page_away_from_the_mac_links_the_card_and_says_where_he_answers(
    tmp_path: Path,
) -> None:
    afternoon = world(tmp_path)
    viewer = Viewer(host="studio", workspace="shop", base=afternoon.viewer.base)
    looking = dataclasses.replace(afternoon, viewer=viewer)
    link = overview_of(looking, "refund-rounding").cards[0].link
    assert link.href.endswith(
        "/tasks/refund-rounding/card/4F9A1C2E-7B3D-4E8F-A1B2-C3D4E5F60718"
    )
    inboxed = overview_of(looking, GIFT).breaker
    assert inboxed is not None
    assert inboxed.where is None
    breaker = overview_of(dataclasses.replace(looking, inbox=None), GIFT).breaker
    assert breaker is not None
    assert breaker.where == "help in the task’s session."
