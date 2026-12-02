"""A pick by time (`model/owner/pick.py`, `picked.py`): which card Lem takes and when, the one line
its row says before, the record of the pick, its event's document, the reason of not green it
gives and the merge it gives the owner, and the refusal of a proposal with no whole document."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.landing import pr_text
from lem.kernel.errors import Refusal
from lem.model.decisions import event
from lem.model.landing import green, merge, propose
from lem.model.owner import held, pick, picked
from lem.model.owner.looks import Look, Session
from lem.model.owner.pick import Rule
from lem.records.approvals import Approval
from lem.records.decisions import Taken
from lem.records.holds import BreakerHold, Hold, OwnerHold, Parked
from lem.records.questions import Answer, Question
from unit.landing.proposals import FACTS, full
from unit.landing.worlds import world

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Task

ON = Rule(minutes=30)
TEST = Rule(minutes=30, while_active=True)
LATER = MOMENT + timedelta(minutes=31)
YES = Approval(
    number=1, at=MOMENT, by="owner", size="full", why="his yes", digest="d", criteria=()
)
WAITS = (
    "Only this waits for the answer: the export. The rest of the task does not wait."
)


def card(page: str = "p1", **fields: object) -> Question:
    """An open card asked past the owner's yes at MOMENT, with its line of what waits."""
    made = Question(
        id=f"card:{page}",
        topic="card",
        question="What should an empty cell show?",
        options=("answered", "closed", "dismissed"),
        asked=MOMENT,
        meanwhile=WAITS,
    )
    return replace(made, **fields)


def past_yes(*questions: Question, hold: Hold | None = None) -> Task:
    """A task building on the owner's yes, with `questions` and the hold `hold`."""
    found = record(status="building", questions=questions, hold=hold).task
    return replace(found, criteria=replace(found.criteria, approvals=(YES,)))


def test_with_the_settings_off_nothing_is_taken_and_no_line_is_said() -> None:
    asked = card()
    task = past_yes(asked)
    assert not pick.due(Rule(), task, asked, None, LATER)
    assert pick.line(Rule(), task, asked) is None


def test_a_card_is_taken_when_it_waited_the_minutes_and_he_sent_no_message() -> None:
    asked = card()
    task = past_yes(asked)
    assert pick.due(ON, task, asked, None, LATER)
    assert not pick.due(ON, task, asked, None, MOMENT + timedelta(minutes=29))
    an_hour_ago = LATER - timedelta(hours=1)
    assert pick.due(ON, task, asked, an_hour_ago, LATER)
    assert pick.line(ON, task, asked) == (
        "With no answer, Lem takes the recommended option after 30 minutes with no "
        "message from the owner."
    )


def test_a_message_of_his_five_minutes_ago_keeps_it_unless_the_test_switch_is_on() -> (
    None
):
    asked = card()
    task = past_yes(asked)
    five = LATER - timedelta(minutes=5)
    assert not pick.due(ON, task, asked, five, LATER)
    assert pick.due(TEST, task, asked, five, LATER)
    assert pick.line(TEST, task, asked) == (
        "With no answer, Lem takes the recommended option after 30 minutes, also while "
        "the owner writes elsewhere."
    )


def test_a_card_marked_never_waits_for_him_and_its_row_says_so() -> None:
    asked = card(irreversible="the next step drops the table of last year's sales.")
    task = past_yes(asked)
    assert not pick.due(TEST, task, asked, None, LATER)
    assert pick.line(ON, task, asked) == (
        "Only the owner answers this question, whatever the settings say: the next step "
        "drops the table of last year's sales."
    )
    assert pick.line(Rule(), task, asked) is None


def test_a_card_of_lem_0_4_7_and_one_of_the_interview_are_never_taken() -> None:
    old = card(meanwhile=None)
    assert not pick.due(TEST, past_yes(old), old, None, LATER)
    assert pick.line(ON, past_yes(old), old) is None
    asked = card()
    shaping = replace(past_yes(asked), status="shaping")
    waits = OwnerHold(on="criteria", line="the criteria wait", since=MOMENT)
    for before in (shaping, replace(past_yes(asked), hold=waits), record().task):
        task = replace(before, questions=(asked,))
        assert not pick.due(TEST, task, asked, None, LATER)
        assert pick.line(ON, task, asked) is None


