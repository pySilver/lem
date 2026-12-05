"""A late reply of the owner to a question that already has an answer is read once: his words or
his pick in it are said one time, the answer on record stays, and from then on no take of the
Inbox and no `lem ask show` gives that reply again, while his words for another question of the
same reply still come (criteria 1 to 4 of `docs/plans/2026-12-04-answered-reply-clears.md`)."""

import json
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import close, criteria_put, took_inbox, took_page, took_typed, woken
from lem.app.asks.took_out import PageEnd, Took, Typed
from lem.kernel.errors import Refusal
from lem.model.task.release import BEFORE
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.asks import world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent
    from lem.records.asks import Ask

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy"). A page laid on such an ask by hand
# (`world.opened`) is a record that only Lem 0.4.23 wrote, since `lem ask page` refuses an ask of
# the Inbox now: the cases that open one hold that record on purpose (criterion 8 of
# `docs/plans/2026-12-05-one-question-one-place.md`).

FORM = "Which export form?"
CELL = "Keep the empty cell?"
ASK = f"""# The export

:::question
{FORM}

- [ ] A — one file for every note
- [ ] B — one file for each day
- [ ] C — one file for each week

Recommended: A
:::

:::question
{CELL}

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""
LINE = "Keep the empty cell for a missing note?"
WEEKLY = "a file per week"
MONDAYS = "only on Mondays"
NOTE = "keep the order by date"
# The Claude Code id of a session that came after the one that asked.
NEXT = "99999999-8888-4777-8666-555555555555"
type Paths = set[tuple[str | int, ...]]


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def asked(
    checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str = ASK
) -> Ask:
    """The ask, sent to the Inbox and open on a page at the Mac: a record of Lem 0.4.23."""
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text))
    ask = world.ask_of(checkout)
    world.opened(checkout, ask)
    return world.ask_of(checkout)


def from_page(
    checkout: Path, fake: FakePlannotator, ask: Ask, *answers: str
) -> Refusal:
    """The page's answers taken while the Inbox stops, so their withdrawal stays due and the
    Inbox still holds the questions open: the refusal."""
    fake.inbox_runs = False
    end = Annotated(feedback=world.feedback(*answers))
    with pytest.raises(Refusal) as refused:
        took_page.took(checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=end), fake)
    fake.inbox_runs = True
    return refused.value


def form_a(checkout: Path, fake: FakePlannotator, tmp_path: Path) -> Ask:
    """Criterion 1, steps 1 and 2: A for "Which export form?" on the page at the Mac, "Keep
    the empty cell?" still waits."""
    ask = asked(checkout, fake, tmp_path)
    from_page(checkout, fake, ask, world.answer(1, FORM, "Answer: A"))
    return ask


def inbox(checkout: Path, fake: FakePlannotator, reply: str) -> Took:
    return took_inbox.took(checkout, world.SLUG, reply, fake)


def typed(
    checkout: Path, fake: FakePlannotator, question: str, said: str, reply: str | None
) -> Took:
    return took_typed.took(
        checkout, world.SLUG, Typed(question=question, words=said, reply=reply), fake
    )


def listed(checkout: Path, fake: FakePlannotator) -> list[str]:
    """The ids of the owner's replies that `lem ask show` lists as not handled."""
    return [one.id for one in world.show_asks(checkout, fake).replies]


def line(ask: Ask, number: int, said: str, reply: str) -> str:
    """The line of `lem ask took --typed` that a fault names for his words."""
    return (
        f'lem ask took {world.SLUG} --typed "{said}" --question {ask.id}/{number} '
        f"--reply {reply}"
    )


def came(took: Took) -> list[tuple[str, str | None, str | None]]:
    """Each answer given before that `took` says: its question, its words, where from."""
    return [
        (
            one.question,
            one.answer.words if one.answer else None,
            one.answer.source if one.answer else None,
        )
        for one in took.before
    ]


def on_record(checkout: Path) -> tuple[str, str] | None:
    """The words and the source of the answer on record of "Which export form?"."""
    answer = world.ask_of(checkout).questions[0].answer
    return (answer.words, answer.source) if answer else None


