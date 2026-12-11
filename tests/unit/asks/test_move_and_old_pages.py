"""The move and the records of Lem 0.4.27 (task 4 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 10, the move while the
owner is away carries only the questions placed in the session, so a talk's page in the Inbox
(`Ask.at_mac`) is never carried or sent again, while a line and the criteria of the same talk are;
criterion 11, a talk's page of 0.4.27, which waits in the session with no `at_mac` key, with its
annotate page open or not, still opens that page, takes his answer from it and his typed words,
moves while he is away, and keeps each key of its record; and decision 7 of the task's log, a
talk's page in the Inbox is no wait past his yes."""

import json
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import record
from lem.app.asks import moving, took_page, took_typed
from lem.app.asks.took_out import PageEnd, Typed
from lem.kernel import clock, files
from lem.model.asks import after_yes
from lem.ports.plannotator_pages import Annotated
from lem.records.approvals import Approval
from lem.records.asks import Ask, Question
from lem.records.criteria import Criteria
from lem.store import places, tasks
from unit.asks import pages, world
from unit.criteria.world import SMALL

if TYPE_CHECKING:
    from pathlib import Path

FORM = "Which export form, A or B?"
CELL = "Keep the empty cell? (y/n)"
# The id of the talk's page of 0.4.27, and its file in the task's folder.
OLD_ID = "q1-20261209T080000Z"
OLD_PATH = f"ask/{OLD_ID}/question.md"
# The annotate page that 0.4.27's `lem ask page` opened for it, still open.
OPEN_PAGE = {
    "number": 1,
    "keys": ["1", "2"],
    "pid": 4243,
    "address": "http://localhost:61201",
    "path": f"ask/{OLD_ID}/page-1/page.md",
    "opened": "2026-12-09T08:00:02Z",
}
# His picks on the page: A for the first question, Yes for the second.
# The owner's yes to the task's criteria.
YES = Approval(
    number=1,
    at=world.EARLY,
    by="owner",
    size="full",
    why="his yes",
    digest="d",
    criteria=(),
)
BOTH_PICKED = Annotated(
    feedback=world.feedback(
        world.answer(1, FORM, "Answer: A (your recommendation)"),
        world.answer(2, CELL, "Answer: Yes (your recommendation)"),
    )
)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac, which runs."""
    return FakePlannotator(session=world.SESSION)


def record_path(checkout: Path) -> Path:
    """The task's record file."""
    return world.folder_of(checkout) / tasks.RECORD


def old_page(checkout: Path, *, page_open: bool) -> dict[str, object]:
    """A talk's page as Lem 0.4.27 wrote it into the task's record: in the session
    (`place: session`), sent nowhere, with no `at_mac`, `explainer` or `moved_from` key, which
    0.4.27 does not know; with the annotate page its `lem ask page` opened when `page_open`.
    Its stored file is the page `world.TWO_ASK`. The ask's JSON as written."""
    digest = files.publish(world.folder_of(checkout) / OLD_PATH, world.TWO_ASK.encode())
    old: dict[str, object] = {
        "id": OLD_ID,
        "kind": "page",
        "path": OLD_PATH,
        "digest": digest,
        "title": "The export form",
        "thread": world.SLUG,
        "idempotency_key": f"lem-{world.SLUG}-{OLD_ID}",
        "asked": "2026-12-09T08:00:00Z",
        "questions": [
            {
                "number": 1,
                "block": "question",
                "prompt": FORM,
                "options": ["A", "B"],
                "recommended": "A",
            },
            {
                "number": 2,
                "block": "question",
                "prompt": CELL,
                "options": ["Yes", "No"],
                "recommended": "Yes",
            },
        ],
        "place": "session",
    }
    if page_open:
        old["pages"] = [OPEN_PAGE]
    raw = json.loads(record_path(checkout).read_text(encoding="utf-8"))
    raw["task"]["asks"] = [old]
    record_path(checkout).write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    return old


def written_ask(checkout: Path, ask_id: str = OLD_ID) -> dict[str, object]:
    """The ask `ask_id` as the task's record file holds it now."""
    raw = json.loads(record_path(checkout).read_text(encoding="utf-8"))
    return next(one for one in raw["task"]["asks"] if one["id"] == ask_id)


def assert_keeps_its_keys(checkout: Path, old: dict[str, object]) -> None:
    """The two-release rule: the record the new code wrote holds each key of the 0.4.27 ask,
    and writes no `at_mac` key, so the ask stays a page of the session."""
    written = written_ask(checkout)
    assert world.keys_of(old) <= world.keys_of(written)
    assert "at_mac" not in written
    assert written["place"] == "session"


def now_of(checkout: Path, ask_id: str = OLD_ID) -> Ask:
    """The ask `ask_id` as the task's record holds it now."""
    return next(one for one in world.read(checkout).task.asks if one.id == ask_id)


def put(checkout: Path, fake: FakePlannotator, text: str) -> Ask:
    """`lem ask put` of `text` in the task's session: the ask on record."""
    path = world.ask_file(
        checkout.parent / "session", text, f"ask-{len(fake.messages)}.md"
    )
    world.put_ask(checkout, fake, path)
    return world.ask_of(checkout)


def asked_questions(fake: FakePlannotator) -> list[int]:
    """The number of questions of each message of the fake Inbox that asks any."""
    return [len(sent.questions) for sent, _ in fake.messages if sent.questions]


# ---- criterion 10: the move carries only what waits in the session ----


