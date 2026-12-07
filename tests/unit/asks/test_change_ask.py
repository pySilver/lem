"""The owner's one Yes or No on a criterion that his help on a breaker changed (criterion 9 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, decision 25 and the third chart
of its "How it works").

`lem decisions criterion ... --decision HELP` records the change and Lem's ask of it in one write:
one question whose first line holds the whole question, "Before: WAS. After: NOW. Yes or No?",
and a bare Yes and No, with no recommended option. Its place: a line in the task's session when
his help was typed there, else the task's thread in his Inbox, also under "go alone" and "busy",
which leave it open. His Yes keeps the change; the write of his No records the change back. The
pull request shows a change and its change back as no change, and a change whose ask waits as not
confirmed. An ask of the release before has no key `change`, and each of its keys stays.
"""

import json
import os
from datetime import timedelta
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.app.asks import page_made, page_where, show, took_inbox, took_page, took_typed
from lem.app.asks.change_follow import dropped
from lem.app.asks.change_put import Asking
from lem.app.asks.took_out import PageEnd, Typed
from lem.app.criteria import approve
from lem.app.decisions import criterion
from lem.app.decisions.writing import updated
from lem.app.landing import pr_changes
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.model.asks import alone_picks, alone_put, kept, reading
from lem.model.decisions import changes
from lem.model.decisions.criterion import Asked
from lem.model.landing import green
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask
from lem.records.busy import Busy
from lem.records.decisions import Breaker, CriterionChanged, Taken
from lem.store import busy as busy_file
from lem.store import places, tasks
from unit.asks import world as asks_world
from unit.criteria import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

