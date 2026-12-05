"""A page's end, and "go alone" or "busy" over an open page (criteria 2, 6, 7 and 8 of
`docs/plans/2026-12-05-one-question-one-place.md`, task 2).

The record keeps today's ends of a page, `stopped` for every close of Lem's, so that a `lem ask
page` of Lem 0.4.23 still reads them; `lem ask page` reports Lem's stop by its cause: `answered`
after his word typed in the terminal (or his reply in the Inbox to an ask of 0.4.23), `stopped`
after "go alone" or "busy", `withdrawn` after any other close. The page's program and agterm's
tree are the fakes of `pages.py`: an act of the case runs at the tree's first look, while the page
runs.
"""

import json
import os
from datetime import UTC, datetime
from functools import partial
from typing import TYPE_CHECKING, get_args

import msgspec
import pytest

from lem.app.asks import close, criteria_put, due, taking, took_inbox, took_typed
from lem.app.asks.took_out import Typed
from lem.app.criteria import approve, change, persona, typed, typed_yes
from lem.app.decisions.writing import updated
from lem.app.owner import busy
from lem.app.tasks import alone, alone_reach
from lem.board import workspaces
from lem.kernel import paths
from lem.model.asks import kept, page_cause
from lem.model.criteria import alone_decision, answered, digest, reads, waits
from lem.model.criteria.read import sheet_of
from lem.model.task.alone_word import Said, Word
from lem.ports.plannotator_pages import Dismissed
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.ask_steps import Ended
from lem.records.asks import Ask
from lem.records.busy import Busy
from lem.records.decisions import Taken
from lem.records.task import Shape
from lem.store import places, tasks
from unit.asks import pages, world
from unit.criteria.world import FULL
from unit.sessions.terminal import with_caller
from unit.sessions.world import here_of

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.asks.at_mac import Mac
    from lem.records.record import Record
    from unit.asks.pages import Pages, Tree

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
ENDS = get_args(Ended.__value__)
ANSWERED = "The owner answered in the terminal (or the Inbox), and Lem closed the page."
WENT = f"The task goes alone, and Lem took the picks: lem ask show {world.SLUG}."
WITHDREW = "Lem withdrew the questions, and closed the page."


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> Pages:
    """The page's program, which ends as closed by the owner once its rounds ran out: a page
    that no stop of Lem's ends reads as `dismissed`, and never runs on."""
    found = pages.pages()
    found.annotate_ends["page"] = Dismissed()
    return found


@pytest.fixture
def tree() -> Tree:
    return pages.tree()


@pytest.fixture
def mac(fake: Pages, tree: Tree, tmp_path: Path) -> Mac:
    return pages.mac_of(fake, tree, tmp_path)


def reach_of(checkout: Path, fake: Pages) -> alone_reach.Reach:
    """The reach of the owner's word, said in another session of his, with the page's fake as
    the Inbox and the page's program."""
    here = here_of(checkout, with_caller())
    return alone_reach.Reach(here=here, inbox=fake)


def worded(checkout: Path, fake: Pages, said: Said) -> Callable[[], object]:
    """The owner's "go alone" on the task, or his "busy" on the machine, said at eight in
    another session."""
    reach = reach_of(checkout, fake)
    if said == "busy":
        home = paths.home(os.environ)
        workspaces.changed(home, str(checkout), add=True)
        word = msgspec.convert(
            {"word": "busy", "at": EIGHT, "machine": "macbook"}, Busy
        )
        return partial(busy.busied, home, (checkout,), word, lambda _: reach)
    return partial(alone.said, reach, world.SLUG, Word(said=said, at=EIGHT))


def put(checkout: Path, fake: Pages, tmp_path: Path, text: str = world.TWO_ASK) -> Ask:
    """The ask of a talk the session put: it waits in the session."""
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    ask = world.ask_of(checkout)
    assert ask.place == "session"
    return ask


def criteria_asked(checkout: Path, fake: Pages, shape: Shape | None = None) -> Path:
    """The criteria of the standard track wait for his yes in a talk, asked as one page over
    the session: the path of `criteria.md`."""
    fields: dict[str, object] = {} if shape is None else {"shape": shape}
    world.task(checkout, world.SLUG, hold=world.CRITERIA, **fields)
    path = world.folder_of(checkout) / "criteria.md"
    path.write_text(FULL, encoding="utf-8")
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert (world.ask_of(checkout).place, world.ask_of(checkout).kind) == (
        "session",
        "page",
    )
    return path


