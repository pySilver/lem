"""Lem sends a question only when the owner's Inbox reads each of its question blocks from the same
first line to the same last line as Lem does (criterion 1 of
`docs/plans/2026-12-04-ask-answers-never-lost.md`, task 1), through the commands: `lem ask put`
refuses such an ask before it is recorded, each send refuses an ask on record whose stored text
the Inbox reads otherwise, and the criteria's ask is refused on its drafted text before it is
recorded.

Every module this file imports is one the release before has too, so the landing's red check can
run these cases on the base and see them fail there for want of the refusal. The walk of the Inbox
itself is read in `test_inbox_blocks.py`."""

import json
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import carried, criteria_folds, criteria_put
from lem.app.asks import inbox as inboxes
from lem.cli import lazy
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import criteria_above, reading
from lem.store import places
from unit.asks import world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy").

# Criterion 1: option B holds a code sample in a fence of backticks, and one line of it is `:::`.
FENCED = """# The export form

:::question
Which export form?

- [ ] A — one file for every note
- [ ] B — one file for each day, its notes in a block:

  ```markdown
  :::note
  The notes of 2026-12-04.
  :::
  ```

- [ ] C — one file for each month

Recommended: A
:::
"""
# Step 5: the same sample written again with no `:::` line inside the block.
FIXED = FENCED.replace(
    "  ```markdown\n  :::note\n  The notes of 2026-12-04.\n  :::\n  ```\n",
    "  ```markdown\n  The notes of 2026-12-04.\n  ```\n",
)
# The line of the fenced `:::` that ends the question for the Inbox.
FENCED_END = 12
SAYS_THE_RULE = "Keep every `:::` line out of a question block, also inside a fence"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


def test_lem_ask_put_exits_1_on_a_fenced_end_and_sends_the_fixed_question(
    checkout: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake = FakePlannotator(session=world.SESSION)
    monkeypatch.setattr(inboxes, "bound", lambda folder, environ: fake)
    path = world.ask_file(tmp_path / "session", FENCED)
    argv = ["--repo", str(checkout), "ask", "put", world.SLUG, "--file", str(path)]
    code = lazy.main(argv)
    refusal = json.loads(capsys.readouterr().out)["refusal"]
    assert code == 1
    assert refusal["code"] == "ask-markdown"
    assert f"at the `:::` of line {FENCED_END}" in refusal["why"]
    assert SAYS_THE_RULE in refusal["why"]
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []
    assert fake.pages == []
    world.ask_file(tmp_path / "session", FIXED)
    said = world.put_ask(checkout, fake, path)
    ((_, message),) = fake.messages
    assert message.body == FIXED
    (ask,) = world.read(checkout).task.asks
    assert ask.id == said.ask
    assert ask.receipt is not None


@dataclass
class Counting(FakePlannotator):
    """An Inbox that counts each call of its send."""

    sends: list[Message] = field(default_factory=list)

    def send(self, message: Message) -> Sent:
        self.sends.append(message)
        return super().send(message)


@dataclass
class StopsBeforeTheSend(FakePlannotator):
    """An Inbox that refuses the send, so the ask stays on record with no receipt."""

    def send(self, message: Message) -> Sent:
        raise Refusal("plannotator-no-inbox", "the Inbox stopped", "start it")


def unsent_with_a_fenced_end(checkout: Path, tmp_path: Path) -> str:
    """An ask on record with no receipt, whose stored text holds a fenced `:::` in its block,
    as an ask of the release before could be: its id."""
    path = world.ask_file(tmp_path / "session", FIXED)
    with pytest.raises(Refusal):
        world.put_ask(checkout, StopsBeforeTheSend(session=world.SESSION), path)
    (ask,) = world.read(checkout).task.asks
    (world.folder_of(checkout) / ask.path).write_text(FENCED, encoding="utf-8")
    return ask.id


def test_lem_ask_show_does_not_send_an_ask_on_record_whose_blocks_the_inbox_reads_otherwise(
    checkout: Path, tmp_path: Path
) -> None:
    ask_id = unsent_with_a_fenced_end(checkout, tmp_path)
    inbox = Counting(session=world.SESSION)
    with pytest.raises(Refusal) as refused:
        world.show_asks(checkout, inbox)
    assert refused.value.code == "ask-blocks"
    assert f"the ask {ask_id} of {world.SLUG} lacks" in refused.value.why
    assert f"at the `:::` of line {FENCED_END}" in refused.value.why
    assert f"lem ask close {world.SLUG} {ask_id}" in refused.value.fix
    assert inbox.sends == []
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is None


def test_the_boards_server_does_not_send_it_either(
    checkout: Path, tmp_path: Path
) -> None:
    unsent_with_a_fenced_end(checkout, tmp_path)
    inbox = Counting(session=world.SESSION)
    state = checkout / places.STATE
    with pytest.raises(Refusal) as refused:
        carried.unsent(inbox, state, world.read(checkout), clock.now())
    assert refused.value.code == "ask-blocks"
    assert inbox.sends == []
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is None


# What stands inside the criteria's question, with a `:::` line in a fence, where the Inbox ends
# the question. Lem unblocks every line it puts there (`criteria_above.inside_of`), so only a
# defect of Lem's could bring one: the check before the record still holds the question whole.
INSIDE = "A note that names a criterion is a No."
BROKEN = f"{INSIDE}\n\n```\n:::\n```"


def test_the_criterias_ask_is_refused_before_it_is_recorded_and_goes_out_once_fixed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_criteria_task(checkout, FULL)
    fake = FakePlannotator(session=world.SESSION)
    monkeypatch.setattr(criteria_above, "inside_of", lambda task, other: BROKEN)
    with pytest.raises(Refusal) as refused:
        criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert refused.value.code == "ask-blocks"
    assert "the Inbox ends block 1" in refused.value.why
    assert "nothing of it is on record" in refused.value.why
    assert world.read(checkout).task.asks == ()
    assert not (world.folder_of(checkout) / "ask").exists()
    assert fake.messages == []
    monkeypatch.setattr(criteria_above, "inside_of", lambda task, other: INSIDE)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    ((_, message),) = fake.messages
    assert INSIDE in message.body
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is not None


def test_a_grilling_line_that_opens_a_block_comes_after_the_question_and_leaves_it_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The grilling stands in its fold after the criteria (criterion 1 of
    `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): a line of an agent's that
    opens a block after display math runs over no question."""
    checkout = world.workspace(tmp_path / "shop")
    world.inbox_criteria_task(checkout, FULL)
    fake = FakePlannotator(session=world.SESSION)
    grilled = "Fable (1), claude/fable:high\n\n- Guess: one\n$$x$$ :::note"
    monkeypatch.setattr(criteria_folds, "grilled_of", lambda folder, task: grilled)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    ((_, message),) = fake.messages
    body = message.body
    assert body.index(":::question") < body.index("$$x$$ :::note")
    (block,) = reading.read(body, "message").blocks
    assert [one.label for one in block.choices] == ["Yes", "No"]