WAS = 'An order with no gift note has an empty cell, not the word "None".'
NOW = "An order with no gift note has an empty cell."
PROMPT = (
    'Before: An order with no gift note has an empty cell, not the word "None". '
    "After: An order with no gift note has an empty cell. Yes or No?"
)
SESSION = "11111111-2222-4333-8444-555555555555"
HELP = 2


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A building task with approved criteria, stopped at breaker 1, which the owner's help,
    decision 2, settled."""
    return helped(tmp_path, world.FULL)


def helped(tmp_path: Path, criteria: str) -> Path:
    """A building task with the approved criteria `criteria`, stopped at breaker 1, which the
    owner's help, decision 2, settled."""
    found = world.workspace(tmp_path / "shop")
    world.task(found, status="building")
    sheet = world.sheet(found, criteria)
    approve.approved(found, world.SLUG, approve.Asked(by="owner", path=sheet))
    stopped = Breaker(
        id=1,
        at=world.EARLY,
        cause="criteria",
        what="The empty cell",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    helped = Taken(
        id=HELP,
        at=world.EARLY,
        what="The empty cell",
        chose="drop the word None from the criterion",
        why="his words",
        by="owner",
        breaker=1,
    )
    decided = (*world.read(found).task.decisions, stopped, helped)
    updated(
        found / places.STATE,
        world.SLUG,
        lambda record: replace(record, task=replace(record.task, decisions=decided)),
    )
    return found


def change(decision: int = HELP) -> Asked:
    """His help's change of criterion 2."""
    return Asked(
        how="changed",
        number=2,
        was=WAS,
        now=NOW,
        why="the owner's help on breaker 1",
        decision=decision,
    )


def recorded(
    checkout: Path, fake: FakePlannotator, *, typed: bool = False, decision: int = HELP
) -> criterion.Criteria:
    """`lem decisions criterion SLUG --changed 2 ... --decision DECISION [--typed]`."""
    asking = Asking(typed=typed, claude=SESSION)
    return criterion.recorded(checkout, world.SLUG, change(decision), (asking, fake))


def changes_of(record: Record) -> list[CriterionChanged]:
    """The criterion changes of the record, in their order."""
    return [one for one in record.task.decisions if isinstance(one, CriterionChanged)]


def test_criterion_9_one_write_records_his_change_and_its_one_yes_or_no_in_his_inbox(
    checkout: Path,
) -> None:
    fake = FakePlannotator()
    before = world.read(checkout).revision
    made = recorded(checkout, fake)
    record = world.read(checkout)
    (ask,) = record.task.asks
    (changed,) = changes_of(record)
    # One write holds the change and its ask; the receipt of the send is the second.
    assert record.revision == before + 2
    assert (ask.change, ask.kind, ask.place) == (changed.id, "line", "inbox")
    (question,) = ask.questions
    assert (question.prompt, question.options, question.recommended) == (
        PROMPT,
        ("Yes", "No"),
        None,
    )
    stored = (world.read(checkout).task.slug, ask.path)
    text = (
        places.task_folder(checkout / places.STATE, stored[0]) / stored[1]
    ).read_text()
    assert text == (
        f"# The change of criterion 2 of {world.SLUG}\n\n:::question\n{PROMPT}\n\n"
        "- [ ] Yes\n- [ ] No\n:::\n"
    )
    ((sent, message),) = fake.messages
    assert message.body == text
    assert ask.receipt is not None
    assert ask.receipt.message_id == sent.message_id
    assert made.ask == ask.id
    assert made.criteria[1] == NOW
    assert (
        made.say
        == f"{PROMPT} Answer in the Inbox ({ask.receipt.url}), or type your answer here."
    )


def test_criterion_9_help_typed_in_the_session_is_asked_there_as_one_line(
    checkout: Path,
) -> None:
    fake = FakePlannotator(inbox_runs=False)
    before = world.read(checkout).revision
    made = recorded(checkout, fake, typed=True)
    record = world.read(checkout)
    (ask,) = record.task.asks
    assert record.revision == before + 1
    assert ask.change == changes_of(record)[0].id
    assert (ask.place, ask.receipt, fake.messages) == ("session", None, [])
    assert made.say == PROMPT


def test_a_change_no_help_of_his_led_to_asks_nothing(checkout: Path) -> None:
    fake = FakePlannotator(inbox_runs=False)
    decided = world.read(checkout).task.decisions
    taken = Taken(
        id=len(decided) + 1, at=world.EARLY, what="w", chose="c", why="y", by="lead"
    )
    updated(
        checkout / places.STATE,
        world.SLUG,
        lambda record: replace(
            record, task=replace(record.task, decisions=(*decided, taken))
        ),
    )
    made = recorded(checkout, fake, decision=taken.id)
    assert (made.ask, made.say) == (None, None)
    assert world.read(checkout).task.asks == ()


def test_typed_on_a_change_no_help_of_his_led_to_is_refused_and_writes_nothing(
    checkout: Path,
) -> None:
    """Review 1, should 5: `--typed` says where his Yes or No on his help's change goes, so on
    any other change it would do nothing, and it is refused."""
    fake = FakePlannotator(inbox_runs=False)
    by_lead = replace(change(), decision=None, by="lead")
    before = world.read(checkout)
    with pytest.raises(Refusal) as caught:
        criterion.recorded(
            checkout, world.SLUG, by_lead, (Asking(typed=True, claude=SESSION), fake)
        )
    assert caught.value.code == "typed-no-help"
    assert "--decision" in caught.value.fix
    assert world.read(checkout) == before


def test_with_no_inbox_that_runs_nothing_is_written(checkout: Path) -> None:
    fake = FakePlannotator(inbox_runs=False)
    before = world.read(checkout)
    with pytest.raises(Refusal) as caught:
        recorded(checkout, fake)
    assert caught.value.code == "plannotator-no-inbox"
    assert world.read(checkout) == before


def test_a_change_the_criteria_refuse_writes_no_ask_file(checkout: Path) -> None:
    fake = FakePlannotator()
    asking = (Asking(claude=SESSION), fake)
    wrong = replace(change(), was="Not the criterion.")
    with pytest.raises(Refusal):
        criterion.recorded(checkout, world.SLUG, wrong, asking)
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    assert not (folder / "ask").exists()
    assert fake.messages == []


def test_criterion_9_his_yes_keeps_the_change(checkout: Path) -> None:
    fake = FakePlannotator()
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    typed = Typed(question=f"{ask.id}/1", words="yes")
    took_typed.took(checkout, world.SLUG, typed, fake)
    record = world.read(checkout)
    assert len(changes_of(record)) == 1
    assert record.task.asks[0].questions[0].state == "answered"
    lines = pr_changes.lines(record)
    assert len(lines) == 1
    assert pr_changes.UNCONFIRMED not in lines[0]


def test_criterion_9_the_write_of_his_no_records_the_change_back(
    checkout: Path,
) -> None:
    fake = FakePlannotator()
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    before = world.read(checkout).revision
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    record = world.read(checkout)
    first, back = changes_of(record)
    assert record.revision == before + 1
    assert (back.how, back.criterion, back.was, back.now, back.decision) == (
        "changed",
        2,
        NOW,
        WAS,
        HELP,
    )
    assert ask.id in back.why
    expected = changes.changes_of(record.task).expected
    assert expected is not None
    assert expected[1] == WAS
    assert first.now == NOW


AGAIN = (
    'Criterion 2 says again: An order with no gift note has an empty cell, not the word "None". '
    "What should it say instead?"
)


def test_criterion_9_the_write_of_his_no_asks_him_what_the_criterion_should_say_there(
    checkout: Path,
) -> None:
    """Lem asks it, in the place of the change's ask and in the write of his No, so no session
    words his criterion: a question in words, as one line in the session."""
    fake = FakePlannotator(inbox_runs=False)
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    before = world.read(checkout).revision
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    record = world.read(checkout)
    assert record.revision == before + 1
    _, again = record.task.asks
    (question,) = again.questions
    assert (again.change, again.kind, again.place) == (ask.change, "line", "session")
    assert (question.block, question.prompt, question.recommended) == (
        "question-text",
        AGAIN,
        None,
    )
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    assert (folder / again.path).read_text() == (
        f"# What criterion 2 of {world.SLUG} should say\n\n:::question-text\n{AGAIN}\n:::\n"
    )
    assert [one.by for one in record.task.decisions if isinstance(one, Taken)] == [
        "owner"
    ]


def test_criterion_9_under_busy_his_no_in_the_inbox_is_asked_there_and_lem_guesses_nothing(
    checkout: Path,
) -> None:
    said = Busy(word="busy", at=world.EARLY, machine="macbook")
    busy_file.said(paths.home(os.environ), said)
    fake = FakePlannotator()
    recorded(checkout, fake)
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is not None
    reply = fake.owner_answers(
        ask.receipt.thread_id,
        {
            f"{ask.receipt.message_id}/{ask.questions[0].key}": ThreadAnswer(
                selected=("No",)
            )
        },
        "Answered 1 question.",
    )
    took_inbox.took(checkout, world.SLUG, reply, fake)
    record = world.read(checkout)
    _, again = record.task.asks
    assert (again.place, again.questions[0].prompt) == ("inbox", AGAIN)
    after, picks = alone_picks.taken(
        record,
        ("you said go alone", "alone"),
        world.EARLY + timedelta(days=1),
        criteria_stays=False,
    )
    assert (picks, after.task.asks) == ((), record.task.asks)
    show.show(checkout, world.SLUG, fake, SESSION)
    sent = world.read(checkout).task.asks[1]
    assert sent.receipt is not None
    assert fake.messages[-1][1].body.endswith(f":::question-text\n{AGAIN}\n:::\n")
    guess = reading.read(
        "# The rule\n\n:::question-text\nWhat should criterion 2 say?\n:::\n", "x"
    )
    refusal = alone_put.unguessed(world.read(checkout), guess)
    assert refusal is not None
    assert (
        f"log no guess of what a criterion of his should say: Lem's ask {again.id} asks him"
        in refusal.fix
    )


def test_no_question_follows_his_no_once_the_criteria_were_approved_again(
    checkout: Path,
) -> None:
    fake = FakePlannotator(inbox_runs=False)
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    sheet = world.sheet(checkout, world.FULL)
    approve.approved(checkout, world.SLUG, approve.Asked(by="owner", path=sheet))
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    assert len(world.read(checkout).task.asks) == 1
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    assert [one.name for one in (folder / "ask").iterdir()] == [ask.id]


ADDED = "The export names each column in its first row."


def lead_added(checkout: Path, fake: FakePlannotator) -> None:
    """The lead adds a criterion 1 while his Yes or No waits: criterion 2 becomes 3."""
    added = Asked(how="added", number=1, now=ADDED, why="the column names", by="lead")
    criterion.recorded(checkout, world.SLUG, added, (Asking(claude=SESSION), fake))


def test_criterion_9_his_no_after_a_criterion_was_added_before_it_records_the_change_back(
    checkout: Path,
) -> None:
    fake = FakePlannotator()
    recorded(checkout, fake, typed=True)
    lead_added(checkout, fake)
    (ask,) = world.read(checkout).task.asks
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    record = world.read(checkout)
    assert record.task.asks[0].questions[0].state == "answered"
    back = changes_of(record)[-1]
    assert (back.how, back.criterion, back.was, back.now) == ("changed", 3, NOW, WAS)
    expected = changes.changes_of(record.task).expected
    assert expected is not None
    assert (expected[0], expected[2]) == (ADDED, WAS)
    undone, added_line = pr_changes.lines(record)
    assert added_line.startswith("- criterion 1: added")
    assert undone.startswith("- criterion 2: no change.")


def test_criterion_9_no_other_change_of_the_criterion_is_recorded_while_his_answer_waits(
    checkout: Path,
) -> None:
    fake = FakePlannotator()
    recorded(checkout, fake, typed=True)
    lead_added(checkout, fake)
    before = world.read(checkout)
    again = Asked(
        how="changed", number=3, was=NOW, now="Another text.", why="w", by="lead"
    )
    asking = (Asking(claude=SESSION), fake)
    for asked in (again, replace(again, by=None, decision=HELP)):
        with pytest.raises(Refusal) as caught:
            criterion.recorded(checkout, world.SLUG, asked, asking)
        assert caught.value.code == "criterion-asked"
        assert "criterion 3 waits for the owner's Yes or No" in caught.value.why
        assert world.read(checkout) == before
    (ask,) = before.task.asks
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="yes"), fake
    )
    criterion.recorded(checkout, world.SLUG, again, asking)
    assert changes_of(world.read(checkout))[-1].now == "Another text."