def test_a_breaker_and_an_answered_card_are_never_taken() -> None:
    stop = Question(
        id="breaker:fix-the-login:1:x",
        topic="breaker",
        question="b",
        options=("help", "park", "drop"),
        asked=MOMENT,
    )
    task = past_yes(stop, hold=BreakerHold(number=1, since=MOMENT))
    assert not pick.due(TEST, task, stop, None, LATER)
    his = Answer(option="answered", label="A dash", source="session", at=MOMENT)
    answered = card(answer=his)
    assert not pick.due(TEST, past_yes(answered), answered, None, LATER)
    stopped = card()
    held_by_a_breaker = past_yes(stopped, hold=BreakerHold(number=1, since=MOMENT))
    assert not pick.due(TEST, held_by_a_breaker, stopped, None, LATER)
    parked = past_yes(stopped, hold=Parked(since=MOMENT, words="his park"))
    assert not pick.due(TEST, parked, stopped, None, LATER)


def test_of_two_cards_of_one_task_the_oldest_due_is_taken_first() -> None:
    old, new = card("p1"), card("p2", asked=MOMENT + timedelta(minutes=5))
    task = past_yes(new, old)
    ids = {old.id, new.id}
    assert pick.first(ON, task, ids, None, LATER + timedelta(minutes=5)) == old
    # a card that "Waits for you" does not show (its session is gone) is not taken
    assert pick.first(ON, task, {new.id}, None, LATER) is None
    assert pick.first(ON, task, (), None, LATER) is None


def test_the_row_of_a_card_says_the_rule_and_lem_waiting_carries_it() -> None:
    asked = card()
    task = past_yes(asked)
    session = Session(live=True, since=MOMENT, cards=frozenset({asked.id}))
    look = Look(record=record_of(task), session=session, pick=ON)
    (row,) = held.card_rows(look)
    assert row.meanwhile == WAITS
    assert row.takes == pick.line(ON, task, asked)
    (off,) = held.card_rows(replace(look, pick=Rule()))
    assert off.takes is None


def record_of(task: Task) -> Record:
    """The record of `task`."""
    return replace(record(), task=task)


def chosen() -> picked.Chosen:
    """The recommended option of the card, as the pick takes it."""
    return picked.Chosen(
        label="A dash",
        why="the mean stays true",
        options=("A dash", "A zero"),
        at=LATER,
    )


def test_the_pick_is_the_cards_answer_and_a_decision_by_lem_with_the_minutes() -> None:
    asked = card()
    done = picked.taken(record_of(past_yes(asked)), asked, chosen(), LATER)
    (decision,) = done.task.decisions
    assert isinstance(decision, Taken)
    assert (decision.by, decision.chose, decision.waited) == ("lem", "A dash", 31)
    assert (decision.what, decision.options) == (asked.question, ("A dash", "A zero"))
    (answered,) = done.task.questions
    assert answered.answer is not None
    assert (answered.answer.label, answered.answer.decision) == ("A dash", 1)
    assert picked.of(done.task, answered) == decision
    assert picked.document(decision) == "event-1.md"
    assert picked.said(decision) == (
        "Lem took the recommended option “A dash” at 2026-11-25 10:31 UTC: the card "
        "waited 31 minutes with no answer of the owner."
    )


# The keys of `Taken`, `Answer` and `Question` that Lem 0.4.7 reads
# (`git show v0.4.7:src/lem/records/decisions.py` and `src/lem/records/questions.py`): each is a
# `Frozen` struct with no `forbid_unknown_fields`, so it reads past a key it does not know.
class TakenOf047(msgspec.Struct, tag="taken", tag_field="kind", kw_only=True):
    """`Taken` as Lem 0.4.7 reads it."""

    id: int
    at: object
    what: str
    chose: str
    why: str
    by: str


class AnswerOf047(msgspec.Struct, kw_only=True):
    """`Answer` as Lem 0.4.7 reads it."""

    option: str
    label: str
    source: str
    at: object


class QuestionOf047(msgspec.Struct, kw_only=True):
    """`Question` as Lem 0.4.7 reads it."""

    id: str
    topic: str
    question: str
    options: tuple[str, ...]
    answer: AnswerOf047 | None = None


def test_the_release_before_reads_the_pick_and_a_card_marked_never() -> None:
    asked = card(irreversible="it drops a table")
    done = picked.taken(record_of(past_yes(asked)), asked, chosen(), LATER)
    written = msgspec.json.encode(done.task)
    raw = msgspec.json.decode(written)
    (decision,) = raw["decisions"]
    old = msgspec.convert(decision, TakenOf047)
    assert (old.by, old.chose, decision["waited"]) == ("lem", "A dash", 31)
    (question,) = raw["questions"]
    read = msgspec.convert(question, QuestionOf047)
    assert read.answer is not None
    assert (read.answer.source, question["answer"]["decision"]) == ("session", 1)
    assert question["irreversible"] == "it drops a table"