def test_criterion_1_his_late_words_are_said_once_and_the_answer_on_record_stays(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = form_a(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(other=WEEKLY)}, "Answered 1."
    )
    took = inbox(checkout, fake, reply)
    assert took.recorded == ()
    (unread,) = took.unread
    assert unread.endswith(line(ask, 1, WEEKLY, reply))
    assert listed(checkout, fake) == [reply]
    took = typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    assert took.recorded == ()
    assert came(took) == [(f"{ask.id}/1", "A", "page")]
    for _ in range(2):
        again = inbox(checkout, fake, reply)
        assert (again.recorded, again.before, again.unread) == ((), (), ())
    assert listed(checkout, fake) == []
    assert world.ask_of(checkout).questions[1].state == "open"
    assert on_record(checkout) == ("A", "page")


def test_criterion_2_his_late_pick_is_said_once_and_the_answer_on_record_stays(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = form_a(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("B",))}, "Answered 1."
    )
    assert listed(checkout, fake) == [reply]
    took = inbox(checkout, fake, reply)
    assert (took.recorded, took.unread) == ((), ())
    assert came(took) == [(f"{ask.id}/1", "A", "page")]
    for _ in range(2):
        again = inbox(checkout, fake, reply)
        assert (again.recorded, again.before, again.unread) == ((), (), ())
    assert listed(checkout, fake) == []
    assert on_record(checkout) == ("A", "page")


def test_criterion_2_a_take_of_a_late_pick_leaves_a_separate_note_listed(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    form_a(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("B",))}, "Answered 1."
    )
    note = fake.owner_reply("msg_1", NOTE)
    assert listed(checkout, fake) == [reply, note]
    inbox(checkout, fake, reply)
    assert world.ask_of(checkout).handled == (reply,)
    assert listed(checkout, fake) == [note]


def test_criterion_2_a_refused_take_names_the_answer_on_record_its_late_pick_met(
    checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    form_a(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("B",))}, "Answered 1."
    )
    sends = fake.send

    def refused(message: Message) -> Sent:
        raise Refusal("plannotator-send", "the Inbox refused the send", "lem doctor")

    monkeypatch.setattr(fake, "send", refused)
    with pytest.raises(Refusal) as caught:
        inbox(checkout, fake, reply)
    assert caught.value.code == "ask-effect-due"
    assert f"{FORM} A, from the page at the Mac" in caught.value.why
    monkeypatch.setattr(fake, "send", sends)
    again = inbox(checkout, fake, reply)
    assert (again.recorded, again.before, again.unread) == ((), (), ())
    assert world.ask_of(checkout).due == ()
    assert on_record(checkout) == ("A", "page")