def test_criterion_10_his_no_in_the_inbox_reads_the_same(checkout: Path) -> None:
    fake = FakePlannotator()
    recorded(checkout, fake)
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is not None
    key = ask.questions[0].key
    reply = fake.owner_answers(
        ask.receipt.thread_id,
        {f"{ask.receipt.message_id}/{key}": ThreadAnswer(selected=("No",))},
        "Answered 1 question.",
    )
    took_inbox.took(checkout, world.SLUG, reply, fake)
    record = world.read(checkout)
    assert [one.now for one in changes_of(record)] == [NOW, WAS]
    (line,) = pr_changes.lines(record)
    assert line.startswith("- criterion 2: no change.")


def test_criterion_9_go_alone_and_busy_leave_his_change_ask_open(
    checkout: Path,
) -> None:
    said = Busy(word="busy", at=world.EARLY, machine="macbook")
    busy_file.said(paths.home(os.environ), said)
    fake = FakePlannotator()
    recorded(checkout, fake)
    record = world.read(checkout)
    (ask,) = record.task.asks
    assert (ask.place, ask.receipt is not None) == ("inbox", True)
    why = ("you said go alone", "alone")
    after, picks = alone_picks.taken(
        record, why, world.EARLY + timedelta(days=1), criteria_stays=False
    )
    assert picks == ()
    assert after.task.asks == record.task.asks
    shown = show.show(checkout, world.SLUG, fake, SESSION)
    assert ask.id in json.dumps(msgspec.to_builtins(shown))


