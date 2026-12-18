"""A task's own withdrawal of a question that holds the owner's unsent pick
(`docs/plans/2026-12-18-unsent-pick-blocks-withdrawal.md`, task 2, criterion 4; decisions 9
and 11; question 6 of its plan talk).

The task's session closes its ask to put it again with new words (`lem ask close`, then `lem ask
put`). Plannotator 0.29.42 refuses the withdrawal of a question the owner picked and did not
send, and names the id that replaces it on purpose, `MESSAGE/KEY@N`; the task replaces it on
purpose, and its new ask reaches his Inbox. When his pick moves the question's revision before
the replace goes, the withdrawal waits again at its first refs and key, and the next run
replaces it at the new revision. An ask whose keys Lem could not bind is withdrawn whole: after a
full close, its replace names each question of the message that still waits.

Each case runs the app's own close, put and show on the fake Plannotator
(`fakes/plannotator.py`), which holds the rules of 0.29.42 for `supersedes`.
"""

import subprocess
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from lem.adapters import plannotator_run
from lem.app.asks import close
from lem.app.decisions.writing import updated
from lem.kernel.errors import Refusal
from lem.model.asks import kept
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent
    from lem.records.asks import Ask

BUILD = ThreadAnswer(selected=("Build",))
PARK = ThreadAnswer(selected=("Park",))
# Ask q1 of criterion 4, and ask q2, the same question put again with new words.
FIRST_ASK = """# Build the export

:::question
Build the export of notes now?

The export writes the notes of one day to disk.

1. The owner exports the 3 notes of 5 December.
2. He opens the export to read the second note.

- [ ] Build — pro: the export is ready today; cost: one more file to review
- [ ] Park — pro: nothing to review now; cost: no export this week

Recommended: Build
Why: he reads the notes every day.
:::
"""
AGAIN_ASK = """# Build the export, in order

:::question
Build the export of notes now, in the order of their days?

The export writes the notes of each day to disk, the oldest day first.

1. The owner exports the 3 notes of 5 December and the 2 notes of 6 December.
2. He opens the export to read the notes of 5 December first.

- [ ] Build — pro: the export is ready today; cost: one more file to review
- [ ] Park — pro: nothing to review now; cost: no export this week

Recommended: Build
Why: he reads the notes in the order of their days.
:::
"""
WHY = "asked again"


@dataclass
class PickedAgain(FakePlannotator):
    """The fake Inbox, where the owner picks `again` on his question right after the Inbox
    refused its first withdrawal for his pick: its revision moves before the replace goes."""

    again: tuple[str, ThreadAnswer] | None = None

    def send(self, message: Message) -> Sent:
        try:
            return super().send(message)
        except Refusal as refusal:
            if self.again is not None and "may still be sent" in refusal.why:
                name, answer = self.again
                self.again = None
                self.owner_picks(name, answer)
            raise


