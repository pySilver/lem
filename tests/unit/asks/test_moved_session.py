"""The session's side of a move of a talk's questions to the owner's Inbox (task 4 of
`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, criteria 4, 5 and 6).

The move itself is task 2's and the board server's pass task 3's: a case here moves the task's
open questions with the functions the pass calls (`app/asks/moving.py`, `app/asks/due.py`), then
runs what the session runs: `lem ask page`, `lem ask show`, `lem ask put`, `lem ask took` and the
criteria's typed yes and No, against the fake Inbox."""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import due, moving, took_inbox, took_typed
from lem.app.asks.took_out import Typed
from lem.app.criteria import answer_no, answer_yes, approve
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.asks import pages, world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.took_out import Took
    from lem.records.asks import Ask

# The line of criterion 4, which the session says once.
LINE = (
    "The questions moved to your Inbox while you were away: {0}. You may type your answer "
    "here too."
)
NO = ThreadAnswer(selected=("No",))


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk: its asks wait in the session."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac."""
    return FakePlannotator(session=world.SESSION)


def where(checkout: Path) -> tuple[Path, str]:
    """The task's state folder and its slug."""
    return checkout / places.STATE, world.SLUG


def asked(checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str) -> Ask:
    """An ask of the talk that waits in the session: a line the session put, or a talk's page
    as Lem 0.4.27 put it (`world.session_page`)."""
    path = world.ask_file(tmp_path / "session", text, f"ask-{len(fake.pages)}.md")
    if world.is_page(path):
        return world.session_page(checkout, path)
    world.put_ask(checkout, fake, path)
    return world.ask_of(checkout)


def moved_now(checkout: Path, fake: FakePlannotator) -> Ask:
    """The task's moved ask, frozen, sent as the server and received, and the stop of each
    page it owes run, as the board server's pass runs them."""
    done = moving.sent(fake, where(checkout), clock.now())
    assert done is not None
    assert due.ran(*where(checkout), fake) == ()
    return now_of(checkout, done.id)


def now_of(checkout: Path, ask_id: str) -> Ask:
    """The ask `ask_id` as the task's record holds it now."""
    return next(one for one in world.read(checkout).task.asks if one.id == ask_id)


def link_of(ask: Ask) -> str:
    """The link of the thread the Inbox took `ask` in."""
    assert ask.receipt is not None
    return ask.receipt.url


def typed(checkout: Path, fake: FakePlannotator, question: str, words: str) -> Took:
    """His words typed in the session as the answer to `question` (`ASK/N`)."""
    given = Typed(question=question, words=words)
    return took_typed.took(checkout, world.SLUG, given, fake)


def phone_answers(
    fake: FakePlannotator, moved: Ask, number: int, answer: ThreadAnswer
) -> str:
    """The owner's answer to the question `number` of the moved ask, sent from his phone: the
    id of his reply."""
    assert moved.receipt is not None
    name = f"{moved.receipt.message_id}/q-{number}"
    return fake.owner_answers(moved.receipt.thread_id, {name: answer}, "")


# Criterion 4: the page the move closed ends with the line, the thread's link in it.
def test_a_page_the_move_closed_says_the_line_with_the_thread_s_link(
    checkout: Path, tmp_path: Path
) -> None:
    fake = pages.pages()
    tree = pages.tree()
    mac = pages.mac_of(fake, tree, tmp_path)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    tree.then = lambda: moved_now(checkout, fake)
    paged = pages.shown(checkout, ask.id, mac)
    (moved,) = [one for one in world.read(checkout).task.asks if one.moved_from]
    assert paged.say == LINE.format(link_of(moved))