DOCUMENT = """\
# Lem took “A dash” for an empty cell of the report

> [!IMPORTANT]
> **The owner did not answer, so Lem took “A dash” at 10:31 UTC, after the card waited 31 minutes.**

## What was asked

**Agreed:** criterion 2, the report shows every shop of the day.

1. A shop sells nothing on Monday.
2. Its cell of Monday is empty.
3. The export reads the empty cell as a zero.

- **A: A dash** (recommended): the export reads no sale, and Monday stays out of the mean.
- **B: A zero**: the export counts Monday, and the mean falls by a seventh.

## What Lem took

A dash, at 2026-11-25 10:31 UTC, after the card waited 31 minutes with no answer of the owner.

## What was built on it

The report shows a dash in an empty cell. The weekly mean counts only the days with a sale.

## The other options

- **A zero**: one line of the export and its test change, about ten minutes; the mean falls.

## The ruling

- **Approve**: merge the pull request.
- **Changes**: say what to change in the task's session, and the task goes on.
- **Start again another way**: `/lem drop SLUG`, then `/lem` with the request and the other option.
- **Drop**: `/lem drop SLUG`.
"""


def pick_of_one() -> Taken:
    """Decision 1, a pick by time of "A dash" over "A zero"."""
    return Taken(
        id=1,
        at=LATER,
        what="What should an empty cell show?",
        chose="A dash",
        why="the mean stays true",
        by="lem",
        options=("A dash", "A zero"),
        waited=31,
    )


def test_the_events_document_is_whole_with_each_part() -> None:
    assert event.missing(DOCUMENT, "event-1.md", pick_of_one()) == []
    no_other = DOCUMENT.replace("**A zero**: one line", "**The other**: one line")
    assert event.missing(no_other, "event-1.md", pick_of_one()) == [
        (
            "## The other options (each other option by its label, with what a change to "
            "it would cost now)"
        )
    ]
    three = DOCUMENT.replace("- **Drop**: `/lem drop SLUG`.\n", "")
    assert [
        line[:14] for line in event.missing(three, "event-1.md", pick_of_one())
    ] == ["## The ruling "]
    untitled = DOCUMENT.split("\n", 1)[1]
    assert event.missing(untitled, "event-1.md", pick_of_one())[0].startswith(
        "a first line #"
    )


def test_a_pick_is_not_green_so_the_owner_merges_and_propose_needs_its_document() -> (
    None
):
    taken = full(decisions=(pick_of_one(),))
    (reason,) = green.reasons(taken, ())
    assert reason == (
        'decision 1 was taken without the owner (What should an empty cell show?): "A '
        'dash", by Lem after its card waited 31 minutes with no answer; the owner reads '
        "event-1.md and rules"
    )
    assert merge.who(world(), (reason,)) == "owner"
    refused = propose.decide(taken, world(), FACTS, "feat: the word")
    assert isinstance(refused, Refusal)
    assert refused.code == "event-document"
    assert "lacks the file itself" in refused.why
    half = replace(FACTS, events=((1, DOCUMENT.split("## The other options", 1)[0]),))
    refused = propose.decide(taken, world(), half, "feat: the word")
    assert isinstance(refused, Refusal)
    assert "## The ruling" in refused.why
    whole = replace(FACTS, events=((1, DOCUMENT),))
    made = propose.decide(taken, world(), whole, "feat: the word")
    assert not isinstance(made, Refusal)
    assert made.proposed.who_acts == "owner"
    assert reason in made.proposed.reasons


def test_the_minutes_read_in_words() -> None:
    assert (pick.minutes(1), pick.minutes(2)) == ("1 minute", "2 minutes")


def test_the_pull_request_names_the_pick_and_holds_its_document() -> None:
    taken = full(decisions=(pick_of_one(),))
    facts = replace(FACTS, events=((1, DOCUMENT),))
    made = propose.decide(taken, world(), facts, "feat: the word")
    assert not isinstance(made, Refusal)
    text = pr_text.body(taken, made, facts)
    assert "<summary>The event of decision 1, event-1.md</summary>" in text
    assert DOCUMENT.strip() in text
    assert (
        '- What should an empty cell show?: "A dash", by Lem, the recommended option of '
        "a card that waited 31 minutes with no answer of the owner; its event is "
        "event-1.md, below. the mean stays true"
    ) in text