def read_by_the_personas(checkout: Path, path: Path) -> None:
    """The personas' read of the criteria of `path`, ended with two answers."""
    found = sheet_of(path.read_text(encoding="utf-8"), path.name)
    persona.noted(
        checkout,
        world.SLUG,
        ("done", "lem"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=len(found.criteria),
            flagged=0,
            digest=digest.of_texts(found.size, found.criteria),
        ),
    )


def lems(record: Record) -> list[Taken]:
    """The decisions of Lem's on record."""
    return [
        one
        for one in record.task.decisions
        if isinstance(one, Taken) and one.by == "lem"
    ]


# ---- criterion 6: "go alone" or "busy" over an open page ----


@pytest.mark.parametrize("said", ["busy", "alone"])
def test_criterion_6_busy_or_go_alone_closes_the_open_page_and_takes_its_two_picks(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path, said: Said
) -> None:
    world.task(checkout)
    ask = put(checkout, fake, tmp_path)
    fake.rounds = 5
    tree.then = worded(checkout, fake, said)
    paged = pages.shown(checkout, ask.id, mac)
    assert (paged.ended, paged.took, paged.say) == ("stopped", None, WENT)
    after = world.ask_of(checkout)
    assert after.pages[0].ended == "stopped"
    assert [(one.state, one.went_alone) for one in after.questions] == [
        ("withdrawn", True),
        ("withdrawn", True),
    ]
    # A talk's ask was never sent: it owes no withdrawal, now or after a receipt.
    assert (after.held_withdrawal, after.due, fake.messages) == (None, (), [])
    picks = lems(world.read(checkout))
    assert [(one.what, one.chose, one.why) for one in picks] == [
        (
            "Which export form, A or B?",
            "A",
            f"the task goes alone: ask {ask.id}, question 1",
        ),
        (
            "Keep the empty cell? (y/n)",
            "Yes",
            f"the task goes alone: ask {ask.id}, question 2",
        ),
    ]


def test_go_alone_over_the_criteria_page_withdraws_it_and_the_approval_without_him_logs_a_decision(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac
) -> None:
    path = criteria_asked(checkout, fake)
    ask = world.ask_of(checkout)
    fake.rounds = 5
    tree.then = worded(checkout, fake, "alone")
    paged = pages.shown(checkout, ask.id, mac)
    assert (paged.ended, paged.say) == ("stopped", WENT)
    record = world.read(checkout)
    (withdrawn,) = record.task.asks[0].questions
    assert (withdrawn.state, withdrawn.went_alone, withdrawn.answer) == (
        "withdrawn",
        True,
        None,
    )
    # No pick for the criteria: they still wait, for the approval without him.
    assert lems(record) == []
    assert waits.hold_of(record.task) is not None
    read_by_the_personas(checkout, path)
    before = world.read(checkout).revision
    made = approve.approved(checkout, world.SLUG, approve.Asked(by="alone", path=path))
    after = world.read(checkout)
    assert after.revision == before + 1
    assert made.by == "alone"
    assert after.task.criteria.approvals[-1].number == made.number
    (decision,) = lems(after)
    assert (decision.what, decision.chose, decision.why) == (
        alone_decision.WHAT,
        "the criteria as written, approved without the owner",
        f"the task goes alone: ask {ask.id}",
    )


def test_under_busy_the_page_of_criteria_somebody_else_wrote_stays_open(
    checkout: Path, fake: Pages
) -> None:
    someone = Shape(type="feat", why="a ticket", track="full", someone_else=True)
    criteria_asked(checkout, fake, someone)
    world.opened(checkout, world.ask_of(checkout))
    worded(checkout, fake, "busy")()
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["open"]
    assert (after.pages[0].ended, after.due, fake.stopped) == (None, (), [])