# Criterion 4: a session the server woke lists the moved ask with the same line; the ask it
# carries has none.
def test_lem_ask_show_lists_the_moved_ask_with_the_line(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    listed = {one.id: one for one in world.show_asks(checkout, fake).asks}
    assert listed[moved.id].say == LINE.format(link_of(moved))
    assert listed[ask.id].say is None
    # Once its questions have their answers, the line is gone.
    typed(checkout, fake, f"{moved.id}/1", "A")
    typed(checkout, fake, f"{moved.id}/2", "Yes")
    listed = {one.id: one for one in world.show_asks(checkout, fake).asks}
    assert listed[moved.id].say is None


# Criteria 4 and 6: back at the Mac, the page of the moved questions does not open again; the
# refusal says the line.
def test_a_page_of_moved_questions_is_refused_with_the_line(
    checkout: Path, tmp_path: Path
) -> None:
    fake = pages.pages()
    mac = pages.mac_of(fake, pages.tree(), tmp_path)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    for asked_id in (ask.id, moved.id):
        with pytest.raises(Refusal) as refused:
            pages.shown(checkout, asked_id, mac)
        assert refused.value.code == "ask-in-inbox"
        assert LINE.format(link_of(moved)) in refused.value.fix
    assert len(fake.pages) == 0


# Criterion 6: the talk asks nothing new while the moved questions wait, and the next question
# opens in the session once he answered them.
def test_the_talk_asks_nothing_new_while_its_moved_questions_wait(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    with pytest.raises(Refusal) as refused:
        asked(checkout, fake, tmp_path, world.LINE_ASK)
    assert refused.value.code == "moved-waits"
    assert link_of(moved) in refused.value.why
    typed(checkout, fake, f"{moved.id}/1", "A")
    typed(checkout, fake, f"{moved.id}/2", "Yes")
    after = asked(checkout, fake, tmp_path, world.LINE_ASK)
    assert (after.place, after.moved_from) == ("session", ())


# Criterion 5: his answer on the phone came first, so his typed words wait for it; once it is
# taken, his typed words are a second answer, and the line says which one stands.
def test_typed_words_wait_for_his_earlier_answer_in_the_inbox(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    reply = phone_answers(fake, moved, 2, NO)
    with pytest.raises(Refusal) as refused:
        typed(checkout, fake, f"{moved.id}/2", "Yes")
    assert refused.value.code == "inbox-answer-first"
    assert f"lem ask took {world.SLUG} --inbox {reply}" in refused.value.fix
    assert now_of(checkout, moved.id).questions[1].state == "open"
    took_inbox.took(checkout, world.SLUG, reply, fake)
    second = typed(checkout, fake, f"{moved.id}/2", "Yes")
    first = now_of(checkout, moved.id).questions[1].answer
    assert first is not None
    assert (first.source, first.words) == ("inbox", "No")
    assert second.recorded == ()
    at = (first.sent_at or first.at).astimezone().strftime("%H:%M")
    stands = (
        f"Your answer from the Inbox at {at} stands: Keep the empty cell? (y/n) No. To "
        "change it, say so in this session."
    )
    assert second.stands == (stands,)


def criteria_moved(fake: FakePlannotator, tmp_path: Path) -> tuple[Path, Ask, Ask]:
    """The criteria of the standard track and a question of the session wait in a talk, and a move
    took both: the checkout, the criteria's ask and the moved ask."""
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, FULL)
    asked(checkout, fake, tmp_path, world.LINE_ASK)
    world.put_criteria(checkout, world.SLUG, world.SESSION, fake)
    criteria = world.ask_of(checkout)
    return checkout, criteria, moved_now(checkout, fake)


# Criterion 5, the criteria a move carries: his No on the phone came first, so neither his
# typed yes nor his typed No is taken before it.
@pytest.mark.parametrize("answer", ["yes", "no"])
def test_his_typed_answer_to_moved_criteria_waits_for_his_no_on_the_phone(
    fake: FakePlannotator, tmp_path: Path, answer: str
) -> None:
    checkout, criteria, moved = criteria_moved(fake, tmp_path)
    wait = criteria.criteria
    assert wait is not None
    (number,) = (
        one.number for one in moved.questions if one.prompt.startswith("Approve")
    )
    reply = phone_answers(fake, moved, number, NO)
    given = (wait.question, "typed")
    with pytest.raises(Refusal) as refused:
        if answer == "yes":
            yes = approve.Asked(by="owner", shown=wait.shown)
            answer_yes.taken(checkout, world.SLUG, yes, given, fake)
        else:
            answer_no.taken(checkout, world.SLUG, "keep it", given, fake)
    assert refused.value.code == "inbox-answer-first"
    assert f"--inbox {reply}" in refused.value.fix
    assert now_of(checkout, moved.id).questions[number - 1].state == "open"
    assert world.read(checkout).task.criteria.approvals == ()