def test_the_pull_request_marks_a_change_whose_yes_or_no_waits(checkout: Path) -> None:
    recorded(checkout, FakePlannotator())
    (line,) = pr_changes.lines(world.read(checkout))
    assert line.startswith('- criterion 2: was "An order with no gift note')
    assert line.endswith(pr_changes.UNCONFIRMED)


def test_an_ask_of_the_release_before_has_no_change_and_keeps_each_old_key(
    checkout: Path,
) -> None:
    old = msgspec.json.decode(msgspec.json.encode(asks_world.OLD_ASK), type=Ask)
    assert old.change is None
    updated(checkout / places.STATE, world.SLUG, lambda found: kept.kept(found, old))
    raw = json.loads(
        (
            places.task_folder(checkout / places.STATE, world.SLUG) / tasks.RECORD
        ).read_text()
    )
    (written,) = raw["task"]["asks"]
    assert asks_world.keys_of(asks_world.OLD_ASK) <= asks_world.keys_of(written)
    assert "change" not in written


def test_a_change_whose_yes_or_no_waits_keeps_the_request_from_green(
    checkout: Path,
) -> None:
    """Review 1, must-fix 1: his help makes the change his only once his Yes is on record."""
    recorded(checkout, FakePlannotator())
    record = world.read(checkout)
    (reason,) = green.changed(record)
    (change,) = changes_of(record)
    assert (reason.key.kind, reason.key.subject) == (
        "criterion-changed",
        str(change.id),
    )
    assert reason.text is not None
    assert reason.text.endswith(green.WAITS)


