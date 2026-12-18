"""A task's own withdrawal of a question that holds the owner's unsent pick (criterion 4).

The task's session closes its ask to put it again with new words (`lem ask close`, then `lem ask
put`). Plannotator 0.29.42 refuses the withdrawal of a question the owner picked and did not
send, and names the id that replaces it on purpose, `MESSAGE/KEY@N`; the task replaces it on
purpose, and its new ask reaches his Inbox.

The case runs the app's own close and put on the fake Plannotator (`fakes/plannotator.py`),
which holds the rules of 0.29.42 for `supersedes`.
"""

from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import close
from lem.kernel.errors import Refusal
from lem.ports.plannotator_threads import ThreadAnswer
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask

BUILD = ThreadAnswer(selected=("Build",))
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


def put_first(tmp_path: Path, fake: FakePlannotator) -> Ask:
    """The task's ask q1, put in its Inbox thread by the session: the ask on record."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_task(checkout)
    world.put_ask(
        checkout, fake, world.ask_file(tmp_path / "session", FIRST_ASK, "q1.md")
    )
    return world.ask_of(checkout)


def closed(checkout: Path, fake: FakePlannotator, ask: Ask) -> None:
    """`lem ask close SLUG ID --why "asked again"` of the session; fails the case when an
    effect it owes stays due."""
    try:
        close.close(checkout, world.SLUG, (ask.id, WHY), fake)
    except Refusal as refusal:
        pytest.fail(f"the close left its withdrawal due: {refusal.why}")


def question_of(ask: Ask) -> str:
    """The `MESSAGE/KEY` of the first question of `ask` in the Inbox."""
    assert ask.receipt is not None
    return f"{ask.receipt.message_id}/q-1"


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