def put_first(tmp_path: Path, fake: FakePlannotator, text: str = FIRST_ASK) -> Ask:
    """The task's ask `text`, put in its Inbox thread by the session: the ask on record."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    world.put_ask(checkout, fake, world.ask_file(tmp_path / "session", text, "q1.md"))
    return world.ask_of(checkout)


def closed(checkout: Path, fake: FakePlannotator, ask: Ask) -> None:
    """`lem ask close SLUG ID --why "asked again"` of the session; fails the case when an
    effect it owes stays due."""
    try:
        close.close(checkout, world.SLUG, (ask.id, WHY), fake)
    except Refusal as refusal:
        pytest.fail(f"the close left its withdrawal due: {refusal.why}")


def question_of(ask: Ask, index: int = 0) -> str:
    """The `MESSAGE/KEY` of the question `index` of `ask` in the Inbox."""
    assert ask.receipt is not None
    return f"{ask.receipt.message_id}/q-{index + 1}"


def test_criterion_4_an_ask_withdrawn_with_his_unsent_pick_is_replaced_and_its_new_ask_goes(
    tmp_path: Path,
) -> None:
    fake = FakePlannotator(session=world.SESSION)
    first = put_first(tmp_path, fake)
    checkout = tmp_path / "shop"
    question = question_of(first)
    fake.owner_picks(question, BUILD)

    closed(checkout, fake, first)
    path = world.ask_file(tmp_path / "session", AGAIN_ASK, "q2.md")
    world.put_ask(checkout, fake, path)

    assert fake.states[question] == "superseded"
    replaced = [one for one in fake.sends if one.supersedes == (f"{question}@1",)]
    assert len(replaced) == 1
    assert world.ask_of(checkout, index=0).due == ()
    again = world.ask_of(checkout)
    assert again.id != first.id
    assert fake.states[question_of(again)] == "open"


def test_criterion_4_a_replace_his_new_pick_outran_waits_at_its_first_refs_and_goes_next(
    tmp_path: Path,
) -> None:
    """Decision 11: the owner picks "Park" between the refusal for his pick "Build" and the
    replace at its revision, which Plannotator then refuses "since you asked"."""
    fake = PickedAgain(session=world.SESSION)
    first = put_first(tmp_path, fake)
    checkout = tmp_path / "shop"
    question = question_of(first)
    fake.owner_picks(question, BUILD)
    fake.again = (question, PARK)

    with pytest.raises(Refusal):
        close.close(checkout, world.SLUG, (first.id, WHY), fake)
    withdrawal = fake.sends[1]
    (due,) = world.ask_of(checkout).due
    assert (due.supersedes, due.idempotency_key) == (
        withdrawal.supersedes,
        withdrawal.idempotency_key,
    )
    world.show_asks(checkout, fake)

    assert world.ask_of(checkout).due == ()
    assert fake.states[question] == "superseded"
    replaces = [
        one.supersedes
        for one in fake.sends
        if one.supersedes not in {(), withdrawal.supersedes}
    ]
    assert replaces == [(f"{question}@1",), (f"{question}@2",)]


def test_criterion_4_a_whole_message_closed_whole_is_replaced_with_each_question_that_waits(
    tmp_path: Path,
) -> None:
    """Decision 9: the Inbox's keys of the ask were never bound, so its withdrawal names the
    whole message; the close ends every question of it, and the replace names his picked
    question at its revision and the other one by its id."""
    fake = FakePlannotator(session=world.SESSION)
    first = put_first(tmp_path, fake, world.TWO_ASK)
    checkout = tmp_path / "shop"
    unbound = replace(
        first, questions=tuple(replace(one, key=None) for one in first.questions)
    )
    updated(checkout / places.STATE, world.SLUG, partial(kept.kept, ask=unbound))
    picked, other = question_of(first, 0), question_of(first, 1)
    fake.owner_picks(picked, ThreadAnswer(selected=("B",)))

    closed(checkout, fake, unbound)

    assert (fake.states[picked], fake.states[other]) == ("superseded", "superseded")
    last = fake.messages[-1][1]
    assert sorted(last.supersedes) == sorted((f"{picked}@1", other))
    assert world.ask_of(checkout).due == ()


def test_criterion_4_a_refusal_keeps_every_line_of_a_pick_with_a_line_break() -> None:
    """Question 6: a pick of the owner's words over two lines still gives the id after it."""
    said = (
        "invalid_supersedes: supersedes msg_1: the person has picked "
        '"Build,\nbut first the export" on msg_1/q-1 and it may still be sent, so it was not '
        'replaced. ... replace it on purpose with supersedes ["msg_1/q-1@1"]. Nothing was sent.'
    )
    ran = subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr=said)

    refusal = plannotator_run.refused(ran, "plannotator inbox call send_message")

    assert isinstance(refusal, Refusal)
    assert refusal.code == "plannotator-invalid_supersedes"
    assert '["msg_1/q-1@1"]' in refusal.why
