"""A pick by time (`model/owner/pick.py`, `picked.py`): which card may be taken and when, whether
the owner was quiet, the one line its row says before, the record of the pick in the answer's
transaction, its event's document as Lem writes it and as the session finishes it, the feed's
line, the reason of not green and the merge it gives the owner, the refusal of a proposal whose
document is not whole, and the pull request's text."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.app.asking import event_text, form
from lem.app.landing import pr_text
from lem.board.views.activity import tell_decisions
from lem.kernel.errors import Refusal
from lem.model.decisions import event
from lem.model.landing import green, merge, propose
from lem.model.owner import held, pick, picked
from lem.model.owner.looks import Look, Session
from lem.model.owner.pick import Rule
from lem.records.approvals import Approval
from lem.records.decisions import Taken
from lem.records.holds import BreakerHold, OwnerHold, Parked
from lem.records.journal.task import DecisionNoted
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing
from lem.records.questions import Answer, Question
from lem.records.record import Record
from unit.landing.proposals import FACTS, full
from unit.landing.worlds import world

if TYPE_CHECKING:
    from lem.app.asking.shape import Prompt
    from lem.records.approvals import ApprovedBy
    from lem.records.holds import Hold
    from lem.records.task import Task

ON = Rule(minutes=30)
TEST = Rule(minutes=30, while_active=True)
LATER = MOMENT + timedelta(minutes=31)
OLD = MOMENT - timedelta(hours=1)
LONG = timedelta(hours=1)
WAITS = (
    "Only this waits for the answer: the export. The rest of the task does not wait."
)
UNDO = "a later no turns the dash back into an empty cell in one commit"
SPEC: dict[str, object] = {
    "prompt": "What should an empty cell show?",
    "agreed": "criterion 2, the report shows every shop of the day.",
    "case": ["A shop sells nothing on Monday.", "Its cell of Monday is empty."],
    "options": [
        {
            "id": "dash",
            "label": "A dash",
            "subtitle": "Monday stays out of the mean",
            "recommended": "the mean stays true",
        },
        {"id": "zero", "label": "A zero", "subtitle": "the mean falls by a seventh"},
    ],
    "holds": ["the export"],
    "stakes": "the weekly mean",
    "undo": UNDO,
}
OLD_FOLDER = Path(__file__).parent / "old"
# A task record that this code writes with a pick (`Answer.decision`, `Taken.waited`) on a card
# with `undo`; `test_this_code_writes_the_record_of_a_pick` holds it to this code.
PICK_TASK = OLD_FOLDER / "task-with-a-pick.json"
# A task with an open card, as the store and the card code of Lem 0.4.7 wrote it (`v0.4.7`).
CARD_TASK = OLD_FOLDER / "task-of-lem-0.4.7-card.json"


def card(page: str = "p1", **fields: object) -> Question:
    """An open card asked past the owner's yes at MOMENT, with its line of what waits and how a
    later no undoes its next step."""
    made = Question(
        id=f"card:{page}",
        topic="card",
        question="What should an empty cell show?",
        options=("answered", "closed", "dismissed"),
        digest="d",
        asked=MOMENT,
        meanwhile=WAITS,
        undo=UNDO,
    )
    return replace(made, **fields)


def past_yes(
    *questions: Question, hold: Hold | None = None, by: ApprovedBy = "owner"
) -> Task:
    """A task building on an approval by `by`, with `questions` and the hold `hold`."""
    found = record(status="building", questions=questions, hold=hold).task
    yes = Approval(
        number=1, at=MOMENT, by=by, size="full", why="his yes", digest="d", criteria=()
    )
    return replace(found, criteria=replace(found.criteria, approvals=(yes,)))


def record_of(task: Task, landing: Landing | None = None) -> Record:
    """The record of `task`, with `landing`."""
    return replace(record(), task=task, landing=landing)


def test_with_the_settings_off_nothing_is_taken_and_no_line_is_said() -> None:
    asked = card()
    found = record_of(past_yes(asked))
    assert not pick.due(Rule(), found, asked, MOMENT, LATER)
    assert pick.line(Rule(), found, asked) is None


def test_a_card_is_due_after_the_minutes_since_its_asking_or_the_rule_was_seen_on() -> (
    None
):
    asked = card()
    found = record_of(past_yes(asked))
    assert pick.due(ON, found, asked, MOMENT, LATER)
    assert not pick.due(ON, found, asked, MOMENT, MOMENT + timedelta(minutes=29))
    # the rule switched on 20 minutes after the card: nothing is taken for its minutes after
    seen = MOMENT + timedelta(minutes=20)
    assert not pick.due(ON, found, asked, seen, LATER)
    assert pick.due(ON, found, asked, seen, seen + timedelta(minutes=30))
    assert pick.line(ON, found, asked) == (
        "With no answer, Lem takes the recommended option after 30 minutes with no "
        "message and no input from the owner."
    )


@pytest.mark.parametrize(
    ("heard", "idle", "quiet"),
    [
        (OLD, LONG, True),
        (None, LONG, False),
        (OLD, None, False),
        (LATER - timedelta(minutes=5), LONG, False),
        (OLD, timedelta(minutes=5), False),
        (LATER + timedelta(minutes=1), LONG, False),
    ],
    ids=[
        "both-quiet",
        "no-stamp-of-his-message",
        "agterm-does-not-answer",
        "a-message-of-his-5-minutes-ago",
        "input-in-agterm-5-minutes-ago",
        "a-stamp-after-now",
    ],
)
def test_the_owner_is_quiet_only_when_both_signals_say_so(
    heard: datetime | None, idle: timedelta | None, *, quiet: bool
) -> None:
    assert pick.quiet(ON, heard, idle, LATER) is quiet
    # the test switch takes the card whatever he does, and keeps the rest of the rule
    assert pick.quiet(TEST, heard, idle, LATER)
    assert pick.line(TEST, record_of(past_yes(card())), card()) == (
        "With no answer, Lem takes the recommended option after 30 minutes, also while "
        "the owner is active."
    )


def test_a_card_must_say_how_a_no_undoes_its_next_step_to_be_taken() -> None:
    never = card(undo=None, irreversible="the next step drops last year's sales.")
    silent = card(undo=None)
    for asked in (never, silent):
        assert not pick.due(TEST, record_of(past_yes(asked)), asked, MOMENT, LATER)
    assert pick.line(ON, record_of(past_yes(never)), never) == (
        "Only the owner answers this question, whatever the settings say: the next step "
        "drops last year's sales."
    )
    assert pick.line(Rule(), record_of(past_yes(never)), never) is None


def test_a_card_of_lem_0_4_7_and_one_of_the_shape_are_never_taken() -> None:
    old = card(meanwhile=None, undo=None)
    assert not pick.due(TEST, record_of(past_yes(old)), old, MOMENT, LATER)
    assert pick.line(ON, record_of(past_yes(old)), old) is None
    asked = card()
    shaping = replace(past_yes(asked), status="shaping")
    waits = OwnerHold(on="criteria", line="the criteria wait", since=MOMENT)
    for task in (shaping, past_yes(asked, hold=waits), record(questions=(asked,)).task):
        assert not pick.due(TEST, record_of(task), asked, MOMENT, LATER)
        assert pick.line(ON, record_of(task), asked) is None


@pytest.mark.parametrize(
    ("by", "his"),
    [("owner", True), ("lem", True), ("read", False), ("alone", False)],
)
def test_only_after_his_own_yes(by: ApprovedBy, *, his: bool) -> None:
    """His own approval and Lem's in his name on the fast track are his yes; the lead's after
    the personas' read and one without him are not, nor a task of the night."""
    asked = card()
    assert (
        pick.due(TEST, record_of(past_yes(asked, by=by)), asked, MOMENT, LATER) is his
    )
    night = replace(past_yes(asked), night=MOMENT.date())
    assert not pick.due(TEST, record_of(night), asked, MOMENT, LATER)