def test_his_yes_on_the_change_lets_the_request_be_green(checkout: Path) -> None:
    fake = FakePlannotator()
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="yes"), fake
    )
    assert green.changed(world.read(checkout)) == ()


def test_after_his_no_the_change_and_its_change_back_are_no_change_to_green(
    checkout: Path,
) -> None:
    """His question of what the criterion should say waits, and the criterion stands as he
    approved it."""
    fake = FakePlannotator(inbox_runs=False)
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    record = world.read(checkout)
    assert record.task.asks[1].questions[0].state != "answered"
    assert green.changed(record) == ()


PICTURE = "![The row](media/row.png)"
PICTURED_WAS = f"{WAS}\n{PICTURE}"
PICTURED_NOW = f"{NOW}\n{PICTURE}"


@pytest.fixture
def pictured(tmp_path: Path) -> Path:
    """The task of `checkout`, whose criterion 2 shows a picture of the task's `media/`."""
    found = helped(tmp_path, world.FULL.replace(f"{WAS}\n", f"{WAS}\n   {PICTURE}\n"))
    picture = places.task_folder(found / places.STATE, world.SLUG) / "media" / "row.png"
    picture.parent.mkdir()
    picture.write_bytes(b"\x89PNG row")
    return found


def pictured_change(checkout: Path, fake: FakePlannotator) -> Ask:
    """His help's change of criterion 2 with its picture, typed in the session; its ask."""
    asked = replace(change(), was=PICTURED_WAS, now=PICTURED_NOW)
    criterion.recorded(
        checkout, world.SLUG, asked, (Asking(typed=True, claude=SESSION), fake)
    )
    return world.read(checkout).task.asks[-1]


def copy_in(checkout: Path, ask: Ask) -> Path:
    """The copy of the criterion's picture in the folder of the ask `ask`, with the picture's
    bytes."""
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    copy = folder / PurePosixPath(ask.path).parent / "media" / "1-row.png"
    assert copy.read_bytes() == b"\x89PNG row"
    assert f"![The row]({copy})" in (folder / ask.path).read_text()
    return copy


def test_criterion_9_the_ask_of_a_change_takes_the_picture_of_its_criterion(
    pictured: Path,
) -> None:
    """Review 1, must-fix 2: the picture is the one of the task's `media/`, as the criteria's
    ask finds it."""
    ask = pictured_change(pictured, FakePlannotator(inbox_runs=False))
    assert ask.change == changes_of(world.read(pictured))[0].id
    copy_in(pictured, ask)


