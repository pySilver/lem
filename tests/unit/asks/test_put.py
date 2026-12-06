"""`lem ask put`: an ask checked, written once with its idempotency key before its send, sent to
the task's Inbox thread as the session that runs it when that is its one place, and its receipt
written after the send (criteria 1, 3, 7 and 10 of
`docs/plans/2026-12-04-questions-on-plannotator.md`; the place of an ask, `test_place.py`)."""

import json
import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT
from lem.app.asks import close
from lem.app.asks import inbox as inboxes
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.asks import reading
from lem.ports.plannotator_inbox import Asked
from lem.records.approvals import Approval
from lem.records.criteria import Criteria
from lem.records.criterion import Criterion
from lem.records.questions import Question
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import InboxStatus, Message, Sent
    from lem.records.asks import Ask


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def inbox_checkout(tmp_path: Path) -> Path:
    """A workspace whose task asks the owner in its Inbox thread alone."""
    found = world.workspace(tmp_path / "shop")
    world.inbox_task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def the_ask(checkout: Path) -> Ask:
    (ask,) = world.read(checkout).task.asks
    return ask


def test_an_ask_of_three_ready_questions_in_the_inbox_is_one_message_with_three_blocks(
    inbox_checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK)
    said = world.put_ask(inbox_checkout, fake, path)
    ((sent, message),) = fake.messages
    assert message.thread == world.SLUG
    assert said.thread == sent.url
    blocks = reading.read(message.body, "message").blocks
    assert [(block.block, block.prompt) for block in blocks] == [
        ("question", "Which export form?"),
        ("question", "Keep the empty cell for a missing note?"),
        ("question-multi", "Which columns does the export keep?"),
    ]
    assert [[one.label for one in block.choices] for block in blocks] == [
        ["A", "B"],
        ["Yes", "No"],
        ["Date", "Title", "Body"],
    ]
    assert [block.recommended for block in blocks] == [
        ("A",),
        ("Yes",),
        ("Date and Title",),
    ]
    # The session's guess stands first among each block's options.
    assert [[one.label for one in block.choices][:2] for block in blocks] == [
        ["A", "B"],
        ["Yes", "No"],
        ["Date", "Title"],
    ]
    assert "waits for the owner." not in message.body
    ask = the_ask(inbox_checkout)
    assert [(one.number, one.key, one.recommended) for one in ask.questions] == [
        (1, "q-1", "A"),
        (2, "q-2", "Yes"),
        (3, "q-3", "Date and Title"),
    ]
    assert ask.kind == said.kind == "page"


@dataclass
class Watching(FakePlannotator):
    """An Inbox that keeps the task's asks as the record holds them at each send."""

    checkout: Path | None = None
    seen: list[tuple[Ask, ...]] = field(default_factory=list)

    def send(self, message: Message) -> Sent:
        assert self.checkout is not None
        self.seen.append(world.read(self.checkout).task.asks)
        return super().send(message)


def test_the_ask_and_its_key_are_on_record_before_the_send_and_the_receipt_after_it(
    inbox_checkout: Path, tmp_path: Path
) -> None:
    inbox = Watching(session=world.SESSION, checkout=inbox_checkout)
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(inbox_checkout, inbox, path)
    ((before,),) = inbox.seen
    assert before.receipt is None
    assert re.fullmatch(
        rf"lem-{world.SLUG}-q1-\d{{8}}T\d{{6}}Z", before.idempotency_key
    )
    ((_, message),) = inbox.messages
    assert message.idempotency_key == before.idempotency_key
    after = the_ask(inbox_checkout)
    assert after.receipt is not None
    assert (after.receipt.message_id, after.idempotency_key) == (
        "msg_1",
        before.idempotency_key,
    )
    stored = world.folder_of(inbox_checkout) / after.path
    assert after.path == f"ask/{after.id}/question.md"
    assert stored.read_text(encoding="utf-8") == world.LINE_ASK == message.body