def test_criterion_10_the_move_carries_the_line_and_the_criteria_but_not_the_talks_page(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, SMALL)
    page = put(checkout, fake, world.TWO_ASK)
    line = put(checkout, fake, world.LINE_ASK)
    world.put_criteria(checkout, world.SLUG, world.SESSION, fake)
    criteria = world.ask_of(checkout)
    moved = moving.sent(fake, (checkout / places.STATE, world.SLUG), clock.now())
    assert moved is not None
    assert moved.moved_from == (f"{line.id}/1", f"{criteria.id}/1")
    # The page's one message, then the move's: the page is not sent again.
    assert asked_questions(fake) == [2, 2]
    assert now_of(checkout, page.id) == page
    assert (line.place, criteria.place, criteria.criteria is not None) == (
        "session",
        "session",
        True,
    )
    assert (page.place, page.at_mac) == ("inbox", True)


def test_criterion_10_a_talk_whose_one_question_is_its_page_in_the_inbox_moves_nothing(
    checkout: Path, fake: FakePlannotator
) -> None:
    page = put(checkout, fake, world.TWO_ASK)
    moved = moving.sent(fake, (checkout / places.STATE, world.SLUG), clock.now())
    assert moved is None
    assert asked_questions(fake) == [2]
    assert now_of(checkout, page.id) == page
    assert page.at_mac


# ---- criterion 11: a talk's page of 0.4.27 in the session works as before ----


def test_criterion_11_a_0427_page_opens_its_annotate_page_and_takes_his_answer_there(
    checkout: Path, tmp_path: Path
) -> None:
    old = old_page(checkout, page_open=False)
    fake = pages.pages()
    fake.annotate_ends["page"] = BOTH_PICKED
    mac = pages.mac_of(fake, pages.tree(), tmp_path)
    paged = pages.shown(checkout, OLD_ID, mac)
    assert paged.ended == "answered"
    ((annotate, _, _),) = fake.pages
    assert paged.address == annotate.url
    ask = now_of(checkout)
    assert [one.answer.source for one in ask.questions if one.answer] == [
        "page",
        "page",
    ]
    assert [one.ended for one in ask.pages] == ["answered"]
    assert fake.messages == []
    assert_keeps_its_keys(checkout, old)


def test_criterion_11_a_0427_page_open_over_the_session_takes_his_answer_from_it(
    checkout: Path, fake: FakePlannotator
) -> None:
    old = old_page(checkout, page_open=True)
    asked = PageEnd(ask=OLD_ID, page=1, end=BOTH_PICKED)
    took = took_page.took(checkout, world.SLUG, asked, fake)
    assert [one.question for one in took.recorded] == [f"{OLD_ID}/1", f"{OLD_ID}/2"]
    ask = now_of(checkout)
    assert [one.state for one in ask.questions] == ["answered", "answered"]
    assert [one.ended for one in ask.pages] == ["answered"]
    assert fake.messages == []
    assert_keeps_its_keys(checkout, old)


def test_criterion_11_his_typed_words_answer_a_0427_page_and_stop_it_at_once(
    checkout: Path, fake: FakePlannotator
) -> None:
    old = old_page(checkout, page_open=True)
    given = Typed(question=f"{OLD_ID}/1", words="A")
    took_typed.took(checkout, world.SLUG, given, fake)
    ask = now_of(checkout)
    assert [one.state for one in ask.questions] == ["answered", "open"]
    answer = ask.questions[0].answer
    assert answer is not None
    assert (answer.source, answer.words) == ("typed", "A")
    # Its page stops at his first answer, as in 0.4.27.
    assert [one.ended for one in ask.pages] == ["stopped"]
    assert [one.pid for one in fake.stopped] == [OPEN_PAGE["pid"]]
    assert fake.messages == []
    assert_keeps_its_keys(checkout, old)


@pytest.mark.parametrize("page_open", [True, False])
def test_criterion_11_a_0427_page_moves_while_he_is_away(
    checkout: Path, fake: FakePlannotator, *, page_open: bool
) -> None:
    old = old_page(checkout, page_open=page_open)
    moved = moving.sent(fake, (checkout / places.STATE, world.SLUG), clock.now())
    assert moved is not None
    assert moved.moved_from == (f"{OLD_ID}/1", f"{OLD_ID}/2")
    assert asked_questions(fake) == [2]
    ask = now_of(checkout)
    assert [one.state for one in ask.questions] == ["withdrawn", "withdrawn"]
    assert [one.ended for one in ask.pages] == (["stopped"] if page_open else [])
    assert_keeps_its_keys(checkout, old)


# ---- decision 7 of the task's log: a talk's page in the Inbox is no wait past his yes ----


def asked_page(*, at_mac: bool) -> Ask:
    """A page with one open question and no criteria, a talk's page when `at_mac`."""
    question = Question(number=1, block="question", prompt=FORM, options=("A", "B"))
    return Ask(
        id=OLD_ID,
        kind="page",
        path=OLD_PATH,
        digest="d",
        title="The export form",
        thread=world.SLUG,
        idempotency_key=f"lem-{world.SLUG}-{OLD_ID}",
        asked=world.EARLY,
        questions=(question,),
        place="inbox",
        at_mac=at_mac,
    )


def test_a_talks_page_in_the_inbox_is_no_wait_past_his_yes() -> None:
    yes = record(world.SLUG, criteria=Criteria(approvals=(YES,)))
    other = asked_page(at_mac=False)
    assert after_yes.after_yes(yes, other, replayed=False) is True
    talks = replace(other, at_mac=True)
    assert after_yes.after_yes(yes, talks, replayed=False) is False
