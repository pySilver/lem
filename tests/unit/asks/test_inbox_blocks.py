"""Lem sends a question only when the owner's Inbox reads each of its question blocks from the same
first line to the same last line as Lem does (criterion 1 of
`docs/plans/2026-12-04-ask-answers-never-lost.md`, task 1): `lem ask put` refuses such an ask
before it is recorded, each send refuses an ask on record whose stored text the Inbox reads
otherwise, and the criteria's ask is refused on its drafted text before it is recorded.

The walk of the Inbox is `walkTopLevelLines` of Plannotator 0.29.18, read at its commit
`8c711002b` on 2026-12-04."""

import json
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import carried, criteria_draft, criteria_put
from lem.app.asks import inbox as inboxes
from lem.cli import lazy
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import checks, inbox_walk, reading
from lem.store import places
from unit.asks import world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Message, Sent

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
# The line of the fenced `:::` that ends the question for the Inbox, and Lem's own end.
FENCED_END = 12
LEM_END = 18
# A `:::note` with no `:::` of its own, which runs over the question after it.
NOTE = world.LINE_ASK.replace(
    "# The empty cell\n", "# The empty cell\n\n:::note\nThe cell stays empty today.\n"
)
# Display math that closes inside its line, and a block named after it.
MATH = world.LINE_ASK.replace(
    "# The empty cell\n", "# The empty cell\n\n$$x$$ :::note\n"
)
NOTE_AFTER_MATH = "line 3 (:::note)"
SAYS_THE_RULE = "Keep every `:::` line out of a question block, also inside a fence"


def faults(text: str) -> tuple[str, ...]:
    return checks.faults(reading.read(text, "ask.md"))


def test_a_fenced_end_inside_a_question_block_is_a_fault_that_names_its_line() -> None:
    (fault,) = faults(FENCED)
    assert (
        f"the Inbox ends block 1 (Which export form?) at the `:::` of line {FENCED_END}, "
        f"where Lem ends it at line {LEM_END}"
    ) in fault
    assert SAYS_THE_RULE in fault
    assert FENCED.split("\n")[FENCED_END - 1].strip() == ":::"
    assert faults(FIXED) == ()


def test_the_inbox_ends_a_block_at_a_fenced_end_and_passes_a_fence_only_outside_a_block() -> (
    None
):
    question, fence = inbox_walk.parts(FENCED)
    assert (question.kind, question.first, question.last) == ("question", 3, FENCED_END)
    # The fence's closing backticks open a fence for the Inbox, which runs to the end.
    assert (fence.kind, fence.first, fence.closed) == ("fence", FENCED_END + 1, False)
    (block,) = reading.read(FENCED, "ask.md").blocks
    assert (block.first, block.last) == (3, LEM_END)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        pytest.param(
            NOTE,
            "the Inbox reads line 6, where Lem opens block 1 (Keep the empty cell for a "
            "missing note?), inside a block that line 3 (:::note) opens and that runs to "
            "line 13",
            id="a-note-with-no-end-before-a-question",
        ),
        pytest.param(
            MATH,
            "the Inbox reads line 5, where Lem opens block 1 (Keep the empty cell for a "
            f"missing note?), inside a block that {NOTE_AFTER_MATH} opens and that runs to "
            "line 12",
            id="a-note-after-display-math",
        ),
    ],
)
def test_a_block_that_runs_over_the_question_is_a_fault_that_names_its_line(
    text: str, said: str
) -> None:
    (fault,) = faults(text)
    assert said in fault, fault


def test_the_text_after_a_math_close_is_read_again_as_a_line_of_its_own() -> None:
    math, note = inbox_walk.parts(MATH)
    assert (math.kind, math.first, math.last) == ("math", 3, 3)
    assert (note.kind, note.first, note.head) == ("note", 3, ":::note")
    plain = inbox_walk.parts("$$x$$ words\n\n:::question\nWhich?\n:::\n")
    assert [(one.kind, one.first, one.last) for one in plain] == [
        ("math", 1, 1),
        ("question", 3, 5),
    ]


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(world.LINE_ASK, id="a-line"),
        pytest.param(world.INTERVIEW_ASK, id="three-blocks-one-with-a-chart"),
        pytest.param(world.TWO_ASK, id="a-page-of-two"),
        pytest.param(FIXED, id="a-fenced-sample-with-no-end-line"),
        pytest.param(
            world.LINE_ASK.replace(
                "# The empty cell\n",
                "# The empty cell\n\n:::note\nThe cell stays empty today.\n:::\n\n"
                "```markdown\n:::question\nAn example?\n:::\n```\n",
            ),
            id="a-closed-note-and-a-sample-outside-the-block",
        ),
        pytest.param(
            world.LINE_ASK.replace("\n", "\r\n"), id="lines-that-end-with-crlf"
        ),
    ],
)
def test_an_ask_of_todays_form_has_no_fault(text: str) -> None:
    assert faults(text) == ()


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found)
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


# A grilling whose agent wrote a line that opens a block of the Inbox after its math.
GRILLED = "Lem read the criteria against the code.\n\nfable 1, claude/fable:high\n\n- Guess: one"


def test_the_criterias_ask_is_refused_before_it_is_recorded_and_goes_out_once_fixed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, FULL)
    fake = FakePlannotator(session=world.SESSION)
    broken = f"{GRILLED}\n$$x$$ :::note"
    monkeypatch.setattr(criteria_draft, "grilled_of", lambda folder, task: broken)
    with pytest.raises(Refusal) as refused:
        criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    assert refused.value.code == "ask-blocks"
    assert "(:::note)" in refused.value.why
    assert "nothing of it is on record" in refused.value.why
    assert world.read(checkout).task.asks == ()
    assert not (world.folder_of(checkout) / "ask").exists()
    assert fake.messages == []
    monkeypatch.setattr(criteria_draft, "grilled_of", lambda folder, task: GRILLED)
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    ((_, message),) = fake.messages
    assert GRILLED in message.body
    (ask,) = world.read(checkout).task.asks
    assert ask.receipt is not None