def test_criterion_9_his_no_on_a_change_with_a_picture_asks_him_again_with_it(
    pictured: Path,
) -> None:
    fake = FakePlannotator(inbox_runs=False)
    ask = pictured_change(pictured, fake)
    took_typed.took(
        pictured, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    record = world.read(pictured)
    assert [one.now for one in changes_of(record)] == [PICTURED_NOW, PICTURED_WAS]
    copy_in(pictured, record.task.asks[1])


def test_a_question_after_his_no_that_the_write_did_not_keep_goes_with_its_pictures(
    pictured: Path,
) -> None:
    """The write that found the record moved keeps no question: its folder goes, the copy of
    the criterion's picture too, so the next ask of its number finds the folder free."""
    fake = FakePlannotator(inbox_runs=False)
    ask = pictured_change(pictured, fake)
    took_typed.took(
        pictured, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    record = world.read(pictured)
    follow = record.task.asks[1]
    copy = copy_in(pictured, follow)
    moved = replace(record, task=replace(record.task, asks=record.task.asks[:1]))
    dropped(pictured / places.STATE, moved, follow)
    assert not copy.parent.parent.exists()


def test_words_that_pick_neither_yes_nor_no_are_refused_and_the_change_still_waits(
    checkout: Path,
) -> None:
    """Review 2, must-fix 1: words that are no option would close the question with no pick, and
    the change would stand as if he had said Yes."""
    fake = FakePlannotator(inbox_runs=False)
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    before = world.read(checkout)
    typed = Typed(question=f"{ask.id}/1", words="No, keep the old text")
    with pytest.raises(Refusal) as caught:
        took_typed.took(checkout, world.SLUG, typed, fake)
    assert caught.value.code == "change-answer"
    assert f"--typed No --question {ask.id}/1" in caught.value.fix
    assert world.read(checkout) == before
    (reason,) = green.changed(before)
    assert reason.text is not None
    assert reason.text.endswith(green.WAITS)


def test_his_words_on_the_question_after_his_no_are_his_answer(checkout: Path) -> None:
    """Lem's question of what the criterion should say takes his words: it has the change's
    number, and no Yes or No."""
    fake = FakePlannotator(inbox_runs=False)
    recorded(checkout, fake, typed=True)
    (ask,) = world.read(checkout).task.asks
    took_typed.took(
        checkout, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    again = world.read(checkout).task.asks[1]
    typed = Typed(question=f"{again.id}/1", words="An empty cell, and no dash.")
    took_typed.took(checkout, world.SLUG, typed, fake)
    (question,) = world.read(checkout).task.asks[1].questions
    assert (question.state, question.answer is not None) == ("answered", True)


def test_a_yes_with_his_words_in_the_inbox_is_held_for_the_session_and_records_nothing(
    checkout: Path,
) -> None:
    """Review 2, must-fix 1, in the Inbox: only a bare Yes or No answers the change's ask."""
    fake = FakePlannotator()
    recorded(checkout, fake)
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is not None
    key = f"{ask.receipt.message_id}/{ask.questions[0].key}"
    answers = {key: ThreadAnswer(selected=("Yes",), note="no, keep the old text")}
    reply = fake.owner_answers(ask.receipt.thread_id, answers, "Answered 1 question.")
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    record = world.read(checkout)
    assert record.task.asks[0].questions[0].state == "open"
    assert took.held == (f"{ask.id}/1",)
    (unread,) = took.unread
    assert f'--typed "LABEL" --question {ask.id}/1 --reply {reply}' in unread
    (reason,) = green.changed(record)
    assert reason.text is not None
    assert reason.text.endswith(green.WAITS)


def test_the_ask_of_a_change_with_a_picture_that_is_not_there_is_refused_and_writes_nothing(
    checkout: Path,
) -> None:
    """Review 2, should 2: a refusal, not a fault, and no folder of the ask stays."""
    fake = FakePlannotator(inbox_runs=False)
    missing = replace(change(), now=f"{NOW}\n![The row](media/missing.png)")
    before = world.read(checkout)
    with pytest.raises(Refusal) as caught:
        criterion.recorded(
            checkout, world.SLUG, missing, (Asking(typed=True, claude=SESSION), fake)
        )
    assert caught.value.code == "ask-picture"
    assert "media/missing.png is not there" in caught.value.why
    folder = places.task_folder(checkout / places.STATE, world.SLUG)
    assert not (folder / "ask").exists()
    assert world.read(checkout) == before


def test_his_no_on_a_change_whose_picture_is_gone_is_refused_and_writes_nothing(
    pictured: Path,
) -> None:
    """Review 2, should 2: Lem's question after his No shows the criterion's picture, which is
    gone: his No is refused with nothing written, and no folder of the question stays."""
    fake = FakePlannotator(inbox_runs=False)
    ask = pictured_change(pictured, fake)
    folder = places.task_folder(pictured / places.STATE, world.SLUG)
    (folder / "media" / "row.png").unlink()
    before = world.read(pictured)
    with pytest.raises(Refusal) as caught:
        took_typed.took(
            pictured, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
        )
    assert caught.value.code == "ask-picture"
    assert world.read(pictured) == before
    assert [one.name for one in (folder / "ask").iterdir()] == [ask.id]


def page_answer(checkout: Path, ask: Ask, *lines: str) -> None:
    """His answer `lines` on the page that `ask` opens at the Mac, as `lem ask page` opens it:
    the heading names the question as the page showed it, the stored file with the absolute
    path of the picture's copy."""
    fake = FakePlannotator(inbox_runs=False)
    where = page_where.where_of(checkout, world.SLUG)
    started = page_made.started(where, ask, fake, (False, False))
    (_, text, _) = fake.pages[-1]
    shown = text.splitlines()
    opener = next(index for index, line in enumerate(shown) if line.startswith(":::q"))
    prompt = shown[opener + 1]
    assert f"/{ask.id}/media/1-row.png" in prompt
    feedback = asks_world.feedback(asks_world.answer(1, prompt, *lines))
    end = PageEnd(
        ask=ask.id, page=started.page.number, end=Annotated(feedback=feedback)
    )
    took_page.took(checkout, world.SLUG, end, fake)


def test_criterion_1_his_yes_on_the_page_of_a_change_with_a_picture_is_recorded(
    pictured: Path,
) -> None:
    """The page shows the stored file, whose picture is the copy's absolute path, while the
    prompt on record keeps `media/row.png`: the page's heading is read against the file it
    showed, and his Yes is on record."""
    ask = pictured_change(pictured, FakePlannotator(inbox_runs=False))
    assert PICTURE in ask.questions[0].prompt
    page_answer(pictured, ask, "Answer: Yes")
    record = world.read(pictured)
    (question,) = record.task.asks[0].questions
    assert (question.state, question.prompt) == ("answered", ask.questions[0].prompt)
    assert question.answer is not None
    assert (question.answer.words, question.answer.source) == ("Yes", "page")
    assert green.changed(record) == ()
    (line,) = pr_changes.lines(record)
    assert pr_changes.UNCONFIRMED not in line


def test_criterion_1_his_words_on_the_page_of_the_question_after_his_no_are_recorded(
    pictured: Path,
) -> None:
    """Lem's question after his No shows the criterion's picture too, and takes his words."""
    fake = FakePlannotator(inbox_runs=False)
    ask = pictured_change(pictured, fake)
    took_typed.took(
        pictured, world.SLUG, Typed(question=f"{ask.id}/1", words="No"), fake
    )
    follow = world.read(pictured).task.asks[1]
    page_answer(pictured, follow, "Answer:", "> An empty cell, and no dash.")
    (question,) = world.read(pictured).task.asks[1].questions
    assert question.state == "answered"
    assert question.answer is not None
    assert question.answer.words == "An empty cell, and no dash."
