"""A pick by time of Lem 0.4.19, read from a record that release wrote (`old/task-with-a-pick.json`):
it is not green, the owner merges, and `lem land propose` needs its event's document whole, with
the two parts the task's session writes (`model/landing/green_owner.py`, `model/decisions/event.py`),
and a document that lacks its first line or a part is refused with that part named; the pick's one
line and the feed's line of its decision. The pick by time is gone, and only a task of that release
still holds one: the two-release rule."""

from pathlib import Path

import msgspec
from msgspec.structs import replace

from lem.app.landing import pr_text
from lem.board.views.activity import tell_decisions
from lem.kernel.errors import Refusal
from lem.model.decisions import event
from lem.model.landing import green, merge, propose
from lem.model.owner import picked
from lem.records.decisions import Taken
from lem.records.journal.task import DecisionNoted
from lem.records.record import Record
from unit.landing.proposals import FACTS, full
from unit.landing.worlds import world

# A task record of Lem 0.4.19 with a pick (`Answer.decision`, `Taken.waited`).
PICK_TASK = Path(__file__).parent / "old" / "task-with-a-pick.json"
# The event's document as Lem 0.4.19 wrote it at the pick: the session's two parts still hold
# the mark.
WRITTEN_BY_LEM = f"""# Lem took “A dash”: What should an empty cell show?

## What was asked

What should an empty cell show? A shop sells nothing on Monday, and its cell of Monday is empty.

## What Lem took

“A dash”, after its card waited 31 minutes with no answer.

## What was built on it

{event.MARK}

## The other options

- **A zero**: {event.MARK}

## The ruling

Keep it, change it, ask again, or stop the task.
"""
BUILT = "The report shows a dash in an empty cell."
COST = "one line of the export and its test change, about ten minutes."
FIRST_LINE = "a first line # that says what Lem took"
OTHERS = "## The other options (what a change to each other option would cost now)"


def pick_of_one() -> Taken:
    """Decision 1 of the old record, a pick by time of "A dash" over "A zero"."""
    written = msgspec.json.decode(PICK_TASK.read_bytes(), type=Record)
    (decision,) = written.task.decisions
    assert isinstance(decision, Taken)
    return decision


def written_by_the_session() -> str:
    """The document with the session's two parts written."""
    return WRITTEN_BY_LEM.replace(event.MARK, BUILT, 1).replace(event.MARK, COST)


def refusal_of(document: str) -> Refusal:
    """The refusal of `lem land propose` for the task of the pick whose `event-1.md` is
    `document`."""
    taken = full(decisions=(pick_of_one(),))
    facts = replace(FACTS, events=((1, document),))
    refused = propose.decide(taken, world(), facts, "feat: the word")
    assert isinstance(refused, Refusal)
    assert refused.code == "event-document"
    return refused


def test_the_pick_says_its_one_line_and_the_feed_tells_it_by_its_decision() -> None:
    written = msgspec.json.decode(PICK_TASK.read_bytes(), type=Record)
    (entry,) = written.journal
    assert isinstance(entry, DecisionNoted)
    told = tell_decisions.decision(entry, written.task)
    assert told.head == "Lem took the recommended option, decision 1"
    assert (told.text, told.sub) == (
        "What should an empty cell show? → A dash",
        "the card waited 31 minutes with no answer",
    )
    assert picked.said(pick_of_one()) == (
        "Lem took the recommended option “A dash” at 2026-11-25 10:31 UTC: the card "
        "waited 31 minutes with no answer of the owner."
    )


def test_a_document_that_lacks_its_first_line_or_the_other_options_is_refused_by_name() -> (
    None
):
    assert event.missing(written_by_the_session(), "event-1.md") == []
    assert [line[:24] for line in event.missing(WRITTEN_BY_LEM, "event-1.md")] == [
        "## What was built on it ",
        "## The other options (wh",
    ]
    # the mark, not the words beside it, says that the session has not written the part
    beside = WRITTEN_BY_LEM.replace(event.MARK, f"WHAT THE TASK BUILT {event.MARK}")
    assert len(event.missing(beside, "event-1.md")) == 2
    untitled = written_by_the_session().split("\n", 1)[1]
    assert event.missing(untitled, "event-1.md") == [FIRST_LINE]
    assert FIRST_LINE in refusal_of(untitled).why
    others = f"## The other options\n\n- **A zero**: {COST}\n\n"
    assert others in written_by_the_session()
    no_others = written_by_the_session().replace(others, "")
    assert event.missing(no_others, "event-1.md") == [OTHERS]
    assert OTHERS in refusal_of(no_others).why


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
    refused = propose.decide(
        taken, world(), replace(FACTS, events=((1, WRITTEN_BY_LEM),)), "feat: the word"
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
