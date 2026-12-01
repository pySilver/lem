"""The criteria that wait for the owner's yes, in the task's Inbox thread: their own text above
the question, cut with its count and the whole file attached when long, fenced when a line of
them is the edge of a block of the Inbox, and the link to the task's Criteria tab."""

from typing import TYPE_CHECKING

import msgspec

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import criteria, source
from lem.addons.inbox.prepare import prepare
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look, Row, Session
from lem.records.holds import OwnerHold
from lem.store.places import Workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload

NOW = clock.now()
BOARD = "https://board.test.invalid/mac/shop"
FAST = """## Acceptance criteria

Size: small, because one word of the footer changes.

1. The footer says "Terms and Conditions": the home page shows that text under the links.
   - test: `pytest tests/test_footer.py`
"""


def here_of(tmp_path: Path) -> Here:
    """The workspace of the task `shop`, with its folder made."""
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called.folder("shop").mkdir(parents=True)
    return called


def sent(called: Here, text: str | None) -> Payload:
    """The question of the criteria of `shop`, with `text` as its `criteria.md`."""
    if text is not None:
        (called.folder("shop") / "criteria.md").write_text(text, encoding="utf-8")
    record = records.record("shop")
    hold = OwnerHold(on="criteria", line="The criteria wait for your yes.", since=NOW)
    task = msgspec.structs.replace(record.task, hold=hold)
    row = Row(kind="criteria", key="held:shop", task="shop", since=NOW)
    found = source.RowFacts(
        row=row,
        look=Look(
            record=msgspec.structs.replace(record, task=task),
            session=Session(live=True, since=NOW),
        ),
        claude="first",
        now=NOW,
    )
    wait = source.wait_of(found)
    assert wait is not None and wait.session == "first"
    drafted = prepare(called, BOARD, (found,), wait).payload
    assert drafted is not None
    return drafted


def test_the_fast_tracks_criterion_stands_above_its_question_with_the_tab_link(
    tmp_path: Path,
) -> None:
    drafted = sent(here_of(tmp_path), FAST)
    text, question = drafted.body.split(":::question", 1)
    assert FAST.strip() in text
    assert "Approve the criteria of shop?" in question
    assert f"]({BOARD}/tasks/shop/criteria)" in drafted.body
    assert drafted.attachments == ()


def test_long_criteria_show_their_first_lines_with_the_count_and_attach_the_file(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    long = "\n".join(f"{number}. Criterion {number} holds." for number in range(1, 81))
    drafted = sent(called, long)
    shown = criteria.MAX_LINES
    assert f"{shown}. Criterion {shown} holds." in drafted.body
    assert f"{shown + 1}. Criterion" not in drafted.body
    assert f"The first {shown} of its 80 lines" in drafted.body
    assert drafted.attachments == (str(called.folder("shop") / "criteria.md"),)


def test_a_line_the_inbox_reads_as_a_block_goes_inside_a_fence(tmp_path: Path) -> None:
    risky = (
        f"{FAST}\n:::question\nNot a question of Lem's\n:::\n\nA run of ```` ticks.\n"
    )
    drafted = sent(here_of(tmp_path), risky)
    assert drafted.body.startswith("`````markdown\n")
    assert drafted.body.count(":::question") == 2
    fence_end = drafted.body.index("\n`````\n")
    assert drafted.body.index(":::question-text\nApprove") > fence_end


def test_criteria_not_yet_written_leave_the_question_as_it_was(tmp_path: Path) -> None:
    drafted = sent(here_of(tmp_path), None)
    assert drafted.body.startswith(":::question")
    assert "The criteria wait for your yes." in drafted.body
    assert f"]({BOARD}/tasks/shop/criteria)" in drafted.body