def test_an_ask_of_a_talk_that_lem_ask_close_withdraws_owes_no_withdrawal(
    checkout: Path, fake: Pages, tmp_path: Path
) -> None:
    world.task(checkout)
    ask = put(checkout, fake, tmp_path)
    close.close(checkout, world.SLUG, (ask.id, "the task was dropped"), fake)
    after = world.ask_of(checkout)
    assert [one.state for one in after.questions] == ["withdrawn", "withdrawn"]
    assert (after.held_withdrawal, after.due) == (None, ())


# ---- criterion 2: his typed word closes the criteria's page ----


@pytest.mark.parametrize("said", ["yes", "no"])
def test_criterion_2_his_typed_word_with_no_question_closes_the_criteria_page(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, said: str
) -> None:
    path = criteria_asked(checkout, fake)
    ask = world.ask_of(checkout)
    assert ask.criteria is not None
    asked = approve.Asked(by="owner", path=path)
    fake.rounds = 5
    tree.then = (
        partial(typed_yes.approved, checkout, world.SLUG, asked, fake)
        if said == "yes"
        else partial(typed.typed, checkout, world.SLUG, "why two columns?", fake)
    )
    paged = pages.shown(checkout, ask.id, mac)
    assert (paged.ended, paged.took, paged.say) == ("answered", None, ANSWERED)
    after = world.read(checkout)
    (question,) = after.task.asks[0].questions
    assert (question.state, question.answer) == ("answered", None)
    assert after.task.asks[0].pages[0].ended == "stopped"
    found = answered.on_record(after.task, ask.criteria.question)
    assert found is not None
    assert found.answer is not None
    assert (found.answer.option, found.answer.came) == (said, "typed")


# ---- criterion 7: what `lem ask page` reports for each other close of Lem's ----


@pytest.mark.parametrize("how", ["close", "asked-again"])
def test_lem_ask_page_reports_withdrawn_for_a_close_with_no_word_of_his(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path, how: str
) -> None:
    state = checkout / places.STATE
    if how == "close":
        world.task(checkout)
        ask = put(checkout, fake, tmp_path).id
        tree.then = partial(close.close, checkout, world.SLUG, (ask, "dropped"), fake)
    else:
        criteria_asked(checkout, fake)
        ask = world.ask_of(checkout).id
        changed = world.ask_file(tmp_path / "session", FULL.replace("1042", "1043"))

        def again() -> None:
            change.changed(checkout, world.SLUG, changed, "order 1043 is the case")
            criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
            due.ran(state, world.SLUG, fake)

        tree.then = again
    fake.rounds = 5
    paged = pages.shown(checkout, ask, mac)
    assert (paged.ended, paged.say) == ("withdrawn", WITHDREW)
    (page,) = next(one for one in world.read(checkout).task.asks if one.id == ask).pages
    assert page.ended == "stopped"


@pytest.mark.parametrize("said", ["typed", "alone", "close"])
def test_a_record_the_new_code_writes_for_each_cause_holds_an_end_of_the_release_before(
    checkout: Path, fake: Pages, tree: Tree, mac: Mac, tmp_path: Path, said: str
) -> None:
    world.task(checkout)
    ask = put(checkout, fake, tmp_path).id
    acts = {
        "typed": partial(
            took_typed.took,
            checkout,
            world.SLUG,
            Typed(question=f"{ask}/1", words="A"),
            fake,
        ),
        "alone": worded(checkout, fake, "alone"),
        "close": partial(close.close, checkout, world.SLUG, (ask, "dropped"), fake),
    }
    fake.rounds = 5
    tree.then = acts[said]
    pages.shown(checkout, ask, mac)
    raw = json.loads((world.folder_of(checkout) / tasks.RECORD).read_text())
    ends = [page["ended"] for page in raw["task"]["asks"][0]["pages"]]
    assert ends == ["stopped"]
    assert set(ends) <= set(ENDS)


# ---- criterion 8: an ask of Lem 0.4.23 ----


