"""A pick by time of Lem 0.4.19, read from a record that release wrote (`old/task-with-a-pick.json`):
it is not green, the owner merges, and `lem land propose` needs its event's document whole, with
the two parts the task's session writes (`model/landing/green_owner.py`, `model/decisions/event.py`).
The pick by time is gone, and only a task of that release still holds one: the two-release rule."""

from pathlib import Path

import msgspec
from msgspec.structs import replace

from lem.app.landing import pr_text
from lem.kernel.errors import Refusal
from lem.model.decisions import event
from lem.model.landing import green, merge, propose
from lem.records.decisions import Taken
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


def pick_of_one() -> Taken:
    """Decision 1 of the old record, a pick by time of "A dash" over "A zero"."""
    written = msgspec.json.decode(PICK_TASK.read_bytes(), type=Record)
    (decision,) = written.task.decisions
    assert isinstance(decision, Taken)
    return decision


def written_by_the_session() -> str:
    """The document with the session's two parts written."""
    return WRITTEN_BY_LEM.replace(event.MARK, BUILT, 1).replace(event.MARK, COST)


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
