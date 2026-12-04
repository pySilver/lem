"""What a send of the Plannotator port carries for an ask, on a stand-in `plannotator`: the
questions it withdraws, the files it attaches and its idempotency key, and the Inbox's key of each
question block it gives back (`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends")."""

from typing import TYPE_CHECKING

import pytest

from lem.ports.plannotator_inbox import Message
from unit.plannotator.stand_in import StandIn
from unit.plannotator.test_inbox import given_of, inbox
from unit.plannotator.test_records import SENT

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def stand_in(tmp_path: Path) -> StandIn:
    """A stand-in of its own for each case."""
    return StandIn(tmp_path)


def test_a_send_carries_its_withdrawals_its_files_and_its_key_and_gives_each_questions_key(
    stand_in: StandIn,
) -> None:
    inbox(stand_in, "running", 0, **{"inbox call": SENT})
    port = stand_in.adapter()
    message = Message(
        thread="export-notes-in-order",
        body="# Q\n",
        supersedes=("msg_1/q-1",),
        attachments=("/abs/criteria.md",),
        idempotency_key="lem-export-notes-in-order-q1",
    )
    sent = port.send(message)
    assert [(one.key, one.prompt) for one in sent.questions] == [("q-1", "Which?")]
    assert sent.replayed is False
    assert given_of(stand_in, 1) == {
        "thread": "export-notes-in-order",
        "body": "# Q\n",
        "supersedes": ["msg_1/q-1"],
        "attachments": ["/abs/criteria.md"],
        "idempotency_key": "lem-export-notes-in-order-q1",
        "project_path": str(port.checkout),
    }