def both_words(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> tuple[Ask, str]:
    """Criterion 3: "Which export form?" answered with A on the page, then one reply with his
    words for it and for "Keep the empty cell?", which waits: the ask and the reply."""
    ask = form_a(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1",
        {
            "msg_1/q-1": ThreadAnswer(other=WEEKLY),
            "msg_1/q-2": ThreadAnswer(other=MONDAYS),
        },
        "Answered 2.",
    )
    return ask, reply


def test_criterion_3_his_words_for_another_question_of_the_late_reply_still_come(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask, reply = both_words(checkout, fake, tmp_path)
    took = inbox(checkout, fake, reply)
    assert [one.rpartition(" with ")[2] for one in took.unread] == [
        line(ask, 1, WEEKLY, reply),
        line(ask, 2, MONDAYS, reply),
    ]
    took = typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    assert came(took) == [(f"{ask.id}/1", "A", "page")]
    again = inbox(checkout, fake, reply)
    assert [one.rpartition(" with ")[2] for one in again.unread] == [
        line(ask, 2, MONDAYS, reply)
    ]
    assert again.before == ()
    assert listed(checkout, fake) == [reply]
    took = typed(checkout, fake, f"{ask.id}/2", MONDAYS, reply)
    assert [one.question for one in took.recorded] == [f"{ask.id}/2"]
    assert listed(checkout, fake) == []
    last = inbox(checkout, fake, reply)
    assert (last.recorded, last.before, last.unread) == ((), (), ())
    assert on_record(checkout) == ("A", "page")


def test_criterion_3_taken_in_the_reverse_order_the_late_words_still_come_after_a_stop(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask, reply = both_words(checkout, fake, tmp_path)
    inbox(checkout, fake, reply)
    took = typed(checkout, fake, f"{ask.id}/2", MONDAYS, reply)
    assert [one.question for one in took.recorded] == [f"{ask.id}/2"]
    assert reply not in world.ask_of(checkout).handled
    assert listed(checkout, fake) == [reply]
    again = inbox(checkout, fake, reply)
    assert [one.rpartition(" with ")[2] for one in again.unread] == [
        line(ask, 1, WEEKLY, reply)
    ]
    took = typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    assert came(took) == [(f"{ask.id}/1", "A", "page")]
    assert listed(checkout, fake) == []
    last = inbox(checkout, fake, reply)
    assert (last.recorded, last.before, last.unread) == ((), (), ())


def test_his_late_words_for_two_answered_questions_of_one_reply_survive_a_stop(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    from_page(
        checkout,
        fake,
        ask,
        world.answer(1, FORM, "Answer: A"),
        world.answer(2, CELL, "Answer: Yes"),
    )
    reply = fake.owner_answers(
        "msg_1",
        {
            "msg_1/q-1": ThreadAnswer(other=WEEKLY),
            "msg_1/q-2": ThreadAnswer(other=MONDAYS),
        },
        "Answered 2.",
    )
    assert len(inbox(checkout, fake, reply).unread) == 2
    typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    assert listed(checkout, fake) == [reply]
    again = inbox(checkout, fake, reply)
    assert [one.rpartition(" with ")[2] for one in again.unread] == [
        line(ask, 2, MONDAYS, reply)
    ]
    took = typed(checkout, fake, f"{ask.id}/2", MONDAYS, reply)
    assert came(took) == [(f"{ask.id}/2", "Yes", "page")]
    assert listed(checkout, fake) == []
    assert inbox(checkout, fake, reply).unread == ()


def key_paths(value: object, at: tuple[str | int, ...] = ()) -> Paths:
    """The path of each key of the JSON `value`, a list's items by their place."""
    if isinstance(value, dict):
        return {
            found
            for key, one in value.items()
            for found in {(*at, key), *key_paths(one, (*at, key))}
        }
    if isinstance(value, list):
        return {
            found
            for place, one in enumerate(value)
            for found in key_paths(one, (*at, place))
        }
    return set()


def test_criterion_4_a_record_of_the_release_before_reads_and_keeps_each_old_key(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = form_a(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(other=WEEKLY)}, "Answered 1."
    )
    inbox(checkout, fake, reply)
    path = world.folder_of(checkout) / "task.json"
    old = json.loads(path.read_text())
    old["release"] = BEFORE
    questions = old["task"]["asks"][0]["questions"]
    assert all("late" not in one for one in questions)
    path.write_text(json.dumps(old), encoding="utf-8")
    (unread,) = inbox(checkout, fake, reply).unread
    assert f"--question {ask.id}/1 --reply {reply}" in unread
    typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    new = json.loads(path.read_text())
    assert key_paths(old) <= key_paths(new)
    assert new["task"]["asks"][0]["questions"][0]["late"] == [reply]
    assert inbox(checkout, fake, reply).unread == ()


def test_a_typed_take_with_no_reply_on_an_answered_question_still_records_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = form_a(checkout, fake, tmp_path)
    took = typed(checkout, fake, f"{ask.id}/1", "B", None)
    assert took.recorded == ()
    assert came(took) == [(f"{ask.id}/1", "A", "page")]
    assert world.ask_of(checkout).questions[0].late == ()
    assert on_record(checkout) == ("A", "page")


def test_a_wrong_reply_named_for_an_answered_question_marks_nothing_and_stays_listed(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = form_a(checkout, fake, tmp_path)
    note = fake.owner_reply("msg_1", NOTE)
    took = typed(checkout, fake, f"{ask.id}/1", WEEKLY, note)
    assert took.recorded == ()
    assert came(took) == [(f"{ask.id}/1", "A", "page")]
    after = world.ask_of(checkout)
    assert (after.questions[0].late, after.handled) == ((), ())
    assert listed(checkout, fake) == [note]


def test_his_words_with_no_pick_on_an_answered_question_name_his_words_escaped(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = form_a(checkout, fake, tmp_path)
    said = 'the "weekly" file, $5 a `run` \\ each'
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(text=said)}, "Answered 1."
    )
    (unread,) = inbox(checkout, fake, reply).unread
    escaped = 'the \\"weekly\\" file, \\$5 a \\`run\\` \\\\ each'
    assert unread.endswith(line(ask, 1, escaped, reply))
    assert "answered before with 'A' from the page at the Mac" in unread
    assert "LABEL" not in unread


def test_his_words_for_a_withdrawn_question_say_withdrawn_and_no_answer(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path)
    fake.inbox_runs = False
    with pytest.raises(Refusal):
        close.close(checkout, world.SLUG, (ask.id, "the task was dropped"), fake)
    fake.inbox_runs = True
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(other=WEEKLY)}, "Answered 1."
    )
    assert listed(checkout, fake) == [reply]
    (unread,) = inbox(checkout, fake, reply).unread
    assert (
        f"the question {FORM!r}, withdrawn, no longer asked, with no answer" in unread
    )
    assert "answered before" not in unread
    assert unread.endswith(line(ask, 1, WEEKLY, reply))
    took = typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    assert (took.recorded, came(took)) == ((), [(f"{ask.id}/1", None, None)])
    assert listed(checkout, fake) == []
    assert world.ask_of(checkout).questions[0].answer is None


def line_answered(checkout: Path, fake: FakePlannotator, tmp_path: Path) -> Ask:
    """An ask of one question, answered Yes on its page with its withdrawal still due."""
    ask = asked(checkout, fake, tmp_path, world.LINE_ASK)
    from_page(checkout, fake, ask, world.answer(1, LINE, "Answer: Yes"))
    return ask


def woke(checkout: Path, fake: FakePlannotator) -> tuple[tuple[str, ...], list[str]]:
    """The server's wake of the next session, which did not send the ask: the replies it woke
    it for, and each wake."""
    wakes: list[str] = []

    def wake() -> bool:
        wakes.append(world.SLUG)
        return True

    state = checkout / places.STATE
    found = woken.woken(fake, state, world.read(checkout), NEXT, wake)
    return found, wakes


def test_a_late_answer_to_an_ask_that_no_longer_waits_is_listed_and_read_once(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = line_answered(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(other=WEEKLY)}, "Answered 1."
    )
    assert listed(checkout, fake) == [reply]
    assert woke(checkout, fake) == ((reply,), [world.SLUG])
    (unread,) = inbox(checkout, fake, reply).unread
    assert unread.endswith(line(ask, 1, WEEKLY, reply))
    took = typed(checkout, fake, f"{ask.id}/1", WEEKLY, reply)
    assert came(took) == [(f"{ask.id}/1", "Yes", "page")]
    assert listed(checkout, fake) == []
    assert inbox(checkout, fake, reply).unread == ()


def test_a_plain_note_after_an_ask_that_no_longer_waits_wakes_nobody_and_is_not_listed(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    line_answered(checkout, fake, tmp_path)
    fake.owner_reply("msg_1", NOTE)
    assert listed(checkout, fake) == []
    assert woke(checkout, fake) == ((), [])


def test_a_skip_sent_after_the_pages_answer_is_not_listed(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    line_answered(checkout, fake, tmp_path)
    fake.owner_answers("msg_1", {"msg_1/q-1": ThreadAnswer(skipped=True)}, "Skipped 1.")
    assert listed(checkout, fake) == []
    assert woke(checkout, fake) == ((), [])


def test_a_late_pick_to_an_ask_that_no_longer_waits_is_listed_and_said_once(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = line_answered(checkout, fake, tmp_path)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("No",))}, "Answered 1."
    )
    assert listed(checkout, fake) == [reply]
    assert woke(checkout, fake) == ((reply,), [world.SLUG])
    took = inbox(checkout, fake, reply)
    assert (took.recorded, took.unread) == ((), ())
    assert came(took) == [(f"{ask.id}/1", "Yes", "page")]
    assert world.ask_of(checkout).questions[0].late == (reply,)
    assert listed(checkout, fake) == []
    assert woke(checkout, fake) == ((), [])
    again = inbox(checkout, fake, reply)
    assert (again.recorded, again.before, again.unread) == ((), (), ())
    assert on_record(checkout) == ("Yes", "page")


def test_the_criteria_approved_by_his_yes_in_the_inbox_are_listed_no_more(
    fake: FakePlannotator, tmp_path: Path
) -> None:
    checkout = world.workspace(tmp_path / "criteria")
    world.inbox_criteria_task(checkout, FULL)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    reply = fake.owner_answers(
        "msg_1", {"msg_1/q-1": ThreadAnswer(selected=("Yes",))}, "Answered 1 question."
    )
    took = inbox(checkout, fake, reply)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.approval) == ("yes", 1)
    assert listed(checkout, fake) == []
    assert woke(checkout, fake) == ((), [])