def test_the_session_sends_as_itself_and_the_ask_keeps_its_claude_code_id(
    inbox_checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(inbox_checkout, fake, path)
    receipt = the_ask(inbox_checkout).receipt
    assert receipt is not None
    assert (receipt.sender.by, receipt.sender.claude) == ("session", world.SESSION)
    (first,) = fake.thread(receipt.thread_id).messages
    assert (first.author.host, first.author.session) == ("claude-code", world.SESSION)


def test_with_the_inbox_and_no_tailnet_address_the_ask_is_sent(
    inbox_checkout: Path, tmp_path: Path
) -> None:
    fake = FakePlannotator(tailnet=None)
    assert fake.status().tailnet_url is None
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    world.put_ask(inbox_checkout, fake, path)
    assert len(fake.messages) == 1
    assert the_ask(inbox_checkout).receipt is not None


def test_with_no_inbox_put_exits_1_with_the_fix_of_lem_doctor_and_writes_nothing(
    inbox_checkout: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    stopped = FakePlannotator(inbox_runs=False)
    monkeypatch.setattr(inboxes, "bound", lambda folder, environ: stopped)
    path = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK)
    argv = [
        "--repo",
        str(inbox_checkout),
        "ask",
        "put",
        world.SLUG,
        "--file",
        str(path),
    ]
    code = lazy.main(argv)
    refusal = json.loads(capsys.readouterr().out)["refusal"]
    assert code == 1
    assert refusal["code"] == "plannotator-no-inbox"
    assert "the Plannotator Inbox does not run" in refusal["why"]
    assert "lem doctor" in refusal["fix"]
    assert world.read(inbox_checkout).task.asks == ()
    assert not (world.folder_of(inbox_checkout) / "ask").exists()
    assert stopped.messages == []


def test_a_line_says_its_question_with_the_threads_link(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    said = world.put_ask(checkout, fake, path)
    assert said.kind == "line"
    assert said.say.startswith("Keep the empty cell for a missing note?")
    assert said.say.endswith(said.thread)


PICTURED = world.LINE_ASK.replace(
    "# The empty cell\n", "# The empty cell\n\n![The empty cell](shots/cell.png)\n"
)


def test_a_picture_is_copied_into_the_ask_and_named_there_by_its_absolute_path(
    inbox_checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    session = tmp_path / "session"
    picture = session / "shots" / "cell.png"
    picture.parent.mkdir(parents=True)
    picture.write_bytes(b"\x89PNG one")
    path = world.ask_file(session, PICTURED)
    said = world.put_ask(inbox_checkout, fake, path)
    picture.unlink()
    copy = world.folder_of(inbox_checkout) / f"ask/{said.ask}/media/1-cell.png"
    assert copy.read_bytes() == b"\x89PNG one"
    ((_, message),) = fake.messages
    assert f"![The empty cell]({copy})" in message.body
    assert (
        f"]({copy})"
        in (world.folder_of(inbox_checkout) / the_ask(inbox_checkout).path).read_text()
    )
    assert said.kind == "page"


def test_a_picture_that_is_not_there_refuses_the_ask_and_writes_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", PICTURED)
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path)
    assert refused.value.code == "ask-markdown"
    assert (
        f"the picture shots/cell.png is not there ({path.parent / 'shots/cell.png'})"
        in (refused.value.why)
    )
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []


def test_an_ask_that_lacks_a_part_is_refused_with_each_fault_and_writes_nothing(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    text = world.LINE_ASK.replace("# The empty cell\n", "").replace(
        "Recommended: Yes\n", ""
    )
    path = world.ask_file(tmp_path / "session", text)
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path)
    assert refused.value.code == "ask-markdown"
    assert "a first heading of its own" in refused.value.why
    assert "has 0 `Recommended:` lines" in refused.value.why
    assert "plannotator inbox --help" in refused.value.fix
    assert world.read(checkout).task.asks == ()


# A sample of a block in a `~~~` fence, which Lem reads as code and the Inbox as a block.
TILDES = world.LINE_ASK.replace(
    "# The empty cell\n",
    "# The empty cell\n\nA block reads so:\n\n~~~markdown\n:::question\nAn example?\n:::\n~~~\n",
)
# A block whose `:::` line has spaces before it, which the Inbox opens and Lem does not.
INDENTED = world.LINE_ASK + "\n  :::question-text\n  Anything else?\n  :::\n"


@pytest.mark.parametrize(
    ("text", "line"),
    [
        pytest.param(TILDES, "line 6 (:::question)", id="a-sample-in-a-tilde-fence"),
        pytest.param(INDENTED, "line 12 (:::question-text)", id="an-indented-block"),
    ],
)
def test_an_ask_whose_blocks_the_inbox_counts_otherwise_is_refused_before_its_send(
    checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str, line: str
) -> None:
    path = world.ask_file(tmp_path / "session", text)
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path)
    assert refused.value.code == "ask-markdown"
    assert f"the Inbox opens a question block at {line}, where Lem opens none" in (
        refused.value.why
    )
    assert world.read(checkout).task.asks == ()
    assert fake.messages == []


def test_a_message_whose_keys_differ_from_the_ask_is_refused_and_close_withdraws_it_whole(
    inbox_checkout: Path,
    fake: FakePlannotator,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    send = fake.send

    def more(message: Message) -> Sent:
        sent = send(message)
        extra = Asked(key="q-2", prompt="An example?")
        return replace(sent, questions=(*sent.questions, extra))

    monkeypatch.setattr(fake, "send", more)
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    with pytest.raises(Refusal) as refused:
        world.put_ask(inbox_checkout, fake, path)
    assert refused.value.code == "ask-keys"
    assert "read 2 questions in the message" in refused.value.why
    ask = the_ask(inbox_checkout)
    assert ask.receipt is not None
    assert [one.key for one in ask.questions] == [None]
    close.close(inbox_checkout, world.SLUG, (ask.id, "asked again"), fake)
    assert fake.states["msg_1/q-1"] == "superseded"
    (withdrawal,) = [one for _, one in fake.messages if one.supersedes]
    assert withdrawal.supersedes == ("msg_1",)


@dataclass
class StopsBeforeTheSend(FakePlannotator):
    """An Inbox that stops between its status and the send."""

    def status(self) -> InboxStatus:
        found = super().status()
        self.inbox_runs = False
        return found


def test_a_send_the_inbox_did_not_take_leaves_the_ask_on_record_for_lem_ask_show(
    inbox_checkout: Path, tmp_path: Path
) -> None:
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    with pytest.raises(Refusal) as refused:
        world.put_ask(inbox_checkout, StopsBeforeTheSend(), path)
    assert refused.value.code == "plannotator-no-inbox"
    assert f"lem ask show {world.SLUG}" in refused.value.fix
    unsent = the_ask(inbox_checkout)
    assert unsent.receipt is None
    later = FakePlannotator(session="22222222-2222-4333-8444-555555555555")
    shown = world.show_asks(
        inbox_checkout, later, claude="22222222-2222-4333-8444-555555555555"
    )
    assert shown.sent == (unsent.id,)
    ((_, message),) = later.messages
    assert message.idempotency_key == unsent.idempotency_key
    receipt = the_ask(inbox_checkout).receipt
    assert receipt is not None
    assert receipt.sender.claude == "22222222-2222-4333-8444-555555555555"


APPROVED = Approval(
    number=1,
    at=MOMENT,
    by="owner",
    size="full",
    why="the export changes",
    digest="d",
    criteria=(Criterion(number=1, text="The export keeps the order."),),
)


def test_past_the_owners_yes_a_page_needs_the_whole_picture_and_a_line_does_not(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(
        checkout, status="building", hold=None, criteria=Criteria(approvals=(APPROVED,))
    )
    page = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK, "page.md")
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, page)
    assert "the agreed outcome" in refused.value.why
    line = world.ask_file(tmp_path / "session", world.LINE_ASK, "line.md")
    assert world.put_ask(checkout, fake, line).kind == "line"


CARD = Question(
    id="card:p1",
    topic="card",
    question="Keep the empty cell?",
    options=("answered", "closed", "dismissed"),
    asked=MOMENT,
)


def test_replaces_names_an_open_card_question_which_the_ask_keeps(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout, questions=(CARD,))
    path = world.ask_file(tmp_path / "session", world.LINE_ASK)
    with pytest.raises(Refusal) as refused:
        world.put_ask(checkout, fake, path, replaces="card:p2")
    assert "--replaces card:p2 names no open card question of the task (card:p1)" in (
        refused.value.why
    )
    world.put_ask(checkout, fake, path, replaces="card:p1")
    assert the_ask(checkout).replaces == "card:p1"
    assert world.read(checkout).task.questions == (CARD,)