def test_a_card_of_a_proposed_task_waits_for_him_so_no_merge_passes_a_pick() -> None:
    asked = card()
    tip = "b" * 40
    offered = Landing(
        proposed=Proposed(tip=tip, base=tip, at=MOMENT, green=True, who_acts="merger")
    )
    for found in (
        record_of(replace(past_yes(asked), status="landing")),
        record_of(replace(past_yes(asked), status="open")),
        record_of(past_yes(asked), landing=offered),
    ):
        assert not pick.due(TEST, found, asked, MOMENT, LATER)
        assert pick.line(ON, found, asked) is None


def test_a_breaker_a_park_and_an_answered_card_are_never_taken() -> None:
    asked = card()
    stopped = past_yes(asked, hold=BreakerHold(number=1, since=MOMENT))
    parked = past_yes(asked, hold=Parked(since=MOMENT, words="his park"))
    for task in (stopped, parked):
        assert not pick.due(TEST, record_of(task), asked, MOMENT, LATER)
    his = Answer(option="answered", label="A zero", source="session", at=MOMENT)
    answered = card(answer=his)
    assert not pick.due(TEST, record_of(past_yes(answered)), answered, MOMENT, LATER)


def test_the_row_of_a_card_says_the_rule() -> None:
    asked = card()
    session = Session(live=True, since=MOMENT, cards=frozenset({asked.id}))
    look = Look(record=record_of(past_yes(asked)), session=session, pick=ON)
    (row,) = held.card_rows(look)
    assert (row.meanwhile, row.takes) == (WAITS, pick.line(ON, look.record, asked))
    (off,) = held.card_rows(replace(look, pick=Rule()))
    assert off.takes is None


def chosen() -> picked.Chosen:
    """The recommended option of the card, as the pick takes it."""
    return picked.Chosen(
        label="A dash", why="the mean stays true", options=("A dash", "A zero")
    )


def taken_now(asked: Question) -> Record:
    """The record of a task past his yes after the pick of `asked` at LATER."""
    answer = Answer(option="answered", label="A dash", source="session", at=LATER)
    return picked.taken(record_of(past_yes(asked)), asked, answer, chosen())