@pytest.mark.usefixtures("asked_as_before")
def test_his_inbox_reply_to_an_ask_of_0_4_23_closes_its_page_that_runs(
    checkout: Path, fake: Pages, tmp_path: Path
) -> None:
    """A record of Lem 0.4.23 on purpose: the interview's ask, a talk's, sent to the Inbox and
    opened as a page too, as that release did (`asked_as_before`, the one case that still
    patches the rule of the place)."""
    world.task(checkout)
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", world.TWO_ASK))
    ask = world.ask_of(checkout)
    assert (ask.place, ask.receipt is not None) == ("inbox", True)
    world.opened(checkout, ask)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("A",))}, "Answered 1 question."
    )
    took_inbox.took(checkout, world.SLUG, reply, fake)
    after = world.ask_of(checkout)
    (page,) = after.pages
    assert page.ended == "stopped"
    assert [one.pid for one in fake.stopped] == [page.pid]
    assert page_cause.cause_of(after, page.number) == "answered"


# An ask as Lem 0.4.23 (`BEFORE`) wrote it: a page that ended `stopped`, a first question answered
# from the Inbox, a second that still waits, its receipt, and a withdrawal still due.
OLD_ASK = {
    "id": "q1-20261205T080000Z",
    "kind": "page",
    "path": "ask/q1-20261205T080000Z/question.md",
    "digest": "abc",
    "title": "The export form",
    "thread": world.SLUG,
    "idempotency_key": f"lem-{world.SLUG}-q1-20261205T080000Z",
    "asked": "2026-12-05T08:00:00Z",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Which export form, A or B?",
            "options": ["A", "B"],
            "recommended": "A",
            "key": "q-1",
            "state": "answered",
            "answer": {
                "words": "B",
                "picked": ["B"],
                "source": "inbox",
                "at": "2026-12-05T08:10:00Z",
                "reply": "msg_2",
            },
        },
        {
            "number": 2,
            "block": "question",
            "prompt": "Keep the empty cell? (y/n)",
            "options": ["Yes", "No"],
            "recommended": "Yes",
            "key": "q-2",
        },
    ],
    "receipt": {
        "message_id": "msg_1",
        "thread_id": "thr_1",
        "url": "http://localhost:19432/inbox/thr_1",
        "at": "2026-12-05T08:00:01Z",
        "sender": {"by": "session", "claude": world.SESSION},
    },
    "pages": [
        {
            "number": 1,
            "keys": ["1", "2"],
            "pid": 4243,
            "address": "http://localhost:61201",
            "path": "ask/q1-20261205T080000Z/page-1/question.md",
            "opened": "2026-12-05T08:00:02Z",
            "ended": "stopped",
            "ended_at": "2026-12-05T08:10:00Z",
        }
    ],
    "due": [
        {
            "effect": "withdraw",
            "supersedes": ["msg_1/q-1"],
            "idempotency_key": f"lem-{world.SLUG}-q1-20261205T080000Z-answered-1",
            "body": "Answered.",
            "since": "2026-12-05T08:10:00Z",
        }
    ],
}


def keys_of(found: object) -> set[str]:
    """Every key of a decoded JSON value, with its path."""
    if isinstance(found, dict):
        return {
            f"{key}.{inner}" if inner else key
            for key, value in found.items()
            for inner in keys_of(value) | {""}
        }
    if isinstance(found, list):
        return set().union(*(keys_of(one) for one in found))
    return set()


def test_an_ask_of_0_4_23_takes_one_step_and_its_record_keeps_each_old_key(
    checkout: Path, fake: Pages
) -> None:
    world.task(checkout)
    old = msgspec.json.decode(msgspec.json.encode(OLD_ASK), type=Ask)
    state = checkout / places.STATE
    updated(state, world.SLUG, lambda found: kept.kept(found, old))
    ask = world.ask_of(checkout)
    typed_cell = Typed(question=f"{ask.id}/2", words="Yes")
    taking.wrote(
        state, world.SLUG, ask.id, took_typed.step_of(ask, typed_cell, world.SLUG)
    )
    raw = json.loads((world.folder_of(checkout) / tasks.RECORD).read_text())
    (written,) = raw["task"]["asks"]
    assert keys_of(OLD_ASK) <= keys_of(written)
    after = world.ask_of(checkout)
    assert (after.place, after.receipt, after.due[0]) == (
        "inbox",
        old.receipt,
        old.due[0],
    )
    first, second = after.questions
    assert first.answer is not None
    assert second.answer is not None
    assert (first.answer.source, second.answer.source) == ("inbox", "typed")
    assert after.pages[0].ended == "stopped"
    assert page_cause.cause_of(after, 1) == "answered"