def test_the_pick_is_the_cards_first_answer_and_a_decision_by_lem_with_the_minutes() -> (
    None
):
    done = taken_now(card())
    (decision,) = done.task.decisions
    assert isinstance(decision, Taken)
    assert (decision.by, decision.chose, decision.waited) == ("lem", "A dash", 31)
    (answered,) = done.task.questions
    assert answered.answer is not None
    assert (answered.answer.label, answered.answer.decision) == ("A dash", 1)
    assert picked.of(done.task, 1) == decision
    assert picked.said(decision) == (
        "Lem took the recommended option “A dash” at 2026-11-25 10:31 UTC: the card "
        "waited 31 minutes with no answer of the owner."
    )
    # the feed tells the pick from its decision's own entry
    entry = DecisionNoted(at=LATER, id=1, what="taken")
    told = tell_decisions.decision(entry, done.task)
    assert told.head == "Lem took the recommended option, decision 1"
    # a card answered already may not be taken
    with pytest.raises(Refusal) as refused:
        picked.taken(done, answered, answered.answer, chosen())
    assert refused.value.code == "pick-late"


def test_this_code_writes_the_record_of_a_pick() -> None:
    written = msgspec.json.decode(PICK_TASK.read_bytes(), type=Record)
    assert written == replace(taken_now(card()), release=written.release)


def test_the_record_of_a_pick_keeps_each_key_of_lem_0_4_7_with_values_it_knows() -> (
    None
):
    """The keys and values that Lem 0.4.7 reads stay in a record this code writes; that Lem
    0.4.7's own `Record` decodes the file was run by hand with the sources of the tag
    `v0.4.7` (the report of step 2b)."""
    written = json.loads(PICK_TASK.read_text())
    old = json.loads(CARD_TASK.read_text())
    (question,) = written["task"]["questions"]
    (kept,) = old["task"]["questions"]
    assert kept.keys() <= question.keys()
    assert question["answer"]["source"] == "session"
    (decision,) = written["task"]["decisions"]
    assert (decision["kind"], decision["by"], decision["waited"]) == (
        "taken",
        "lem",
        31,
    )


def prompt_of() -> Prompt:
    """The card's one question as Lem keeps it."""
    return form.metadata(SPEC, "p1", "S1").prompts[0]


def pick_of_one() -> Taken:
    """Decision 1, a pick by time of "A dash" over "A zero"."""
    (decision,) = taken_now(card()).task.decisions
    assert isinstance(decision, Taken)
    return decision


def written_by_the_session() -> str:
    """The document Lem wrote at the pick, with the session's two parts written."""
    made = event_text.text(prompt_of(), pick_of_one(), "fix-the-login")
    built = "The report shows a dash in an empty cell."
    cost = "one line of the export and its test change, about ten minutes."
    return made.replace(event.BUILT, built).replace(event.COST, cost)


def test_lem_writes_the_facts_and_the_session_writes_its_two_parts() -> None:
    made = event_text.text(prompt_of(), pick_of_one(), "fix-the-login")
    assert made.startswith("# Lem took “A dash”: What should an empty cell show?\n")
    assert f"If the owner says no: {UNDO}" in made
    assert "- **A dash** (recommended: the mean stays true): Monday stays out" in made
    assert f"- **A zero**: {event.COST}" in made
    assert [line[:24] for line in event.missing(made, "event-1.md")] == [
        "## What was built on it ",
        "## The other options (wh",
    ]
    assert event.missing(written_by_the_session(), "event-1.md") == []
    # the mark, not its words, says that the session has not written the part
    renamed = made.replace("What the task built", "WHAT THE TASK BUILT")
    assert len(event.missing(renamed, "event-1.md")) == 2
    # a part of the card is text inside Lem's lines: no comment, tag or heading of its own
    hidden = replace(prompt_of(), prompt="Keep it? <!-- the rest", agreed="# a heading")
    text = event_text.text(hidden, pick_of_one(), "fix-the-login")
    assert "Keep it? &lt;!-- the rest" in text
    assert "\n# a heading" not in text
    untitled = written_by_the_session().split("\n", 1)[1]
    assert event.missing(untitled, "event-1.md")[0].startswith("a first line #")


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
    lem_only = event_text.text(prompt_of(), pick_of_one(), "fix-the-login")
    refused = propose.decide(
        taken, world(), replace(FACTS, events=((1, lem_only),)), "feat: the word"
    )
    assert isinstance(refused, Refusal)
    assert "## What was built on it" in refused.why
    whole = replace(FACTS, events=((1, written_by_the_session()),))
    made = propose.decide(taken, world(), whole, "feat: the word")
    assert not isinstance(made, Refusal)
    assert made.proposed.who_acts == "owner"
    text = pr_text.body(taken, made, whole)
    assert "<summary>The event of decision 1, event-1.md</summary>" in text
    assert written_by_the_session().strip() in text
